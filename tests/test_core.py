import pytest

from tests.conftest import FakeLLM, make_answer
from triage.core import TriageError, parse_answer, triage_ticket


def test_valid_answer_is_parsed():
    result = parse_answer(make_answer("email", "low", "Mailbox is full."))
    assert (result.category, result.priority) == ("email", "low")


def test_answer_is_cleaned_up():
    result = parse_answer(make_answer(" Network ", "HIGH", "  Wi-Fi is down. "))
    assert (result.category, result.priority, result.summary) == ("network", "high", "Wi-Fi is down.")


def test_invalid_json_is_rejected():
    with pytest.raises(TriageError):
        parse_answer("Sure! Here is my answer")


def test_unknown_category_is_rejected():
    with pytest.raises(TriageError):
        parse_answer(make_answer(category="printers"))


def test_unknown_priority_is_rejected():
    with pytest.raises(TriageError):
        parse_answer(make_answer(priority="urgent"))


def test_empty_summary_is_rejected():
    with pytest.raises(TriageError):
        parse_answer(make_answer(summary=""))


def test_triage_ticket_calls_the_model_once():
    llm = FakeLLM(make_answer())
    triage_ticket(llm, "Wi-Fi", "No Wi-Fi on the 2nd floor")
    assert llm.calls == 1