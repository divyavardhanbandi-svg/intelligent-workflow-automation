"""Core workflow engine: tasks, dependencies, conditions, retries, logging."""
import logging
import time
from graphlib import TopologicalSorter

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("workflow")


class Task:
    def __init__(self, name, func, depends_on=None, retries=0, retry_delay=0.5, condition=None):
        self.name = name
        self.func = func
        self.depends_on = depends_on or []
        self.retries = retries
        self.retry_delay = retry_delay
        self.condition = condition  # callable(context) -> bool; task is skipped if False
        self.status = "pending"


class Workflow:
    def __init__(self, name):
        self.name = name
        self.tasks = {}

    def task(self, depends_on=None, retries=0, condition=None, name=None):
        """Decorator to register a function as a workflow task."""
        def decorator(func):
            task_name = name or func.__name__
            self.tasks[task_name] = Task(task_name, func, depends_on, retries, condition=condition)
            return func
        return decorator

    def _order(self):
        graph = {t.name: set(t.depends_on) for t in self.tasks.values()}
        return list(TopologicalSorter(graph).static_order())

    def run(self, context=None):
        """Run all tasks in dependency order. Each task receives and updates the shared context."""
        context = context if context is not None else {}
        log.info("Starting workflow '%s'", self.name)
        for t in self.tasks.values():
            t.status = "pending"

        for name in self._order():
            task = self.tasks[name]

            if any(self.tasks[d].status in ("failed", "skipped") for d in task.depends_on):
                task.status = "skipped"
                log.warning("Task '%s' skipped (upstream failed/skipped)", name)
                continue
            if task.condition and not task.condition(context):
                task.status = "skipped"
                log.info("Task '%s' skipped (condition not met)", name)
                continue

            for attempt in range(task.retries + 1):
                try:
                    result = task.func(context)
                    if isinstance(result, dict):
                        context.update(result)
                    task.status = "success"
                    log.info("Task '%s' succeeded", name)
                    break
                except Exception as exc:
                    log.error("Task '%s' failed (attempt %d/%d): %s", name, attempt + 1, task.retries + 1, exc)
                    if attempt < task.retries:
                        time.sleep(task.retry_delay)
                    else:
                        task.status = "failed"

        summary = {n: t.status for n, t in self.tasks.items()}
        log.info("Workflow '%s' finished: %s", self.name, summary)
        context["_summary"] = summary
        return context
