"""
Ticket AI Model
===============
Groups and auto-answers support tickets using keyword classification.
Categories: Authentication, Account Access, HR/Leave
"""

import json
import re
from dataclasses import dataclass, field
from typing import Optional

# ─── Data Models ────────────────────────────────────────────────────────────

@dataclass
class Ticket:
    id: int
    text: str
    category: Optional[str] = None
    intent: Optional[str] = None
    answer: Optional[str] = None
    confidence: float = 0.0

# ─── Knowledge Base ─────────────────────────────────────────────────────────

KNOWLEDGE_BASE = {
    "password_reset": {
        "category": "Authentication",
        "intent": "Password Reset",
        "answer": (
            "To reset your password:\n"
            "1. Go to the login page and click 'Forgot Password'.\n"
            "2. Enter your registered email address.\n"
            "3. Check your inbox for a reset link (valid for 30 minutes).\n"
            "4. Click the link, enter a new password, and confirm it.\n"
            "5. Log in with your new password.\n\n"
            "If you don't receive the email, check your spam folder or contact IT support."
        ),
    },
    "login_failed": {
        "category": "Account Access",
        "intent": "Login Issue",
        "answer": (
            "If you can't log in due to an incorrect password:\n"
            "1. Ensure Caps Lock is OFF and you're using the right email/username.\n"
            "2. Try resetting your password via 'Forgot Password' on the login page.\n"
            "3. If you've tried 5+ times, your account may be temporarily locked — "
            "wait 15 minutes or contact IT support at helpdesk@company.com.\n"
            "4. Clear your browser cache/cookies and try again.\n\n"
            "Still stuck? Raise a ticket with your employee ID for manual unlock."
        ),
    },
    "leave_balance": {
        "category": "HR / Leave",
        "intent": "Leave Balance Enquiry",
        "answer": (
            "To check your leave balance:\n"
            "1. Log in to the Employee Self-Service (ESS) portal.\n"
            "2. Navigate to My Leave → Leave Balance.\n"
            "3. You'll see all leave types (Annual, Sick, Casual, etc.) with available days.\n\n"
            "Alternatively, contact your HR Business Partner or email hr@company.com. "
            "Leave balances are updated every Monday."
        ),
    },
}

# ─── Classifier ─────────────────────────────────────────────────────────────

RULES = [
    {
        "key": "password_reset",
        "patterns": [
            r"forgot.{0,10}password",
            r"reset.{0,10}password",
            r"how.{0,15}reset",
            r"change.{0,10}password",
            r"recover.{0,10}password",
        ],
    },
    {
        "key": "login_failed",
        "patterns": [
            r"can.{0,5}t\s+log\s*(in|on)",
            r"unable\s+to\s+log",
            r"login\s+(fail|error|issue|problem)",
            r"password\s+is\s+incorrect",
            r"incorrect\s+password",
            r"wrong\s+password",
            r"sign.{0,5}in.{0,10}(fail|error|not\s+work)",
        ],
    },
    {
        "key": "leave_balance",
        "patterns": [
            r"leave\s+balance",
            r"see.{0,10}leave",
            r"check.{0,10}leave",
            r"how\s+(many|much).{0,15}leave",
            r"remaining\s+leave",
            r"vacation\s+balance",
            r"days\s+off",
        ],
    },
]


def classify_ticket(text: str) -> tuple[str, float]:
    """Returns (knowledge_key, confidence_score)."""
    text_lower = text.lower()
    scores = {}

    for rule in RULES:
        hits = sum(1 for p in rule["patterns"] if re.search(p, text_lower))
        if hits:
            scores[rule["key"]] = hits / len(rule["patterns"])

    if not scores:
        return "unknown", 0.0

    best = max(scores, key=scores.get)
    return best, round(scores[best], 2)


def process_ticket(ticket_id: int, text: str) -> Ticket:
    key, confidence = classify_ticket(text)
    ticket = Ticket(id=ticket_id, text=text, confidence=confidence)

    if key in KNOWLEDGE_BASE:
        info = KNOWLEDGE_BASE[key]
        ticket.category = info["category"]
        ticket.intent = info["intent"]
        ticket.answer = info["answer"]
    else:
        ticket.category = "Unclassified"
        ticket.intent = "Unknown"
        ticket.answer = (
            "We couldn't automatically categorise your request. "
            "A support agent will review and respond within 1 business day."
        )

    return ticket


def process_batch(tickets: list[dict]) -> list[Ticket]:
    return [process_ticket(t["id"], t["text"]) for t in tickets]


def group_by_category(tickets: list[Ticket]) -> dict[str, list[Ticket]]:
    groups: dict[str, list[Ticket]] = {}
    for t in tickets:
        groups.setdefault(t.category, []).append(t)
    return groups


def to_dict(ticket: Ticket) -> dict:
    return {
        "id": ticket.id,
        "text": ticket.text,
        "category": ticket.category,
        "intent": ticket.intent,
        "confidence": ticket.confidence,
        "answer": ticket.answer,
    }

# ─── CLI Demo ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    sample_tickets = [
        {"id": 1, "text": "I forgot my password, how to reset it?"},
        {"id": 2, "text": "I can't log in, as password is incorrect."},
        {"id": 3, "text": "How to see leave balance?"},
    ]

    print("=" * 60)
    print("  TICKET AI MODEL — Processing Results")
    print("=" * 60)

    results = process_batch(sample_tickets)
    groups = group_by_category(results)

    for category, items in groups.items():
        print(f"\n📁 CATEGORY: {category}")
        print("-" * 40)
        for t in items:
            print(f"\n  Ticket #{t.id}")
            print(f"  Query   : {t.text}")
            print(f"  Intent  : {t.intent}")
            print(f"  Confidence: {t.confidence:.0%}")
            print(f"  Answer  :")
            for line in t.answer.split("\n"):
                print(f"    {line}")

    print("\n" + "=" * 60)
    output = {"groups": {k: [to_dict(t) for t in v] for k, v in groups.items()}}
    with open("results.json", "w") as f:
        json.dump(output, f, indent=2)
    print("  Results saved to results.json")
    print("=" * 60)
