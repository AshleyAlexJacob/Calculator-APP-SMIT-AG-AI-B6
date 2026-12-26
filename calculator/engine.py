"""Pure-Python calculator state machine. No Streamlit dependency."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum, auto

MAX_DIGITS = 15


class Operator(Enum):
    ADD = auto()
    SUBTRACT = auto()
    MULTIPLY = auto()
    DIVIDE = auto()
    POWER = auto()


_OPERATOR_FUNCS = {
    Operator.ADD: lambda a, b: a + b,
    Operator.SUBTRACT: lambda a, b: a - b,
    Operator.MULTIPLY: lambda a, b: a * b,
    Operator.DIVIDE: lambda a, b: a / b,
    Operator.POWER: lambda a, b: a**b,
}

_OPERATOR_SYMBOLS = {
    Operator.ADD: "+",
    Operator.SUBTRACT: "-",
    Operator.MULTIPLY: "×",
    Operator.DIVIDE: "÷",
    Operator.POWER: "^",
}


@dataclass
class CalculatorEngine:
    display_value: str = "0"
    accumulator: float | None = None
    pending_operator: Operator | None = None
    memory: float = 0.0
    awaiting_new_value: bool = True
    error: bool = False
    tokens: list[str] = field(default_factory=list)
    """Committed operand/operator history, excluding the number being typed right now."""

    def history_trail(self) -> str:
        """Full operand history for display: committed tokens plus the in-progress entry."""
        if self.awaiting_new_value:
            return " ".join(self.tokens)
        return " ".join([*self.tokens, self.display_value])

    def input_digit(self, digit: str) -> None:
        if self.error:
            self.clear()

        if self.awaiting_new_value:
            if self.pending_operator is None:
                self.tokens = []
            self.display_value = digit if digit != "0" else "0"
            self.awaiting_new_value = False
            return

        if self.display_value == "0":
            self.display_value = digit
        elif len(self.display_value.replace(".", "").replace("-", "")) < MAX_DIGITS:
            self.display_value += digit

    def input_decimal_point(self) -> None:
        if self.error:
            self.clear()

        if self.awaiting_new_value:
            if self.pending_operator is None:
                self.tokens = []
            self.display_value = "0."
            self.awaiting_new_value = False
            return

        if "." not in self.display_value:
            self.display_value += "."

    def input_operator(self, op: Operator) -> None:
        if self.error:
            return

        symbol = _OPERATOR_SYMBOLS[op]

        if self.pending_operator is not None and not self.awaiting_new_value:
            self.tokens.append(self.display_value)
            self._apply_pending()
            self.tokens.append(symbol)
        elif self.accumulator is None:
            self.tokens = [self.display_value, symbol]
            self.accumulator = float(self.display_value)
        else:
            # Operator pressed again with no new digits typed: swap the trailing symbol.
            if self.tokens:
                self.tokens[-1] = symbol
            else:
                self.tokens = [symbol]

        self.pending_operator = op
        self.awaiting_new_value = True

    def equals(self) -> None:
        if self.error:
            return
        if self.pending_operator is not None:
            self.tokens.append(self.display_value)
            self._apply_pending()
            self.tokens.append("=")
        self.pending_operator = None
        self.accumulator = None
        self.awaiting_new_value = True

    def clear(self) -> None:
        self.display_value = "0"
        self.accumulator = None
        self.pending_operator = None
        self.awaiting_new_value = True
        self.error = False
        self.tokens = []

    def toggle_sign(self) -> None:
        if self.error:
            return
        if self.display_value != "0":
            if self.display_value.startswith("-"):
                self.display_value = self.display_value[1:]
            else:
                self.display_value = "-" + self.display_value

    def percent(self) -> None:
        if self.error:
            return
        value = float(self.display_value) / 100
        self._set_display(value)

    def backspace(self) -> None:
        if self.error:
            self.clear()
            return
        if self.awaiting_new_value:
            return
        trimmed = self.display_value[:-1]
        if trimmed in ("", "-"):
            trimmed = "0"
        self.display_value = trimmed

    # -- Scientific -----------------------------------------------------

    def sqrt(self) -> None:
        self._apply_unary(lambda v: math.sqrt(v) if v >= 0 else self._fail())

    def square(self) -> None:
        self._apply_unary(lambda v: v**2)

    def cube(self) -> None:
        self._apply_unary(lambda v: v**3)

    def reciprocal(self) -> None:
        self._apply_unary(lambda v: 1 / v if v != 0 else self._fail())

    def sin(self) -> None:
        self._apply_unary(lambda v: math.sin(math.radians(v)))

    def cos(self) -> None:
        self._apply_unary(lambda v: math.cos(math.radians(v)))

    def tan(self) -> None:
        self._apply_unary(lambda v: math.tan(math.radians(v)))

    def log10(self) -> None:
        self._apply_unary(lambda v: math.log10(v) if v > 0 else self._fail())

    def ln(self) -> None:
        self._apply_unary(lambda v: math.log(v) if v > 0 else self._fail())

    def power_pending(self) -> None:
        self.input_operator(Operator.POWER)

    def constant_pi(self) -> None:
        self._set_display(math.pi)
        self.awaiting_new_value = True

    def constant_e(self) -> None:
        self._set_display(math.e)
        self.awaiting_new_value = True

    # -- Memory -----------------------------------------------------------

    def memory_add(self) -> None:
        if not self.error:
            self.memory += float(self.display_value)

    def memory_subtract(self) -> None:
        if not self.error:
            self.memory -= float(self.display_value)

    def memory_recall(self) -> None:
        if not self.error:
            self._set_display(self.memory)
            self.awaiting_new_value = True

    def memory_clear(self) -> None:
        self.memory = 0.0

    # -- Internal -----------------------------------------------------------

    def _apply_unary(self, func) -> None:
        if self.error:
            return
        value = func(float(self.display_value))
        if value is None:
            return
        self._set_display(value)
        self.awaiting_new_value = True

    def _apply_pending(self) -> None:
        if self.pending_operator is None:
            self.accumulator = float(self.display_value)
            return

        left = self.accumulator if self.accumulator is not None else 0.0
        right = float(self.display_value)

        try:
            result = _OPERATOR_FUNCS[self.pending_operator](left, right)
        except ZeroDivisionError:
            self._fail()
            return

        self._set_display(result)
        self.accumulator = result

    def _fail(self) -> None:
        self.display_value = "Error"
        self.error = True
        self.accumulator = None
        self.pending_operator = None
        self.awaiting_new_value = True
        self.tokens = []

    def _set_display(self, value: float) -> None:
        if math.isinf(value) or math.isnan(value):
            self._fail()
            return

        if value == int(value) and abs(value) < 10**MAX_DIGITS:
            self.display_value = str(int(value))
        else:
            formatted = f"{value:.10f}".rstrip("0").rstrip(".")
            self.display_value = formatted
