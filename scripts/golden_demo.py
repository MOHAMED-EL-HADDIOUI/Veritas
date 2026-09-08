from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import asyncio

from apps.api.service import ask, ingest_text
from packages.evidence.store import STORE

SEED = [
 ("annual_report_2025.txt", "Company X revenue was $4.2B in fiscal 2025. See Results page 14 section 3. Audited.", "Annual Report 2025"),
 ("financial_db.json", "{\"company\": \"X\", \"year\": 2025, \"revenue\": \"4.2B\"}", "Financial Database"),
 ("news_article.txt", "Company X reportedly made about $4.0B in 2025, unnamed sources claim.", "News Article"),
 ("report_2024.txt", "Company X revenue was $3.5B in 2024.", "2024 Report (outdated)"),
 ("copy_blog.txt", "Company X revenue was $4.2B in fiscal 2025. See Results page 14 section 3. Audited.", "Blog copy of annual report"),
]
async def seed():
    from packages.observability.cost import SEMCACHE
    STORE.reset(); SEMCACHE.reset()
    for fn, content, title in SEED: await ingest_text(fn, content, title)
async def main():
    await seed()
    rev = await ask("What was the revenue of Company X in 2025?")
    insuf = await ask("Did X directly cause Y?")
    print("REVENUE:", rev["answer"][:200], "| decision:", rev["decision"], "| conf:", rev["overall_confidence"])
    print("INSUFFICIENT:", insuf["decision"])
    return {"revenue_answer": rev, "insufficient": insuf}
def run(): return asyncio.run(main())
if __name__ == "__main__": run()
