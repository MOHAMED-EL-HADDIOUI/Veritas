from __future__ import annotations

import csv
import hashlib
import io
import json
import re

CONNECTORS = ["PDF","DOCX","PPTX","XLSX","HTML","Web","RSS","Arxiv","Crossref","PubMed","GitHub","REST_API","GraphQL_API","PostgreSQL","MySQL","MongoDB","S3","GoogleDrive","Notion","Slack","Email","CSV","JSON","XML"]
def content_hash(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()
def normalize_text(t: str) -> str:
    t = re.sub(r"\s+", " ", t).strip(); return t
def parse_csv(text: str) -> str:
    r = list(csv.DictReader(io.StringIO(text))); return "\n".join(json.dumps(x) for x in r[:200])
def parse_json(text: str) -> str:
    try: return json.dumps(json.loads(text))[:20000]
    except Exception: return text[:20000]
