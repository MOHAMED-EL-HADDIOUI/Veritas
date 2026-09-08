def test_span_tree():
    from packages.observability.tracing import span, add_inmemory_exporter
    exp = add_inmemory_exporter()
    exp.clear()
    with span("research", {"q": "x"}):
        with span("retrieval"): pass
        with span("verification"): pass
    names = [s.name for s in exp.get_finished_spans()]
    assert names == ["retrieval", "verification", "research"]
    assert exp.get_finished_spans()[0].parent.span_id == exp.get_finished_spans()[2].context.span_id
