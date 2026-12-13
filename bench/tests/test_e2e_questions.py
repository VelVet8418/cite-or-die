from bench.e2e.questions import load_questions, ORDER_EXPECTED


def test_questions_yaml():
    qs, order = load_questions()
    ids = [f"Z{i}" for i in range(1, 7)] + [f"E{i}" for i in range(1, 7)]
    assert sorted(qs) == sorted(ids)
    assert all(isinstance(qs[i], str) and qs[i].strip() for i in ids)
    assert not any("visa-free entry" in q.lower() for q in qs.values())
    assert order == ORDER_EXPECTED and sorted(order) == sorted(ids)
