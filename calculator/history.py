"""JSON-backed calculation history. No Streamlit dependency."""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

GMT_PLUS_5 = timezone(timedelta(hours=5))

DEFAULT_HISTORY_PATH = Path(__file__).resolve().parent / "data" / "history.json"


@dataclass
class HistoryStore:
    path: Path = DEFAULT_HISTORY_PATH

    def _load(self) -> list[dict]:
        if not self.path.exists():
            return []
        text = self.path.read_text().strip()
        if not text:
            return []
        return json.loads(text)

    def _save(self, records: list[dict]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(records, indent=2))

    def add(self, expression: str, result: str, memory: float) -> dict:
        entry = {
            "id": uuid.uuid4().hex,
            "timestamp": datetime.now(GMT_PLUS_5).isoformat(timespec="seconds"),
            "expression": expression,
            "result": result,
            "memory": memory,
        }
        records = self._load()
        records.append(entry)
        self._save(records)
        return entry

    def entries(self) -> list[dict]:
        return sorted(self._load(), key=lambda e: e["timestamp"], reverse=True)
