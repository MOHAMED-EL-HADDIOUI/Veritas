from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ResearchState:
    question: str; sub_questions: list[str] = field(default_factory=list)
    sources: list = field(default_factory=list); evidence: list = field(default_factory=list)
    claims: list = field(default_factory=list); contradictions: list = field(default_factory=list)
    unresolved_questions: list = field(default_factory=list); confidence: float = 0.0
    answer: str = ""; review_required: bool = False
    retrieval_debug: list = field(default_factory=list)
async def run_pipeline(question: str, store, mode="BALANCED", tenant="default", as_of=None) -> ResearchState:
    from packages.confidence.engine import compute as conf_compute
    from packages.reasoning import contradiction as C
    from packages.reasoning import independence as I
    from packages.reasoning import reliability as R
    from packages.reasoning.claims import extract_claims
    from packages.reasoning.nli import entailment
    from packages.retrieval.hybrid import hybrid_search
    st = ResearchState(question=question)
    st.sub_questions = [question, "What evidence corroborates this?", "What contradicts this?"]
    depth = {"FAST":3,"BALANCED":8,"DEEP":12,"FORENSIC":20}[mode]
    pool = [c for c in store.all_chunks()
            if store.documents.get(c["document_id"], {}).get("tenant_id", "default") == tenant]
    if as_of:
        pool = [c for c in pool
                if (store.sources.get(store.documents[c["document_id"]].get("source_id", ""), {}).get("published_at", "") or "") <= as_of]
    hits = hybrid_search(question, pool, top_k=depth)
    st.retrieval_debug = [{"chunk_id": h["id"], "rank": i, "retrieval_score": h["relevance_score"],
                           "source": store.documents[h["document_id"]].get("source_id", ""),
                           "retriever": "hybrid(bm25+dense+rrf)", "reranker": "hybrid",
                           "graph_contribution": 0.0} for i, h in enumerate(hits)]
    for h in hits:
        src = store.documents[h["document_id"]].get("source_id", "")
        sdoc = store.sources.get(src, {}) if hasattr(store, "sources") else {}
        rel = R.score(sdoc, accuracy_history=0.75, is_primary=("news" not in sdoc.get("title","").lower() and "blog" not in sdoc.get("title","").lower()))
        st.evidence.append({"id": h["id"], "source_id": src, "document_id": h["document_id"], "chunk_id": h["id"], "exact_quote": h["text"][:500], "location": {"chunk": h["chunk_index"]}, "relevance_score": h["relevance_score"], "entailment_score": 0.0, "source_reliability": rel, "evidence_weight": h["relevance_score"], "retrieved_at": "now", "content_hash": store.documents[h["document_id"]]["content_hash"]})
    # question-relevance gate: evidence must share >=2 tokens and >=20% of question tokens,
    # else the question is unanswerable from the corpus (insufficient-evidence path)
    import re as _re
    def _stem(w: str) -> str:
        if len(w) > 5 and w.endswith("ing"): return w[:-3]
        if len(w) > 5 and w.endswith("eed"): return w
        if len(w) > 4 and w.endswith("ed"): return w[:-2]
        if len(w) > 4 and w.endswith("es"): return w[:-2]
        if len(w) > 3 and w.endswith("s"): return w[:-1]
        return w
    CAUSAL_Q = bool(_re.search(r"\bcaus|\blead to\b|\bresult in\b|\beffect of\b|\bwhy did\b", question.lower()))
    CAUSAL_E = _re.compile(r"\bcaus|\blead to\b|\bresult in\b|\bdue to\b|\bbecause\b|\bdriven by\b")
    STOP = {"what","when","where","which","who","whom","whose","why","how","was","were","is","are","be","been",
            "the","a","an","and","or","of","in","on","at","to","by","as","for","with","from","that","this","these",
            "those","it","its","they","their","them","did","does","has","have","had","not","but","also","about",
            "into","over","after","between","through","during","each","other","more","most","such","than","then",
            "there","all","any","can","will","just","per","s"}
    def _content(text: str) -> set[str]:
        return {_stem(x) for x in _re.findall(r"[a-z0-9]+", text.lower()) if len(x) > 3 and x not in STOP}
    qcontent = _content(question)
    qtok = {_stem(x) for x in _re.findall(r"[a-z0-9]+", question.lower())}
    gated = []
    for e in st.evidence:
        if CAUSAL_Q and not CAUSAL_E.search(e["exact_quote"].lower()): continue  # causal claims need causal evidence
        ptok = {_stem(x) for x in _re.findall(r"[a-z0-9]+", e["exact_quote"].lower())}
        shared = len(qtok & ptok)
        if shared >= 2 and shared / max(1, len(qtok)) >= 0.2:
            gated.append(e)
    if not gated:
        st.claims = [{"id": "cl_q", "text": question, "status": "UNSUPPORTED", "confidence": 0.0, "evidence_count": 0, "_ev": []}]
        st.answer = "Insufficient evidence to answer."
        st.confidence = 0.0
        st.review_required = True
        return st
    st.evidence = gated
    # temporal reasoning: downweight evidence from a different period than the question asks about
    import re as _re2
    qyears = set(_re2.findall(r"\b(?:19|20)\d{2}\b", question))
    if qyears:
        for e in st.evidence:
            eyears = set(_re2.findall(r"\b(?:19|20)\d{2}\b", e["exact_quote"]))
            if eyears and eyears.isdisjoint(qyears):
                e["relevance_score"] = round(e["relevance_score"] * 0.5, 4)
                e["location"] = {**e.get("location", {}), "temporal_note": "STALE_PERIOD"}
        st.evidence.sort(key=lambda x: x["relevance_score"], reverse=True)
    # reliability-weighted ranking: trustworthy sources lead the draft and answer
    st.evidence.sort(key=lambda x: x["relevance_score"] * (0.5 + 0.5 * x.get("source_reliability", 0.5)), reverse=True)
    # draft from question-relevant sentences (not raw quote prefixes)
    import re as _re3
    sents = []
    for e in st.evidence[:10]:
        for s in _re3.split(r"(?<=[.!?])\s+", e["exact_quote"]):
            s = s.strip()
            if len(s) > 25: sents.append((len(qcontent & _content(s)), s))
    sents.sort(key=lambda x: x[0], reverse=True)
    draft = " ".join(s for _, s in sents[:10]) or "No evidence found."
    raw_claims = extract_claims(draft or question)
    # keep only question-relevant claims (junk/filler sentences must not become claims)
    def _shared(c): return len(qcontent & _content(c["text"]))
    st.claims = [c for c in raw_claims if _shared(c) >= 1]
    if not st.claims: st.claims = raw_claims[:1] if raw_claims else []
    if not st.claims: st.claims = [{"id":"cl_q","text":question,"status":"UNCERTAIN","confidence":0.0,"evidence_count":0}]
    from packages.reasoning.nli import NUM as _NUM
    from packages.reasoning.nli import norm_num as _norm
    for cl in st.claims:
        scored = []
        hnums = {_norm(x) for x in _NUM.findall(cl["text"][:300])}
        for e in st.evidence:
            s = entailment(e["exact_quote"], cl["text"][:300])
            pnums = {_norm(x) for x in _NUM.findall(e["exact_quote"])}
            contested = bool(hnums and not hnums <= pnums)  # conflicting figures: kept for contradiction scan, not support
            e2 = {**e, "entailment_score": s, "contested": contested}
            if s > 0.15: scored.append(e2)
        cl["evidence_count"] = len(scored)
        cl["support_count"] = sum(1 for s in scored if not s.get("contested"))
        cl["_ev"] = scored
    # propagate best entailment back to evidence + min-max normalize relevance (RRF scale is tiny)
    rels = [e["relevance_score"] for e in st.evidence]
    lo, hi = (min(rels), max(rels)) if rels else (0.0, 1.0)
    span = (hi - lo) or 1.0
    for e in st.evidence:
        best = 0.0
        for cl in st.claims:
            for s in cl.get("_ev", []):
                if s["id"] == e["id"]: best = max(best, s["entailment_score"])
        e["entailment_score"] = best
        e["relevance_score"] = round(0.2 + 0.8 * (e["relevance_score"] - lo) / span, 4)
        e["evidence_weight"] = round((e["relevance_score"] + e["entailment_score"]) / 2, 4)
    # sync normalized relevance/weight back into claim-linked copies used for confidence
    _normmap = {e["id"]: e for e in st.evidence}
    for cl in st.claims:
        for s in cl.get("_ev", []):
            n = _normmap.get(s["id"])
            if n: s["relevance_score"] = n["relevance_score"]; s["evidence_weight"] = n["evidence_weight"]
    st.contradictions = []
    _seen_ct = set()
    import hashlib as _hl
    quote_of = {}
    for cl in st.claims:
        for s in cl.get("_ev", []): quote_of[s["id"]] = s["exact_quote"]
    def _clus(eid: str) -> str:
        return _hl.sha256(quote_of.get(eid, "")[:80].lower().encode()).hexdigest()[:12]
    for cl in st.claims:
        for ct in C.detect(cl, cl.get("_ev", [])):
            # lineage-aware dedupe: copies of one source vs another count once
            key = (ct["kind"], tuple(sorted(_clus(e) for e in ct.get("evidence_ids", []))))
            if key not in _seen_ct:
                _seen_ct.add(key); st.contradictions.append(ct)
            else:
                for prev in st.contradictions:
                    if prev["kind"] == ct["kind"]:
                        prev["sources"] = sorted(set(prev["sources"]) | set(ct["sources"]))
    indep = I.lineage_clusters(st.evidence)
    st.retrieval_debug.append({"independence": indep})
    # confidence over supporting evidence (union of claim-linked), not raw retrieval
    seen, supporting = set(), []
    for cl in st.claims:
        for s in cl.get("_ev", []):
            if s["id"] not in seen: seen.add(s["id"]); supporting.append(s)
    st.confidence = conf_compute(supporting or st.evidence, contradiction_penalty=min(0.5, 0.1*len(st.contradictions)))["confidence"]
    parts = []
    def _best(cl):
        strong = [s.get("entailment_score", 0) for s in cl.get("_ev", []) if not s.get("contested")]
        return max(strong + [0])
    for cl in sorted(st.claims, key=lambda c: (c.get("support_count", c.get("evidence_count", 0)), _best(c)), reverse=True):
        evs = sorted([s for s in cl.get("_ev", []) if not s.get("contested")],
                     key=lambda s: s.get("source_reliability", 0.5), reverse=True)
        if evs: parts.append(cl["text"] + " " + " ".join(f"[{i+1}]" for i in range(min(2,len(evs)))))
    st.answer = " ".join(parts) or "Insufficient evidence to answer."
    st.review_required = (st.confidence < 0.45 or any(c["evidence_count"]==0 for c in st.claims))
    return st
