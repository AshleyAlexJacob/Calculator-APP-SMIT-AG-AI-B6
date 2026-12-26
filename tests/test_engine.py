import math

import pytest

from calculator.engine import CalculatorEngine, Operator


def test_simple_addition():
    e = CalculatorEngine()
    e.input_digit("7")
    e.input_operator(Operator.ADD)
    e.input_digit("3")
    e.equals()
    assert e.display_value == "10"


def test_chained_ops_are_left_to_right_not_precedence():
    e = CalculatorEngine()
    for d in "2":
        e.input_digit(d)
    e.input_operator(Operator.ADD)
    e.input_digit("3")
    e.input_operator(Operator.MULTIPLY)
    e.input_digit("4")
    e.equals()
    assert e.display_value == "20"


def test_clear_resets_state():
    e = CalculatorEngine()
    e.input_digit("5")
    e.input_operator(Operator.ADD)
    e.clear()
    assert e.display_value == "0"
    assert e.accumulator is None
    assert e.pending_operator is None
    assert e.error is False


def test_decimal_point_only_once():
    e = CalculatorEngine()
    e.input_digit("1")
    e.input_decimal_point()
    e.input_digit("5")
    e.input_decimal_point()
    e.input_digit("5")
    assert e.display_value == "1.55"


def test_toggle_sign():
    e = CalculatorEngine()
    e.input_digit("5")
    e.toggle_sign()
    assert e.display_value == "-5"
    e.toggle_sign()
    assert e.display_value == "5"


def test_percent():
    e = CalculatorEngine()
    e.input_digit("5")
    e.input_digit("0")
    e.percent()
    assert e.display_value == "0.5"


def test_backspace_removes_last_digit():
    e = CalculatorEngine()
    e.input_digit("1")
    e.input_digit("2")
    e.input_digit("3")
    e.backspace()
    assert e.display_value == "12"


def test_memory_add_recall_clear():
    e = CalculatorEngine()
    e.input_digit("5")
    e.memory_add()
    e.clear()
    e.memory_recall()
    assert e.display_value == "5"
    e.memory_clear()
    assert e.memory == 0.0


def test_memory_subtract():
    e = CalculatorEngine()
    e.input_digit("5")
    e.memory_add()
    e.clear()
    e.input_digit("2")
    e.memory_subtract()
    e.clear()
    e.memory_recall()
    assert e.display_value == "3"


def test_sqrt():
    e = CalculatorEngine()
    e.input_digit("1")
    e.input_digit("6")
    e.sqrt()
    assert e.display_value == "4"


def test_square():
    e = CalculatorEngine()
    e.input_digit("9")
    e.square()
    assert e.display_value == "81"


def test_power():
    e = CalculatorEngine()
    e.input_digit("2")
    e.power_pending()
    e.input_digit("1")
    e.input_digit("0")
    e.equals()
    assert e.display_value == "1024"


def test_sin_in_degrees():
    e = CalculatorEngine()
    e.input_digit("3")
    e.input_digit("0")
    e.sin()
    assert float(e.display_value) == pytest.approx(0.5, abs=1e-9)


def test_log10():
    e = CalculatorEngine()
    e.input_digit("1")
    e.input_digit("0")
    e.input_digit("0")
    e.log10()
    assert e.display_value == "2"


def test_divide_by_zero_sets_error_and_recovers():
    e = CalculatorEngine()
    e.input_digit("5")
    e.input_operator(Operator.DIVIDE)
    e.input_digit("0")
    e.equals()
    assert e.error is True
    assert e.display_value == "Error"

    e.input_digit("1")
    assert e.error is False
    assert e.display_value == "1"


def test_sqrt_of_negative_sets_error():
    e = CalculatorEngine()
    e.input_digit("9")
    e.toggle_sign()
    e.sqrt()
    assert e.error is True
    assert e.display_value == "Error"


def test_history_trail_shows_all_operands_while_chaining():
    e = CalculatorEngine()
    e.input_digit("7")
    assert e.history_trail() == "7"
    e.input_operator(Operator.ADD)
    assert e.history_trail() == "7 +"
    e.input_digit("3")
    assert e.history_trail() == "7 + 3"
    e.input_operator(Operator.MULTIPLY)
    assert e.history_trail() == "7 + 3 ×"
    e.input_digit("4")
    assert e.history_trail() == "7 + 3 × 4"
    e.equals()
    assert e.history_trail() == "7 + 3 × 4 ="
    assert e.display_value == "40"


def test_history_trail_resets_on_fresh_entry_after_equals():
    e = CalculatorEngine()
    e.input_digit("5")
    e.input_operator(Operator.ADD)
    e.input_digit("2")
    e.equals()
    e.input_digit("9")
    assert e.history_trail() == "9"


def test_history_trail_resets_on_clear():
    e = CalculatorEngine()
    e.input_digit("5")
    e.input_operator(Operator.ADD)
    e.clear()
    assert e.history_trail() == ""


def test_constants():
    e = CalculatorEngine()
    e.constant_pi()
    assert float(e.display_value) == pytest.approx(math.pi, abs=1e-9)
    e.constant_e()
    assert float(e.display_value) == pytest.approx(math.e, abs=1e-9)
