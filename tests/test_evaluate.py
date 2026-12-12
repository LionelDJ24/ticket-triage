from tests.conftest import FakeLLM, make_answer
from triage.evaluate import accuracy, run

TICKETS = [
    {"id": "1", "subject": "a", "description": "x", "expected_category": "network", "expected_priority": "high"},
    {"id": "2", "subject": "b", "description": "y", "expected_category": "email", "expected_priority": "low"},
]


def test_accuracy_counts_good_answers():
    results = run(FakeLLM(make_answer("network", "high")), TICKETS)
    stats = accuracy(results)
    assert stats["category"] == 0.5
    assert stats["priority"] == 0.5
    assert stats["valid"] == 2


def test_unusable_answer_counts_as_wrong_and_keeps_the_error():
    results = run(FakeLLM("not json"), TICKETS)
    stats = accuracy(results)
    assert stats["valid"] == 0
    assert stats["category"] == 0.0
    assert results[0]["error"] != ""


def test_accuracy_of_empty_list_does_not_crash():
    assert accuracy([])["total"] == 0