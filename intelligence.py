"""Lightweight 'intelligent' decision layer (rule-based, no external dependencies).

Swap `classify()` for an LLM or ML model later without changing the workflow.
"""
CATEGORIES = {
    "billing":   ["invoice", "refund", "charge", "payment", "billing", "subscription"],
    "technical": ["error", "bug", "crash", "not working", "login", "timeout", "failed"],
    "sales":     ["pricing", "quote", "demo", "upgrade", "plan", "enterprise"],
    "general":   [],
}
URGENT_WORDS = ["urgent", "asap", "immediately", "down", "outage", "critical", "cannot access"]
NEGATIVE_WORDS = ["angry", "terrible", "worst", "unacceptable", "disappointed", "frustrated"]


def classify(text):
    """Return (category, confidence 0-1) using keyword scoring."""
    text = text.lower()
    scores = {c: sum(k in text for k in kws) for c, kws in CATEGORIES.items() if kws}
    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return "general", 0.3
    total = sum(scores.values())
    return best, round(scores[best] / total, 2)


def priority_score(text):
    """Score 0-10 from urgency and negative sentiment cues."""
    text = text.lower()
    score = 2 + 3 * sum(w in text for w in URGENT_WORDS) + 2 * sum(w in text for w in NEGATIVE_WORDS)
    return min(score, 10)


def route(category, priority):
    team = {"billing": "Finance Team", "technical": "Support Engineers",
            "sales": "Sales Team", "general": "Helpdesk"}[category]
    return f"{team} (ESCALATED)" if priority >= 7 else team
