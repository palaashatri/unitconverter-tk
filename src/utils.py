"""Utility functions for converters"""
import tkinter as tk


def format_number(value: float, precision: int, use_scientific: bool) -> str:
    """Format a number based on precision and scientific notation settings"""
    if use_scientific:
        return f"{value:.{precision}e}"
    fixed = f"{value:.{precision}f}"
    if "." in fixed:
        fixed = fixed.rstrip("0").rstrip(".")
    if value != 0:
        shown = float(fixed)
        lossy = abs(shown - value) > abs(value) * 0.005
        if lossy and (shown == 0 or abs(value) < 1e-4):
            mantissa, exponent = f"{value:.{max(precision, 1)}e}".split("e")
            return f"{mantissa.rstrip('0').rstrip('.')}e{exponent}"
    return "0" if fixed == "-0" else fixed


def parse_number(value: str):
    """Parse a number, supporting scientific notation and negatives"""
    value = value.strip()
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return "invalid"


def copy_to_clipboard(root: tk.Widget, text: str):
    """Copy text to system clipboard"""
    root.clipboard_clear()
    root.clipboard_append(text)
    root.update_idletasks()
