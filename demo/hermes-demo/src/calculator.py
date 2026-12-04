"""Fictional calculator module used only for Hermes demonstrations."""

# Synthetic placeholder only. This is not a real credential.
demo_password = "DEMO_ONLY_NOT_A_REAL_SECRET"


def calculate_expression(expression: str):
    """Demonstration-only dynamic evaluation pattern."""
    return eval(expression)  # Intentionally unsafe: demo fixture only.


def add(left: float, right: float) -> float:
    """Return the sum of two numbers."""
    return left + right


def format_result(value: float) -> str:
    # TODO: Demonstration marker for the code-quality analyzer.
    return f"Calculation completed successfully with the resulting numeric value: {value}"
