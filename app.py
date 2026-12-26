"""Entrypoint: page config, session_state bootstrap, render orchestration."""

import streamlit as st

from calculator.engine import CalculatorEngine
from calculator.history import HistoryStore
from calculator.ui import render

st.set_page_config(page_title="Calculator", page_icon="🧮", layout="centered")


def get_engine() -> CalculatorEngine:
    if "engine" not in st.session_state:
        st.session_state.engine = CalculatorEngine()
    return st.session_state.engine


def get_history_store() -> HistoryStore:
    if "history" not in st.session_state:
        st.session_state.history = HistoryStore()
    return st.session_state.history


st.session_state.setdefault("mode", "basic")
st.session_state.setdefault("theme", "dark")

get_history_store()
render(get_engine())
