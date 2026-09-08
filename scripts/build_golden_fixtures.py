from __future__ import annotations

"""Deterministic golden corpus: 10 sources / 20 docs. Writes tests/fixtures/golden/corpus.json."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import json

FACTS_2025 = [
 "Helios reported revenue of $8.4B for fiscal year 2025 in its audited annual report.",
 "The annual report places the results in section Results on page 22 with full segment tables.",
 "Helios employed 12000 people at the end of 2025 across fourteen countries.",
 "Mara Voss served as chief executive of Helios throughout 2025, a role held since 2021.",
 "The flagship product Helios Grid OS reached version 6 during the 2025 fiscal year.",
 "Helios headquarters remained in Berlin for the whole of fiscal 2025.",
 "Research spending at Helios totaled $900M in 2025 according to the audited statements.",
 "The company was founded in 1998 in Berlin by its original engineering team.",
 "Helios Grid OS was first launched in 2020 and revised every year since.",
 "Operating margin for Helios stood at 21 percent in fiscal 2025.",
]
FACTS_2024 = [
 "Helios reported revenue of $7.1B for fiscal year 2024 in its audited annual report.",
 "Helios employed 10500 people at the end of 2024.",
 "Mara Voss served as chief executive of Helios throughout 2024.",
 "Operating margin for Helios stood at 19 percent in fiscal 2024.",
 "The company was founded in 1998 in Berlin by its original engineering team.",
 "Research spending at Helios totaled $780M in 2024.",
 "Helios headquarters remained in Berlin for the whole of fiscal 2024.",
 "The flagship product Helios Grid OS reached version 5 during 2024.",
]
FILLER = [
 "The statements were prepared under international reporting standards with external audit.",
 "Segment tables break down hardware, software licenses, services, and maintenance contracts.",
 "Year over year growth is discussed with constant currency adjustments in the notes.",
 "Risk factors include supply constraints, currency movement, and regulatory review.",
 "The outlook section describes planned capacity expansion and hiring targets.",
 "Governance notes list board committees, meeting counts, and attendance records.",
 "Cash flow from operations funded dividends and the ongoing buyback program.",
 "The notes reconcile statutory figures with the adjusted performance measures.",
]
SECONDARY_OK = [
 "Reporters confirmed Helios revenue of about $8.4B for 2025, citing the audited filing.",
 "Coverage notes Helios employed roughly 12000 people in 2025 with Berlin headquarters.",
 "Analysts repeated the founding account that Helios began in Berlin in 1998.",
]
CONFLICT = [
 "One outlet claimed Helios revenue was only $7.9B in 2025, citing unnamed estimates.",
 "A rumor blog asserted Helios was founded in 2005, contradicting company records.",
 "The same rumor blog claimed Helios revenue reached $9.9B in 2025 without evidence.",
]
OUTDATED = [
 "Helios reported revenue of $5.0B for fiscal year 2022.",
 "Helios employed 8200 people at the end of 2022.",
]
JSON_FACTS = '{"company": "Helios", "year": 2025, "revenue_B": 8.4, "founded": 1998, "hq": "Berlin", "employees": 12000}'
SOURCES = [
 ("helios_annual_2025", "primary", "2025-03-01"), ("helios_annual_2024", "primary", "2024-03-01"),
 ("helios_db", "primary", "2025-03-02"), ("helios_news", "secondary", "2025-04-10"),
 ("helios_news_conflict", "secondary", "2025-05-01"), ("helios_blog_copy", "copy", "2025-06-01"),
 ("helios_outdated_2022", "outdated", "2022-03-01"), ("helios_aggregator", "copy", "2025-07-01"),
 ("helios_press", "secondary", "2025-02-15"), ("helios_rumor", "unreliable", "2025-08-01"),
]
def doc_text(kind: str, variant: int) -> str:
    if kind == "helios_annual_2025": base = FACTS_2025
    elif kind == "helios_annual_2024": base = FACTS_2024
    elif kind == "helios_db": return " ".join([JSON_FACTS] + FACTS_2025[:4])
    elif kind == "helios_news": base = SECONDARY_OK + FACTS_2025[:3]
    elif kind == "helios_news_conflict": base = CONFLICT[:1] + SECONDARY_OK[:1] + FACTS_2025[5:7]
    elif kind == "helios_blog_copy": base = FACTS_2025[:6]
    elif kind == "helios_outdated_2022": base = OUTDATED + FACTS_2024[4:6]
    elif kind == "helios_aggregator": base = SECONDARY_OK[:2] + FACTS_2025[2:4]
    elif kind == "helios_press": base = [FACTS_2025[7], FACTS_2025[5], FACTS_2025[3]] + SECONDARY_OK[2:3]
    elif kind == "helios_rumor": base = CONFLICT[1:] + SECONDARY_OK[:1]
    else: base = FACTS_2025[:4]
    rot = base[variant:] + base[:variant]
    filler = FILLER[variant:] + FILLER[:variant]
    sents = []
    for i, s in enumerate(rot):
        sents.append(s)
        for k in (0, 3, 5, 2, 6, 1):
            sents.append(filler[(i + k) % len(filler)] + f" Reference note {variant}-{i}-{k}.")
    return " ".join(sents)
QUESTIONS = [
 {"question": "What was the revenue of Helios in 2025?", "expected_contains": "$8.4B", "min_confidence": 0.3},
 {"question": "When and where was Helios founded?", "expected_contains": "1998", "min_confidence": 0.3},
 {"question": "How many people did Helios employ at the end of 2025?", "expected_contains": "12000", "min_confidence": 0.3},
 {"question": "Who served as chief executive of Helios in 2025?", "expected_contains": "Mara Voss", "min_confidence": 0.3},
 {"question": "Did the founding of Helios directly cause its 2025 revenue?", "expected_decision": "REFUSE_UNSUPPORTED"},
]
def main():
    docs = []
    for kind, stype, pub in SOURCES:
        for v in (0, 1):
            docs.append({"filename": f"{kind}_{v}.txt", "title": kind, "stype": stype,
                         "published_at": f"{pub}T00:00:00+00:00", "text": doc_text(kind, v)})
    out = {"sources": SOURCES, "docs": docs, "questions": QUESTIONS}
    p = pathlib.Path(__file__).resolve().parents[1] / "tests/fixtures/golden/corpus.json"; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out))
    print(f"wrote {len(docs)} docs")
if __name__ == "__main__": main()
