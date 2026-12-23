# Intelligent Workflow Automation

A simple base project: a small workflow engine plus a decision layer that classifies,
prioritizes and routes work automatically.

## Files
- `engine.py` – DAG-based workflow engine (dependencies, conditions, retries, logging)
- `intelligence.py` – keyword-based classifier, priority scoring, routing (replaceable by an ML/LLM model)
- `main.py` – demo: automated support-ticket handling

## Run
    python main.py          # Python 3.9+, no extra packages

## Extend
- Replace `classify()` with an LLM/ML call.
- Add tasks with `@wf.task(depends_on=[...], retries=N, condition=...)`.
- Load tickets from email/API/DB instead of the sample list; add a scheduler (cron/APScheduler).
