"""Declarative button grid data. No Streamlit/engine dependency."""

from __future__ import annotations

from enum import Enum, auto
from typing import NamedTuple


class ButtonKind(Enum):
    DIGIT = auto()
    OPERATOR = auto()
    FUNCTION = auto()
    EQUALS = auto()
    MEMORY = auto()


class ButtonSpec(NamedTuple):
    label: str
    kind: ButtonKind
    action: str


D = ButtonKind.DIGIT
OP = ButtonKind.OPERATOR
FN = ButtonKind.FUNCTION
EQ = ButtonKind.EQUALS
MEM = ButtonKind.MEMORY

# Short token embedded in each button's widget key (e.g. "btn-op-add") so
# theme.py can color buttons by kind via Streamlit's "st-key-<key>" class,
# without depending on any Streamlit-internal DOM structure.
KEY_TOKEN = {
    D: "digit",
    OP: "op",
    FN: "fn",
    EQ: "eq",
    MEM: "mem",
}

BASIC_GRID: list[list[ButtonSpec]] = [
    [ButtonSpec("AC", FN, "clear"), ButtonSpec("+/-", FN, "sign"), ButtonSpec("%", FN, "percent"), ButtonSpec("÷", OP, "op:divide")],
    [ButtonSpec("7", D, "digit:7"), ButtonSpec("8", D, "digit:8"), ButtonSpec("9", D, "digit:9"), ButtonSpec("×", OP, "op:multiply")],
    [ButtonSpec("4", D, "digit:4"), ButtonSpec("5", D, "digit:5"), ButtonSpec("6", D, "digit:6"), ButtonSpec("-", OP, "op:subtract")],
    [ButtonSpec("1", D, "digit:1"), ButtonSpec("2", D, "digit:2"), ButtonSpec("3", D, "digit:3"), ButtonSpec("+", OP, "op:add")],
    [ButtonSpec("0", D, "digit:0"), ButtonSpec(".", D, "point"), ButtonSpec("⌫", FN, "backspace"), ButtonSpec("=", EQ, "equals")],
]

SCIENTIFIC_EXTRA: list[list[ButtonSpec]] = [
    [ButtonSpec("MC", MEM, "mem:clear"), ButtonSpec("MR", MEM, "mem:recall"), ButtonSpec("M+", MEM, "mem:add"), ButtonSpec("M-", MEM, "mem:subtract")],
    [ButtonSpec("x²", FN, "square"), ButtonSpec("√x", FN, "sqrt"), ButtonSpec("1/x", FN, "reciprocal"), ButtonSpec("xʸ", OP, "op:power")],
    [ButtonSpec("sin", FN, "sin"), ButtonSpec("cos", FN, "cos"), ButtonSpec("tan", FN, "tan"), ButtonSpec("π", FN, "const:pi")],
    [ButtonSpec("log", FN, "log10"), ButtonSpec("ln", FN, "ln"), ButtonSpec("x³", FN, "cube"), ButtonSpec("e", FN, "const:e")],
]

SCIENTIFIC_GRID: list[list[ButtonSpec]] = SCIENTIFIC_EXTRA + BASIC_GRID
