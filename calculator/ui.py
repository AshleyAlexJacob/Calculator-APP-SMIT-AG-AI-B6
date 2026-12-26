"""The only Streamlit-aware module: renders the display, button grid, and toggles."""

from __future__ import annotations

import streamlit as st

from calculator.engine import CalculatorEngine, Operator
from calculator.history_panel import render_history_panel
from calculator.keyboard import inject_keyboard_bridge
from calculator.layout import BASIC_GRID, KEY_TOKEN, SCIENTIFIC_GRID, ButtonSpec
from calculator.theme import build_css, get_theme

_OPERATOR_MAP = {
    "add": Operator.ADD,
    "subtract": Operator.SUBTRACT,
    "multiply": Operator.MULTIPLY,
    "divide": Operator.DIVIDE,
    "power": Operator.POWER,
}


def dispatch_action(engine: CalculatorEngine, action: str) -> None:
    """Single entrypoint for both button clicks and keyboard input."""
    if action == "noop":
        return
    if action.startswith("digit:"):
        engine.input_digit(action.split(":", 1)[1])
        return
    if action.startswith("op:"):
        engine.input_operator(_OPERATOR_MAP[action.split(":", 1)[1]])
        return
    if action.startswith("const:"):
        name = action.split(":", 1)[1]
        {"pi": engine.constant_pi, "e": engine.constant_e}[name]()
        return
    if action.startswith("mem:"):
        name = action.split(":", 1)[1]
        {
            "add": engine.memory_add,
            "subtract": engine.memory_subtract,
            "recall": engine.memory_recall,
            "clear": engine.memory_clear,
        }[name]()
        return
    if action == "equals":
        had_pending = engine.pending_operator is not None
        engine.equals()
        if had_pending and not engine.error and engine.tokens:
            expression = " ".join(engine.tokens[:-1])
            if expression:
                st.session_state.history.add(expression, engine.display_value, engine.memory)
        return

    simple_actions = {
        "clear": engine.clear,
        "sign": engine.toggle_sign,
        "percent": engine.percent,
        "backspace": engine.backspace,
        "point": engine.input_decimal_point,
        "sqrt": engine.sqrt,
        "square": engine.square,
        "cube": engine.cube,
        "reciprocal": engine.reciprocal,
        "sin": engine.sin,
        "cos": engine.cos,
        "tan": engine.tan,
        "log10": engine.log10,
        "ln": engine.ln,
    }
    if action in simple_actions:
        simple_actions[action]()


def _render_button(engine: CalculatorEngine, spec: ButtonSpec) -> None:
    if not spec.label:
        st.write("")
        return
    action_slug = spec.action.replace(":", "-")
    key = f"btn-{KEY_TOKEN[spec.kind]}-{action_slug}"
    st.button(spec.label, key=key, on_click=dispatch_action, args=(engine, spec.action))


def _render_grid(engine: CalculatorEngine, grid: list[list[ButtonSpec]]) -> None:
    for row in grid:
        cols = st.columns(len(row))
        for col, spec in zip(cols, row):
            with col:
                _render_button(engine, spec)


def _render_display(engine: CalculatorEngine) -> None:
    trail = engine.history_trail()
    memory_note = f"  M: {engine.memory:g}" if engine.memory else ""
    subtext = f"{trail}{memory_note}" if (trail or memory_note) else ""
    st.html(f'<div id="calc-subdisplay">{subtext}&nbsp;</div>')
    st.html(f'<div id="calc-display">{engine.display_value}</div>')


def _render_toggles() -> None:
    left, right = st.columns(2)
    with left:
        is_scientific = st.toggle("Scientific", value=st.session_state.mode == "scientific")
        st.session_state.mode = "scientific" if is_scientific else "basic"
    with right:
        is_dark = st.toggle("Dark mode", value=st.session_state.theme == "dark")
        st.session_state.theme = "dark" if is_dark else "light"


def render(engine: CalculatorEngine) -> None:
    theme = get_theme(st.session_state.theme)
    st.html(build_css(theme, st.session_state.mode, st.session_state.get("history_open", False)))

    render_history_panel(engine, st.session_state.history)

    _render_toggles()
    st.write("")
    _render_display(engine)
    st.write("")

    grid = SCIENTIFIC_GRID if st.session_state.mode == "scientific" else BASIC_GRID
    _render_grid(engine, grid)

    inject_keyboard_bridge()
