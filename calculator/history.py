"""JSON-backed calculation history. No Streamlit dependency."""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

GMT_PLUS_5 = timezone(timedelta(hours=5))

DEFAULT_HISTORY_PATH = Path(__file__).resolve().parent / "data" / "history.json"
DEFAULT_LIST = "all"


def _dedupe_lists(names: list[str]) -> list[str]:
    """Deduplicate list names while preserving order and always keeping DEFAULT_LIST first."""
    seen: set[str] = {DEFAULT_LIST}
    result: list[str] = [DEFAULT_LIST]
    for raw in names:
        cleaned = raw.strip()
        if cleaned and cleaned.lower() != DEFAULT_LIST and cleaned not in seen:
            seen.add(cleaned)
            result.append(cleaned)
    return result


@dataclass
class HistoryStore:
    path: Path = DEFAULT_HISTORY_PATH

    @property
    def lists_path(self) -> Path:
        return self.path.parent / "lists.json"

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

    def _load_lists(self) -> list[str]:
        if not self.lists_path.exists():
            return []
        text = self.lists_path.read_text().strip()
        if not text:
            return []
        return [name for name in json.loads(text) if isinstance(name, str) and name.strip()]

    def _save_lists(self, lists: list[str]) -> None:
        self.lists_path.parent.mkdir(parents=True, exist_ok=True)
        self.lists_path.write_text(json.dumps(lists, indent=2))

    def _normalize_entry(self, entry: dict) -> dict:
        normalized = dict(entry)
        name = normalized.get("name")
        normalized["name"] = name.strip() if isinstance(name, str) and name.strip() else "Untitled"
        raw_lists = normalized.get("lists")
        normalized["lists"] = _dedupe_lists(raw_lists if isinstance(raw_lists, list) else [])
        return normalized

    def add(
        self,
        expression: str,
        result: str,
        memory: float,
        name: str | None = None,
        lists: list[str] | None = None,
    ) -> dict:
        records = self._load()
        resolved_name = name.strip() if name and name.strip() else f"Calculation {len(records) + 1}"
        entry = {
            "id": uuid.uuid4().hex,
            "timestamp": datetime.now(GMT_PLUS_5).isoformat(timespec="seconds"),
            "expression": expression,
            "result": result,
            "memory": memory,
            "name": resolved_name,
            "lists": _dedupe_lists(lists or []),
        }
        records.append(entry)
        self._save(records)
        return entry

    def entries(self, list_name: str | None = None) -> list[dict]:
        items = [self._normalize_entry(e) for e in self._load()]
        items.sort(key=lambda e: e["timestamp"], reverse=True)
        if list_name and list_name != DEFAULT_LIST:
            return [e for e in items if list_name in e["lists"]]
        return items

    def rename(self, entry_id: str, new_name: str) -> bool:
        records = self._load()
        for entry in records:
            if entry.get("id") == entry_id:
                entry["name"] = new_name.strip() or "Untitled"
                self._save(records)
                return True
        return False

    def delete(self, entry_id: str) -> bool:
        records = self._load()
        filtered = [entry for entry in records if entry.get("id") != entry_id]
        if len(filtered) == len(records):
            return False
        self._save(filtered)
        return True

    def get_lists(self) -> list[str]:
        custom = list(self._load_lists())
        for entry in self._load():
            for name in entry.get("lists", []):
                if isinstance(name, str):
                    custom.append(name)
        return _dedupe_lists(custom)

    def create_list(self, name: str) -> str:
        cleaned = name.strip()
        if not cleaned:
            return ""
        if cleaned.lower() == DEFAULT_LIST:
            return DEFAULT_LIST
        existing = self._load_lists()
        for item in existing:
            if item.lower() == cleaned.lower():
                return item
        existing.append(cleaned)
        self._save_lists(existing)
        return cleaned

    def set_entry_lists(self, entry_id: str, lists: list[str]) -> bool:
        records = self._load()
        for entry in records:
            if entry.get("id") == entry_id:
                entry["lists"] = _dedupe_lists(lists)
                self._save(records)
                for name in entry["lists"]:
                    if name != DEFAULT_LIST:
                        self.create_list(name)
                return True
        return False
