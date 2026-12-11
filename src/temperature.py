import tkinter as tk
from tkinter import ttk

from . import convert_temp
from . import utils
from .history import DebouncedHistory


NAMES = {"c": "Celsius", "f": "Fahrenheit", "k": "Kelvin"}
SYMBOLS = {"c": "°C", "f": "°F", "k": "K"}
CONVERSIONS = {
    "c": {"f": convert_temp.convert_celToFah, "k": convert_temp.convert_celToKel},
    "f": {"c": convert_temp.convert_fahToCel, "k": convert_temp.convert_fahToKel},
    "k": {"c": convert_temp.convert_kelToCel, "f": convert_temp.convert_kelTofah},
}


def TemperatureConverter(parent: tk.Widget, on_status=None, state=None) -> ttk.Frame:
    frame = ttk.Frame(parent, padding=16)
    frame.columnconfigure(1, weight=1)
    history = DebouncedHistory(frame, state)

    variables = {key: tk.StringVar(master=frame) for key in ("c", "f", "k")}
    cel_temp, fah_temp, kel_temp = variables.values()
    # True while this frame writes the fields itself.
    updating = False
    recording = True
    source_key = None

    def set_status(message: str, style: str = "info") -> None:
        if on_status:
            on_status(message, style)

    def put(key, text):
        nonlocal updating
        updating = True
        try:
            variables[key].set(text)
        finally:
            updating = False

    def clear_others(key):
        for other in variables:
            if other != key:
                put(other, "")

    def convert(report=True, commit=False):
        key = source_key
        if key is None:
            return
        raw = variables[key].get().strip()
        if not raw:
            history.cancel()
            clear_others(key)
            if report:
                set_status("Enter a temperature value", "info")
            return
        amount = utils.parse_number(raw)
        try:
            if amount == "invalid":
                raise ValueError("Enter a valid number")
            if key == "k" and amount < 0:
                raise ValueError("Kelvin cannot be negative")
            values = {
                other: function(amount)
                for other, function in CONVERSIONS[key].items()
            }
        except (OverflowError, ValueError) as error:
            history.cancel()
            clear_others(key)
            if report:
                set_status(str(error), "error")
            return

        precision = state.precision if state else 4
        scientific = state.use_scientific if state else False
        shown = {
            other: utils.format_number(value, precision, scientific)
            for other, value in values.items()
        }
        for other, text in shown.items():
            put(other, text)
        if not report:
            return
        set_status(f"✓ Converted from {NAMES[key]}", "success")
        if recording:
            parts = [f"{raw}{SYMBOLS[key]}"]
            parts += [f"{text}{SYMBOLS[other]}" for other, text in shown.items()]
            history.schedule(
                " = ".join(parts),
                {"tab": "temperature", "field": key, "amount": raw},
                now=commit,
            )

    def edited(key):
        def callback(*_):
            nonlocal source_key
            if not updating:
                source_key = key
                convert()
        return callback

    def restore(source):
        nonlocal recording
        key = source.get("field")
        if key not in variables:
            return False
        history.cancel()
        recording = False
        try:
            variables[key].set(source.get("amount", ""))
        finally:
            recording = True
        return True

    def copy_all(event=None):
        results = []
        if cel_temp.get():
            results.append(f"C: {cel_temp.get()}")
        if fah_temp.get():
            results.append(f"F: {fah_temp.get()}")
        if kel_temp.get():
            results.append(f"K: {kel_temp.get()}")
        if results:
            utils.copy_to_clipboard(frame, " | ".join(results))
            set_status("✓ Copied to clipboard", "success")

    def reset(event=None):
        nonlocal source_key
        history.cancel()
        source_key = None
        for key in variables:
            put(key, "")
        cel_entry.focus()
        set_status("Cleared values", "info")

    ttk.Label(frame, text="Temperature Converter", style="Header.TLabel").grid(
        row=0, column=0, columnspan=2, sticky="w", pady=(0, 16)
    )

    ttk.Label(frame, text="Celsius", style="TLabel").grid(
        row=1, column=0, sticky="e", padx=(0, 12), pady=6
    )
    cel_entry = ttk.Entry(frame, textvariable=cel_temp)
    cel_entry.grid(row=1, column=1, sticky="ew", pady=6)

    ttk.Label(frame, text="Fahrenheit", style="TLabel").grid(
        row=2, column=0, sticky="e", padx=(0, 12), pady=6
    )
    fah_entry = ttk.Entry(frame, textvariable=fah_temp)
    fah_entry.grid(row=2, column=1, sticky="ew", pady=6)

    ttk.Label(frame, text="Kelvin", style="TLabel").grid(
        row=3, column=0, sticky="e", padx=(0, 12), pady=6
    )
    kel_entry = ttk.Entry(frame, textvariable=kel_temp)
    kel_entry.grid(row=3, column=1, sticky="ew", pady=6)

    action_toolbar = ttk.Frame(frame)
    action_toolbar.grid(row=4, column=1, sticky="ew", pady=(18, 0))

    reset_btn = ttk.Button(action_toolbar, text="↺ Reset", command=reset)
    reset_btn.pack(side="left")

    copy_btn = ttk.Button(action_toolbar, text="📋 Copy All", command=copy_all)
    copy_btn.pack(side="right")

    for key, variable in variables.items():
        variable.trace_add("write", edited(key))
    for entry in (cel_entry, fah_entry, kel_entry):
        entry.bind("<Return>", lambda event: convert(commit=True))

    frame.copy_result = copy_all
    frame.reset_tab = reset
    frame.refresh = lambda: convert(report=False)
    frame.restore = restore

    cel_entry.focus()
    return frame
