import csv
from pathlib import Path

from .core import TriageError, triage_ticket
from .llm import LLMClient

FIELDS = [
    "id", "subject", "expected_category", "expected_priority",
    "predicted_category", "predicted_priority", "summary", "error",
]


def read_tickets(path: str | Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def run(llm: LLMClient, tickets: list[dict[str, str]]) -> list[dict[str, str]]:
    results = []
    for t in tickets:
        row = {
            "id": t["id"],
            "subject": t["subject"],
            "expected_category": t["expected_category"],
            "expected_priority": t["expected_priority"],
            "predicted_category": "",
            "predicted_priority": "",
            "summary": "",
            "error": "",
        }
        try:
            r = triage_ticket(llm, t["subject"], t["description"])
            row.update(predicted_category=r.category, predicted_priority=r.priority, summary=r.summary)
        except TriageError as exc:
            row["error"] = str(exc)
        results.append(row)
    return results


def accuracy(results: list[dict[str, str]]) -> dict[str, float]:
    total = len(results)
    if total == 0:
        return {"total": 0, "valid": 0, "category": 0.0, "priority": 0.0}
    valid = sum(1 for r in results if not r["error"])
    cat = sum(1 for r in results if r["predicted_category"] == r["expected_category"])
    pri = sum(1 for r in results if r["predicted_priority"] == r["expected_priority"])
    return {"total": total, "valid": valid, "category": cat / total, "priority": pri / total}


def write_results(path: str | Path, results: list[dict[str, str]]) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(results)