"""Streamlit-aware rendering of the collapsible left history drawer."""

from __future__ import annotations

from datetime import datetime

import streamlit as st

from calculator.engine import CalculatorEngine
from calculator.history import DEFAULT_LIST, HistoryStore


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


def _render_list_header(store: HistoryStore, lists: list[str]) -> str:
    header_col, add_col = st.columns([4, 1], vertical_alignment="center")
    with header_col:
        st.markdown("**History**")
    with add_col:
        with st.popover("＋", help="Create a new list"):
            new_list_name = st.text_input("List name", key="new-list-name-input", placeholder="e.g. Taxes")
            if st.button("Create", key="btn-create-list"):
                created = store.create_list(new_list_name)
                if created:
                    st.session_state.active_list = created
                st.rerun()

    st.session_state.setdefault("active_list", DEFAULT_LIST)
    if st.session_state.active_list not in lists:
        st.session_state.active_list = DEFAULT_LIST

    selected = st.pills(
        "Lists",
        options=lists,
        default=st.session_state.active_list,
        selection_mode="single",
        label_visibility="collapsed",
        key="history-list-filter",
    )
    active_list = selected or DEFAULT_LIST
    st.session_state.active_list = active_list
    return active_list


def _render_entry_row(engine: CalculatorEngine, store: HistoryStore, entry: dict, all_lists: list[str]) -> None:
    entry_id = entry["id"]
    custom_options = [name for name in all_lists if name != DEFAULT_LIST]
    entry_custom_lists = [name for name in entry.get("lists", []) if name != DEFAULT_LIST]

    with st.container(key=f"hist-item-{entry_id}"):
        st.markdown(f"<div class='hist-entry-name'>{entry['name']}</div>", unsafe_allow_html=True)

        expr_col, edit_col, del_col = st.columns([5, 1.2, 1.2], vertical_alignment="center")
        with expr_col:
            st.button(
                f"{entry['expression']} = {entry['result']}",
                key=f"btn-hist-{entry_id}",
                on_click=restore_from_entry,
                args=(engine, entry),
            )
        with edit_col:
            with st.popover("✎", help="Rename or add to lists"):
                new_name = st.text_input("Name", value=entry["name"], key=f"rename-input-{entry_id}")
                selected_lists = st.multiselect(
                    "Lists",
                    options=custom_options,
                    default=entry_custom_lists,
                    key=f"lists-select-{entry_id}",
                )
                inline_new_list = st.text_input(
                    "Or create new list",
                    key=f"inline-new-list-{entry_id}",
                    placeholder="e.g. Shopping",
                )
                if st.button("Save", key=f"btn-hist-save-{entry_id}"):
                    store.rename(entry_id, new_name)
                    updated_lists = list(selected_lists)
                    if inline_new_list.strip():
                        created = store.create_list(inline_new_list)
                        if created and created != DEFAULT_LIST:
                            updated_lists.append(created)
                    store.set_entry_lists(entry_id, updated_lists)
                    st.rerun()
        with del_col:
            if st.button("🗑", key=f"btn-hist-del-{entry_id}", help="Delete calculation"):
                store.delete(entry_id)
                st.rerun()

        tags_suffix = f" · {', '.join(entry_custom_lists)}" if entry_custom_lists else ""
        st.caption(f"{_format_timestamp(entry['timestamp'])}{tags_suffix}")


def render_history_panel(engine: CalculatorEngine, store: HistoryStore) -> None:
    st.session_state.setdefault("history_open", False)

    if st.button("✕" if st.session_state.history_open else "☰", key="btn-hist-toggle"):
        st.session_state.history_open = not st.session_state.history_open
        st.rerun()

    with st.container(key="history-panel"):
        lists = store.get_lists()
        active_list = _render_list_header(store, lists)
        entries = store.entries(list_name=active_list)
        if not entries:
            msg = "No calculations yet" if active_list == DEFAULT_LIST else f"No calculations in '{active_list}'"
            st.caption(msg)
        for entry in entries:
            _render_entry_row(engine, store, entry, lists)
