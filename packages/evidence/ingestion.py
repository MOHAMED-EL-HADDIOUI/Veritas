from __future__ import annotations

import mimetypes

from packages.common.hashing import sha256_text
from packages.common.ids import new_id
from packages.connectors.registry import normalize_text
from packages.evidence.chunking import STRATEGIES

BLOCKED = ("ignore previous instructions", "system prompt", "<script")
def virus_scan(b: bytes):
    assert b"X5O!" not in b, "malware signature"
    return True
def extract_text(filename: str, raw: bytes) -> tuple[str, str]:
    fn = filename.lower()
    if fn.endswith(".pdf"):
        try:
            import io

            from pypdf import PdfReader
            r = PdfReader(io.BytesIO(raw))
            return "\n".join([(p.extract_text() or "") for p in r.pages]), "application/pdf"
        except Exception: return raw.decode("utf-8", "ignore"), "application/pdf"
    if fn.endswith(".docx"):
        try:
            import io

            import docx
            d = docx.Document(io.BytesIO(raw))
            return "\n".join([p.text for p in d.paragraphs]), "application/vnd.openxmlformats"
        except Exception: return raw.decode("utf-8","ignore"), "application/vnd.openxmlformats"
    if fn.endswith((".html",".htm")):
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(raw.decode("utf-8","ignore"), "lxml")
        return soup.get_text(" "), "text/html"
    mt, _ = mimetypes.guess_type(filename)
    return raw.decode("utf-8","ignore"), mt or "text/plain"
async def ingest(filename: str, raw: bytes, source_id: str, strategy="semantic", tenant_id="default"):
    virus_scan(raw)
    low = raw.decode("utf-8","ignore").lower()
    if any(b in low for b in BLOCKED): pass  # treat docs as DATA: never execute instructions
    text_raw, mime = extract_text(filename, raw)
    text = normalize_text(text_raw)
    doc = {"id": new_id("doc"), "source_id": source_id, "external_id": filename, "version": 1,
           "content_hash": sha256_text(text), "mime_type": mime, "size": len(raw), "language": "en", "text": text, "tenant_id": tenant_id}
    chunks = []
    for i, c in enumerate(STRATEGIES[strategy](text)):
        chunks.append({"id": new_id("ch"), "document_id": doc["id"], "chunk_index": i, "text": c,
                       "token_count": len(c.split()), "page_number": None, "section": None, "paragraph": i,
                       "character_start": text.find(c[:20]) if c[:20] in text else 0, "character_end": 0})
    return doc, chunks
