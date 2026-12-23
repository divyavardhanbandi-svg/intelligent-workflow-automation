"""Demo: automated support-ticket workflow.

Flow: receive -> validate -> classify -> prioritize -> route
      -> (high priority) escalate | (low priority) auto_reply -> save_report
"""
import json
import random

from engine import Workflow
from intelligence import classify, priority_score, route

wf = Workflow("ticket-automation")


@wf.task()
def receive(ctx):
    ctx["text"] = ctx["ticket"].get("message", "").strip()


@wf.task(depends_on=["receive"])
def validate(ctx):
    if len(ctx["text"]) < 5:
        raise ValueError("Ticket message too short")


@wf.task(depends_on=["validate"])
def classify_ticket(ctx):
    category, confidence = classify(ctx["text"])
    return {"category": category, "confidence": confidence}


@wf.task(depends_on=["validate"])
def prioritize(ctx):
    return {"priority": priority_score(ctx["text"])}


@wf.task(depends_on=["classify_ticket", "prioritize"])
def assign(ctx):
    return {"assigned_to": route(ctx["category"], ctx["priority"])}


@wf.task(depends_on=["assign"], condition=lambda c: c["priority"] >= 7)
def escalate(ctx):
    print(f"  >> ALERT: escalating ticket {ctx['ticket']['id']} to {ctx['assigned_to']}")
    return {"action": "escalated"}


@wf.task(depends_on=["assign"], retries=2, condition=lambda c: c["priority"] < 7)
def auto_reply(ctx):
    if random.random() < 0.3:  # simulate a flaky email service to show retries
        raise ConnectionError("Email service unavailable")
    print(f"  >> Auto-reply sent for ticket {ctx['ticket']['id']}")
    return {"action": "auto_replied"}


@wf.task(depends_on=["assign"])
def save_report(ctx):
    pass  # placeholder; reporting is done below so skipped branches don't block it


if __name__ == "__main__":
    tickets = [
        {"id": 1, "message": "URGENT: login not working and our site is down, this is unacceptable!"},
        {"id": 2, "message": "Can I get a refund for last month's invoice charge?"},
        {"id": 3, "message": "Do you have enterprise pricing and a demo?"},
        {"id": 4, "message": "hi"},
    ]
    results = []
    for t in tickets:
        print(f"\n=== Ticket {t['id']} ===")
        ctx = wf.run({"ticket": t})
        results.append({k: v for k, v in ctx.items() if k not in ("ticket", "text")} | {"id": t["id"]})

    with open("report.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\nReport saved to report.json")
