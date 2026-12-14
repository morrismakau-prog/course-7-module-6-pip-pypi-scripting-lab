"""Domain models for the task CLI: Task and User."""
from __future__ import annotations

from datetime import datetime


class Task:
    """A single to-do item."""

    def __init__(self, task_id: int, title: str, completed: bool = False,
                 created_at: str | None = None):
        title = title.strip()
        if not title:
            raise ValueError("Task title cannot be empty.")
        self.task_id = task_id
        self.title = title
        self.completed = completed
        self.created_at = created_at or datetime.now().isoformat(timespec="seconds")

    def complete(self) -> None:
        """Mark the task as done. Completing twice is an error."""
        if self.completed:
            raise ValueError(f"Task {self.task_id} is already complete.")
        self.completed = True

    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "title": self.title,
            "completed": self.completed,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(**data)

    def __str__(self) -> str:
        mark = "x" if self.completed else " "
        return f"[{mark}] {self.task_id}. {self.title}"


class User:
    """A user account that owns a list of tasks."""

    def __init__(self, name: str, tasks: list[Task] | None = None):
        self.name = name
        self.tasks = tasks or []

    def _next_id(self) -> int:
        return max((t.task_id for t in self.tasks), default=0) + 1

    def add_task(self, title: str) -> Task:
        task = Task(self._next_id(), title)
        self.tasks.append(task)
        return task

    def get_task(self, task_id: int) -> Task:
        for task in self.tasks:
            if task.task_id == task_id:
                return task
        raise LookupError(f"{self.name} has no task with id {task_id}.")

    def complete_task(self, task_id: int) -> Task:
        task = self.get_task(task_id)
        task.complete()
        return task

    def to_dict(self) -> dict:
        return {"name": self.name, "tasks": [t.to_dict() for t in self.tasks]}

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(data["name"], [Task.from_dict(t) for t in data["tasks"]])
