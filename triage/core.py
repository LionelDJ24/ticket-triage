import json
from dataclasses import dataclass

from .llm import LLMClient

CATEGORIES = ("network", "account_access", "hardware", "software", "email", "security")
PRIORITIES = ("low", "medium", "high", "critical")

SYSTEM_PROMPT = f"""You are an IT service desk assistant. You read one support ticket and classify it.

Answer with a single JSON object with exactly these keys:
- "category": one of {", ".join(CATEGORIES)}
- "priority": one of {", ".join(PRIORITIES)}
- "summary": one sentence in English, 20 words maximum

Categories:
- network: Wi-Fi, VPN, slow or unavailable network, internet or intranet access
- account_access: forgotten or locked password, missing permissions on a folder or an application
- hardware: physical equipment such as screen, keyboard, mouse, printer or computer
- software: an application crashes, does not install, or is unavailable
- email: mailbox, calendar, sending or receiving messages
- security: phishing, suspicious links or attachments, virus, ransomware, stolen or exposed credentials. If a ticket mentions a possible attack, choose security even if another category also fits.

Examples:
Ticket: Internet coupé dans tout le bâtiment. Depuis 8h, plus aucune connexion, environ 60 personnes ne peuvent plus travailler.
Answer: {{"category": "network", "priority": "critical", "summary": "Internet is down for the whole building, about 60 people cannot work."}}

Ticket: Ordinateur portable qui ne démarre plus. Je dois présenter un rapport à un client cet après-midi.
Answer: {{"category": "hardware", "priority": "high", "summary": "Laptop will not start and the user has a client presentation this afternoon."}}

Ticket: Logiciel de paie très lent. Il met plusieurs minutes à ouvrir un dossier, ça me ralentit mais je peux continuer.
Answer: {{"category": "software", "priority": "medium", "summary": "Payroll software is very slow, work is slowed down but possible."}}

Ticket: Deuxième écran. Je voudrais un deuxième écran pour être plus à l'aise, rien d'urgent.
Answer: {{"category": "hardware", "priority": "low", "summary": "User requests a second screen for comfort, not urgent."}}

Priority rules:
- critical: 4 or more people cannot work (a whole floor, team or department counts), or a security incident is in progress
- high: 1 to 3 people cannot work and have a deadline within 7 days
- medium: work is slowed down but still possible, no urgent deadline
- low: comfort request or minor issue, nobody is blocked

Answer with the JSON object only."""


class TriageError(Exception):
    """The model answer cannot be used."""


@dataclass(frozen=True)
class Triage:
    category: str
    priority: str
    summary: str


def parse_answer(text: str) -> Triage:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise TriageError(f"not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise TriageError("answer is not a JSON object")

    category = str(data.get("category", "")).strip().lower()
    priority = str(data.get("priority", "")).strip().lower()
    summary = str(data.get("summary", "")).strip()

    if category not in CATEGORIES:
        raise TriageError(f"unknown category: {category!r}")
    if priority not in PRIORITIES:
        raise TriageError(f"unknown priority: {priority!r}")
    if not summary:
        raise TriageError("empty summary")
    return Triage(category, priority, summary)


def triage_ticket(llm: LLMClient, subject: str, description: str) -> Triage:
    answer = llm.chat(SYSTEM_PROMPT, f"Subject: {subject}\nDescription: {description}")
    return parse_answer(answer)