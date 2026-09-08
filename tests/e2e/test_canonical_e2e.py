import asyncio
import itertools
import json
import pathlib

from apps.api import db
from apps.api.service import ask, ingest_text
from packages.evidence.store import STORE
from packages.graph import evidence_graph as G
from packages.observability.cost import SEMCACHE
from packages.provenance import runs as RUNHIST
from packages.reasoning.contradiction import classify

CORPUS = json.loads(pathlib.Path("tests/fixtures/golden/corpus.json").read_text())
DECISIONS = {"ANSWER", "ANSWER_WITH_CAVEATS", "PARTIAL_ANSWER", "UNCERTAIN", "HUMAN_REVIEW_REQUIRED", "REFUSE_UNSUPPORTED"}

def setup_module():
    STORE.reset(); SEMCACHE.reset(); RUNHIST.RUNS.clear()
    auth = {"primary": 0.9, "secondary": 0.7, "copy": 0.55, "outdated": 0.6, "unreliable": 0.2}
    async def go():
        for d in CORPUS["docs"]:
            stype = next(s for k, s, _ in CORPUS["sources"] if k == d["title"])
            await ingest_text(d["filename"], d["text"], d["title"], tenant="e2e",
                              published_at=d["published_at"], authority=auth.get(stype, 0.7))
    asyncio.run(go())

def test_corpus_scale():
    assert len(STORE.chunks) >= 50
    assert len({s for s in STORE.sources}) == 10
    assert len(STORE.documents) == 20

def _answers():
    async def go():
        return [await ask(q["question"], tenant="e2e") for q in CORPUS["questions"]]
    return asyncio.run(go())

ANS = None
def get_ans():
    global ANS
    if ANS is None: ANS = _answers()
    return ANS

def test_e2e_expected_output():
    total_claims = total_links = 0
    for q, out in zip(CORPUS["questions"], get_ans()):
        assert out["answer"]
        assert out["claims"]
        assert 0.0 <= out["overall_confidence"] <= 1.0
        assert 0.0 <= out["evidence_coverage"] <= 1.0
        assert out["decision"] in DECISIONS
        total_claims += len(out["claims"]); total_links += sum(len(c["evidence"]) for c in out["claims"])
        for c in out["claims"]:
            if c["status"] == "SUPPORTED":
                assert c["evidence"], "supported claim without evidence"
                for e in c["evidence"]:  # citations resolve
                    assert e["citation"] in STORE.documents and e["quote"]
        if q.get("expected_contains"): assert q["expected_contains"] in out["answer"]
        if q.get("expected_decision"): assert out["decision"] == q["expected_decision"]
    assert total_claims >= 30 and total_links >= 50

def test_contradictions_represented():
    n = sum(len(o["contradictions"]) for o in get_ans())
    assert n >= 3
    chunks = list(STORE.chunks.values())
    pairs = sum(1 for a, b in itertools.combinations(chunks, 2)
                if classify(a["text"][:600], b["text"][:600]) == "TRUE_CONTRADICTION")
    assert pairs >= 10

def test_persistence_and_graph():
    s = db.Session()
    try:
        for out in get_ans():
            assert RUNHIST.get(out["answer_id"]) is not None
            assert s.query(db.AnswerRow).filter(db.AnswerRow.id == out["answer_id"]).first() is not None
    finally: s.close()
    rels = [d.get("rel") for _, _, d in G.G.edges(data=True)]
    assert "SUPPORTS" in rels

def test_integrity_clean():
    from packages.verification.integrity import check
    rep = check()
    assert rep["ok"], rep["issues"]
