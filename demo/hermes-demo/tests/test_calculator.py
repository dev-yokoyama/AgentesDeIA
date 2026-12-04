"""Tests for the fictional demo project."""

from src.calculator import add, format_result


def test_add_positive_numbers():
    assert add(2, 3) == 5


def test_add_zero_edge_case():
    assert add(0, 0) == 0


def test_format_result():
    assert "Calculation completed" in format_result(5)
