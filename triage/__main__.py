import argparse

from .evaluate import accuracy, read_tickets, run, write_results
from .llm import OllamaClient


def main() -> None:
    parser = argparse.ArgumentParser(description="Triage IT support tickets with a local model.")
    parser.add_argument("--input", default="data/tickets.csv")
    parser.add_argument("--output", default="output/results.csv")
    parser.add_argument("--model", default="llama3.2:3b")
    args = parser.parse_args()

    tickets = read_tickets(args.input)
    results = run(OllamaClient(model=args.model), tickets)
    write_results(args.output, results)

    stats = accuracy(results)
    print(f"Tickets: {stats['total']}  valid answers: {stats['valid']}")
    print(f"Category accuracy: {stats['category']:.0%}")
    print(f"Priority accuracy: {stats['priority']:.0%}")
    for r in results:
        if r["error"]:
            print(f"  ticket {r['id']}: {r['error']}")
        elif (r["predicted_category"], r["predicted_priority"]) != (r["expected_category"], r["expected_priority"]):
            print(
                f"  ticket {r['id']}: expected {r['expected_category']}/{r['expected_priority']}, "
                f"got {r['predicted_category']}/{r['predicted_priority']}"
            )


if __name__ == "__main__":
    main()