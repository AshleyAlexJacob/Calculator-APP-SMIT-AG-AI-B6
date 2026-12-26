import json

from calculator.history import DEFAULT_LIST, HistoryStore


def test_add_assigns_default_name_and_all_list(tmp_path):
    store = HistoryStore(path=tmp_path / "history.json")
    first = store.add("2 + 3", "5", 0.0)
    second = store.add("5 × 4", "20", 0.0)

    assert first["name"] == "Calculation 1"
    assert first["lists"] == [DEFAULT_LIST]
    assert second["name"] == "Calculation 2"
    assert second["lists"] == [DEFAULT_LIST]


def test_add_accepts_custom_name_and_lists(tmp_path):
    store = HistoryStore(path=tmp_path / "history.json")
    entry = store.add("100 ÷ 4", "25", 0.0, name="Split Bill", lists=["Dinner", "all", "Dinner"])

    assert entry["name"] == "Split Bill"
    assert entry["lists"] == [DEFAULT_LIST, "Dinner"]


def test_legacy_entries_normalize_name_and_lists(tmp_path):
    history_file = tmp_path / "history.json"
    history_file.write_text(
        json.dumps(
            [
                {
                    "id": "abc123",
                    "timestamp": "2026-12-26T10:00:00+05:00",
                    "expression": "1 + 1",
                    "result": "2",
                    "memory": 0.0,
                }
            ]
        )
    )
    store = HistoryStore(path=history_file)
    entries = store.entries()

    assert len(entries) == 1
    assert entries[0]["name"] == "Untitled"
    assert entries[0]["lists"] == [DEFAULT_LIST]


def test_rename_entry_persists_and_handles_missing_id(tmp_path):
    store = HistoryStore(path=tmp_path / "history.json")
    entry = store.add("9 + 1", "10", 0.0)

    assert store.rename(entry["id"], "  Rent Share  ") is True
    assert store.entries()[0]["name"] == "Rent Share"

    assert store.rename(entry["id"], "   ") is True
    assert store.entries()[0]["name"] == "Untitled"

    assert store.rename("nonexistent", "Nope") is False


def test_delete_entry_removes_only_target(tmp_path):
    store = HistoryStore(path=tmp_path / "history.json")
    first = store.add("1 + 1", "2", 0.0)
    second = store.add("2 + 2", "4", 0.0)

    assert store.delete(first["id"]) is True
    remaining = store.entries()
    assert [e["id"] for e in remaining] == [second["id"]]

    assert store.delete("missing-id") is False


def test_create_list_and_filter_entries(tmp_path):
    store = HistoryStore(path=tmp_path / "history.json")
    e1 = store.add("10 + 5", "15", 0.0, name="Lunch")
    e2 = store.add("50 × 2", "100", 0.0, name="Groceries")

    assert store.create_list("Food") == "Food"
    assert store.create_list("food") == "Food"
    assert store.create_list("all") == DEFAULT_LIST
    assert store.create_list("   ") == ""

    assert store.set_entry_lists(e1["id"], ["Food"]) is True
    assert store.set_entry_lists(e2["id"], ["Food", "Budget"]) is True
    assert store.set_entry_lists("missing", ["Food"]) is False

    assert store.get_lists() == [DEFAULT_LIST, "Food", "Budget"]
    assert {e["id"] for e in store.entries(DEFAULT_LIST)} == {e1["id"], e2["id"]}
    assert {e["id"] for e in store.entries("Food")} == {e1["id"], e2["id"]}
    assert [e["id"] for e in store.entries("Budget")] == [e2["id"]]

    # Removing e1 from Food keeps it in 'all'
    assert store.set_entry_lists(e1["id"], []) is True
    assert [e["id"] for e in store.entries("Food")] == [e2["id"]]
    assert {e["id"] for e in store.entries(DEFAULT_LIST)} == {e1["id"], e2["id"]}
