# ticket-triage

A small Python tool that classifies IT support tickets with a local language model: for each ticket it proposes a **category**, a **priority** and a one-sentence **summary**, then measures how often it agrees with expected answers.

It is a miniature version of what service-management tools such as ServiceNow do with generative AI. It runs fully offline with [Ollama](https://ollama.com), so no data leaves the machine and no API key is needed.

> Learning project, built step by step with an AI coach. I ran every experiment below and recorded the results myself.

## How it works

```
data/tickets.csv  ->  triage (Python)  ->  local model (Ollama, llama3.2:3b)  ->  output/results.csv + accuracy report
```

1. `triage/llm.py` sends a system prompt and a ticket to the local model through Ollama's HTTP API (temperature 0, JSON output).
2. `triage/core.py` holds the prompt and **validates** the answer: valid JSON, known category, known priority, non-empty summary. An unusable answer is counted as an error instead of crashing the run.
3. `triage/evaluate.py` runs every ticket, compares the answers with the expected labels and computes the accuracy.

The model is accessed through a small `LLMClient` interface, so tests use a fake model and the project could later be pointed at a hosted model.

## Categories and priorities

| Category | Content |
|---|---|
| `network` | Wi-Fi, VPN, slow or unavailable network |
| `account_access` | Password, locked account, missing permissions |
| `hardware` | Screen, keyboard, mouse, printer, computer |
| `software` | An application crashes or is unavailable |
| `email` | Mailbox, calendar, sending or receiving messages |
| `security` | Phishing, suspicious links, virus, ransomware, exposed credentials |

| Priority | Rule |
|---|---|
| `critical` | 4 or more people cannot work, or a security incident is in progress |
| `high` | 1 to 3 people cannot work and have a deadline within 7 days |
| `medium` | Work is slowed down but still possible |
| `low` | Comfort request or minor issue |

## Getting started

Prerequisites: Python 3.12+, [Ollama](https://ollama.com).

```
ollama pull llama3.2:3b
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m triage
```

Options: `--input`, `--output`, `--model` (for example `--model llama3.2:1b` on a slower machine). Run the tests with `python -m pytest -q` and the linter with `ruff check .`.

## Results

20 synthetic tickets in French (`data/tickets.csv`) with expected answers that follow the rules above. I changed one thing at a time in the prompt and re-ran the same 20 tickets:

| Run | Change | Category | Priority |
|---|---|---|---|
| 1 | Baseline prompt | 70% | 45% |
| 2 | Description of each category | 90% | 55% |
| 3 | Numeric thresholds in the priority rules | 90% | 45% |
| 4 | Four worked examples (few-shot) | 90% | 50% |

Per-run outputs are in `output/` (`results_run1.csv` to `results_run3.csv`, and `results.csv` for run 4). All 20 answers were valid in every run.

What I take from it:
- Describing each category was the clearest gain: 70% to 90%.
- Priority stayed between 45% and 55% whatever I tried. With 20 tickets, one ticket is 5 points, so these differences are within noise.
- In run 4, 9 of the 10 priority errors were off by a single level. The model rarely misjudges badly, and some of my expected labels are themselves debatable.
- I kept the last version because it is the most complete and the easiest to explain, not because its score is significantly better.

## Limitations

- Only 20 synthetic tickets, drafted with AI assistance, so the figures are indicative and not a benchmark.
- A 3-billion-parameter model is far less reliable than a large hosted model; priority is the hardest part.
- The expected labels reflect my own rules and judgement.
- Not meant for production use.

## What I learned

- A model's answer must always be validated before it is used.
- Setting temperature to 0 and changing one thing at a time makes experiments comparable.
- A small test set can hide real differences: report the number of tickets, not only percentages.
- Putting a small interface (`LLMClient`) in front of the model makes the code testable with a fake.