"""Shared Tk widgets for the factor-based converter tabs."""

import tkinter as tk
from tkinter import ttk

from . import utils
from .categories import BY_KEY
from .history import DebouncedHistory


def build_converter(key, parent, on_status=None, state=None):
    """Build the live-conversion frame for one category."""
    category = BY_KEY[key]
    labels = category.unit_labels()
    names = {code: label for label, code in labels.items()}
    convert = category.converter.convert

    frame = ttk.Frame(parent, padding=16)
    frame.columnconfigure(1, weight=1)
    frame.rowconfigure(6, weight=1)
    history = DebouncedHistory(frame, state)

    pair = state.unit_pairs.get(key) if state else None
    if not pair or not set(pair) <= set(names):
        pair = category.default_pair

    input_value = tk.StringVar(master=frame)
    output_value = tk.StringVar(master=frame)
    source_unit = tk.StringVar(master=frame, value=names[pair[0]])
    target_unit = tk.StringVar(master=frame, value=names[pair[1]])
    recording = True

    def set_status(message, style="info"):
        if on_status:
            on_status(message, style)

    def render(amount):
        """Fill the all-units table, then return the amount in the target unit."""
        precision = state.precision if state else 6
        scientific = state.use_scientific if state else False
        source = labels[source_unit.get()]
        for row, (label, code) in enumerate(labels.items()):
            try:
                value = utils.format_number(
                    convert(amount, source, code), precision, scientific)
            except (OverflowError, ValueError):
                value = "—"
            table.item(str(row), values=(label, value))
        return utils.format_number(
            convert(amount, source, labels[target_unit.get()]), precision, scientific)

    def clear_results():
        output_value.set("")
        for row, label in enumerate(labels):
            table.item(str(row), values=(label, ""))

    def calculate(report=True, commit=False):
        raw = input_value.get().strip()
        if not raw:
            history.cancel()
            clear_results()
            if report:
                set_status("Enter a value to convert", "info")
            return
        amount = utils.parse_number(raw)
        if amount == "invalid":
            history.cancel()
            clear_results()
            if report:
                set_status("Input must be a finite number", "error")
            return
        if source_unit.get() not in labels or target_unit.get() not in labels:
            history.cancel()
            clear_results()
            if report:
                set_status("Pick both units", "info")
            return
        try:
            formatted = render(amount)
        except (OverflowError, ValueError) as error:
            # The table is already filled; only the selected result is invalid.
            history.cancel()
            output_value.set("")
            if report:
                set_status(str(error), "error")
            return

        output_value.set(formatted)
        if not report:
            return
        set_status(f"✓ Converted {source_unit.get()} to {target_unit.get()}", "success")
        if recording:
            history.schedule(
                f"{raw} {source_unit.get()} = {formatted} {target_unit.get()}",
                {"tab": key, "amount": raw, "from": labels[source_unit.get()],
                 "to": labels[target_unit.get()]},
                now=commit,
            )

    def units_changed(*_):
        if state and source_unit.get() in labels and target_unit.get() in labels:
            state.set_unit_pair(key, labels[source_unit.get()], labels[target_unit.get()])
        calculate()

    def reset():
        history.cancel()
        input_value.set("")
        clear_results()
        input_field.focus_set()
        set_status("Cleared values", "info")

    def swap_units(event=None):
        source, target = source_unit.get(), target_unit.get()
        source_unit.set(target)
        target_unit.set(source)
        set_status("Swapped units", "info")

    def copy_result(event=None):
        value = output_value.get().strip()
        if value:
            utils.copy_to_clipboard(frame, value)
            set_status("✓ Copied to clipboard", "success")

    def copy_row(event=None):
        for row in table.selection():
            value = str(table.item(row, "values")[1])
            if value:
                utils.copy_to_clipboard(frame, value)
                set_status(f"✓ Copied {table.item(row, 'values')[0]}", "success")
        return "break"

    def restore(source):
        """Reload a history entry without recording it again."""
        nonlocal recording
        if source.get("from") not in names or source.get("to") not in names:
            return False
        recording = False
        try:
            input_value.set("")
            source_unit.set(names[source["from"]])
            target_unit.set(names[source["to"]])
            input_value.set(source.get("amount", ""))
        finally:
            recording = True
        return True

    frame.swap_units = swap_units
    frame.copy_result = copy_result
    frame.reset_tab = reset
    frame.refresh = lambda: calculate(report=False)
    frame.restore = restore

    ttk.Label(frame, text=category.title, style="Header.TLabel").grid(
        row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
    for row, text in enumerate(("Amount", "From", "To", "Result"), start=1):
        ttk.Label(frame, text=text).grid(
            row=row, column=0, sticky="e", padx=(0, 12), pady=3)

    input_field = ttk.Entry(frame, textvariable=input_value)
    input_field.grid(row=1, column=1, sticky="ew", pady=3)
    from_combo = ttk.Combobox(
        frame, textvariable=source_unit, state="readonly", values=list(labels))
    from_combo.grid(row=2, column=1, sticky="ew", pady=3)
    to_combo = ttk.Combobox(
        frame, textvariable=target_unit, state="readonly", values=list(labels))
    to_combo.grid(row=3, column=1, sticky="ew", pady=3)
    ttk.Entry(frame, textvariable=output_value, state="readonly").grid(
        row=4, column=1, sticky="ew", pady=3)

    toolbar = ttk.Frame(frame, padding=0)
    toolbar.grid(row=5, column=1, sticky="ew", pady=(6, 6))
    ttk.Button(toolbar, text="↺ Reset", command=reset).pack(side="left")
    ttk.Button(toolbar, text="📋 Copy Result", command=copy_result).pack(side="right")
    ttk.Button(toolbar, text="⇄ Swap Units", command=swap_units).pack(
        side="right", padx=(0, 8))

    table_box = ttk.Frame(frame, padding=0)
    table_box.grid(row=6, column=0, columnspan=2, sticky="nsew")
    table_box.columnconfigure(0, weight=1)
    table_box.rowconfigure(0, weight=1)
    table = ttk.Treeview(
        table_box, columns=("unit", "value"), show="headings", height=3,
        selectmode="browse", name="all_units")
    table.heading("unit", text="All units (double-click to copy)", anchor="w")
    table.heading("value", text="Value", anchor="w")
    table.column("unit", width=220)
    table.column("value", width=180)
    for row, label in enumerate(labels):
        table.insert("", "end", iid=str(row), values=(label, ""))
    scrollbar = ttk.Scrollbar(table_box, orient="vertical", command=table.yview)
    table.configure(yscrollcommand=scrollbar.set)
    table.grid(row=0, column=0, sticky="nsew")
    scrollbar.grid(row=0, column=1, sticky="ns")
    for sequence in ("<Double-1>", "<Return>", "<<Copy>>"):
        table.bind(sequence, copy_row)

    input_value.trace_add("write", lambda *_: calculate())
    source_unit.trace_add("write", units_changed)
    target_unit.trace_add("write", units_changed)
    for widget in (input_field, from_combo, to_combo):
        widget.bind("<Return>", lambda event: calculate(commit=True))

    input_field.focus_set()
    return frame
