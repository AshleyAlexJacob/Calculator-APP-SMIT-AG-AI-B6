"""Streamlit-aware rendering of the collapsible left history drawer."""

from __future__ import annotations

from datetime import datetime

import streamlit as st

from calculator.engine import CalculatorEngine
from calculator.history import HistoryStore


def restore_from_entry(engine: CalculatorEngine, entry: dict) -> None:
    """Rehydrate engine state from a history entry, as if `=` had just been pressed."""
    engine.display_value = entry["result"]
    engine.tokens = [*entry["expression"].split(" "), "="] if entry["expression"] else []
    engine.accumulator = None
    engine.pending_operator = None
    engine.awaiting_new_value = True
    engine.error = False
    engine.memory = entry.get("memory", engine.memory)


def _format_timestamp(timestamp: str) -> str:
    return datetime.fromisoformat(timestamp).strftime("%d %b %Y, %I:%M %p")


def render_history_panel(engine: CalculatorEngine, store: HistoryStore) -> None:
    st.session_state.setdefault("history_open", False)

    if st.button("✕" if st.session_state.history_open else "☰", key="btn-hist-toggle"):
        st.session_state.history_open = not st.session_state.history_open
        st.rerun()

    with st.container(key="history-panel"):
        st.markdown("**History**")
        entries = store.entries()
        if not entries:
            st.caption("No calculations yet")
        for entry in entries:
            st.button(
                f"{entry['expression']} = {entry['result']}",
                key=f"btn-hist-{entry['id']}",
                on_click=restore_from_entry,
                args=(engine, entry),
            )
            st.caption(_format_timestamp(entry["timestamp"]))
