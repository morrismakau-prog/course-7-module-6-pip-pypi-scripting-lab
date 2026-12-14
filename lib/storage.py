"""JSON persistence so tasks survive between CLI runs."""
from __future__ import annotations

import json
from pathlib import Path

from lib.models import User


class TaskStore:
    def __init__(self, path: str | Path = "tasks.json"):
        self.path = Path(path)

    def load(self) -> dict[str, User]:
        if not self.path.exists():
            return {}
        try:
            with self.path.open(encoding="utf-8") as f:
                raw = json.load(f)
        except json.JSONDecodeError:
            raise ValueError(f"{self.path} is not valid JSON.") from None
        return {name: User.from_dict(data) for name, data in raw.items()}

    def save(self, users: dict[str, User]) -> None:
        payload = {name: user.to_dict() for name, user in users.items()}
        with self.path.open("w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
