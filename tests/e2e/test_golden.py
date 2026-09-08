from scripts.golden_demo import run


def test_golden():
    out = run()
    assert out["revenue_answer"]["decision"] in ("ANSWER","ANSWER_WITH_CAVEATS","PARTIAL_ANSWER")
    assert out["insufficient"]["decision"] in ("HUMAN_REVIEW_REQUIRED","REFUSE_UNSUPPORTED")
