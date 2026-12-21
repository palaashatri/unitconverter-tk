"""Regression tests for the audit findings (issues #16 to #35)."""

import sys
import tkinter as tk
from tkinter import ttk
from pathlib import Path

import pytest

from app import build_main_window
from src import utils
from src.app_state import AppState
from src.persistence import load_settings, save_settings
from src.quick_convert import convert_expression
from src.unit_registry import resolve_unit


ROOT = Path(__file__).resolve().parents[1]
MOD = "Command" if sys.platform == "darwin" else "Control"


def _walk(widget):
    yield widget
    for child in widget.winfo_children():
        yield from _walk(child)


def _named(root, name):
    return next(w for w in _walk(root) if w.winfo_name() == name)


def _notebook(root):
    return next(w for w in _walk(root) if isinstance(w, ttk.Notebook))


def _frame(app, label):
    notebook = _notebook(app)
    return next(
        notebook.nametowidget(t) for t in notebook.tabs()
        if notebook.tab(t, "text") == label
    )


def _entries(frame):
    return [
        w for w in _walk(frame)
        if isinstance(w, ttk.Entry)
        and not isinstance(w, (ttk.Combobox, ttk.Spinbox))
    ]


def _combos(frame):
    return [w for w in _walk(frame) if isinstance(w, ttk.Combobox)]


def _wait(app, ms=650):
    done = tk.BooleanVar(master=app)
    app.after(ms, lambda: done.set(True))
    app.wait_variable(done)


@pytest.fixture
def make_app(tmp_path):
    apps, errors = [], []

    def make(name="settings.json"):
        try:
            app = build_main_window(settings_path=tmp_path / name)
        except tk.TclError as error:
            pytest.skip(f"Tk display is unavailable: {error}")
        app.report_callback_exception = lambda *args: errors.append(args)
        app.update()
        apps.append(app)
        return app

    yield make
    for app in apps:
        try:
            app.destroy()
        except tk.TclError:
            pass
    assert errors == []


@pytest.mark.parametrize("digit", range(1, 10))
def test_number_shortcuts_are_keys_not_mouse_buttons(make_app, digit):
    app = make_app()
    notebook = _notebook(app)
    notebook.select(11)
    entry = _named(app, "quick_convert_entry")
    entry.focus_force()
    app.update()
    entry.event_generate(f"<{MOD}-KeyPress-{digit}>")
    app.update()
    assert notebook.index("current") == digit - 1


def test_ctrl_tab_moves_between_categories(make_app):
    app = make_app()
    notebook = _notebook(app)
    entry = _named(app, "quick_convert_entry")
    entry.focus_force()
    app.update()
    entry.event_generate("<Control-Tab>")
    app.update()
    assert notebook.index("current") == 1
    entry.focus_force()
    app.update()
    entry.event_generate("<Control-Shift-Tab>")
    app.update()
    assert notebook.index("current") == 0


def test_edit_menu_has_no_dead_undo_items(make_app):
    app = make_app()
    menubar = app.nametowidget(app.cget("menu"))
    labels = []
    for menu in menubar.winfo_children():
        if isinstance(menu, tk.Menu) and menu.index("end") is not None:
            for index in range(menu.index("end") + 1):
                if menu.type(index) != "separator":
                    labels.append(menu.entrycget(index, "label"))
    assert "Undo" not in labels and "Redo" not in labels


def test_temperature_history_records_only_the_final_value(make_app):
    app = make_app()
    celsius = _entries(_frame(app, "Temperature"))[0]
    for character in "100":
        celsius.insert("end", character)
        app.update()
    _wait(app)
    assert app.app_state.history == ["100°C = 212°F = 373.15K"]


def test_clearing_a_temperature_field_is_not_an_error(make_app):
    app = make_app()
    celsius, fahrenheit, kelvin = _entries(_frame(app, "Temperature"))
    celsius.insert(0, "37")
    app.update()
    celsius.delete(0, "end")
    app.update()
    assert fahrenheit.get() == kelvin.get() == ""
    status = _named(app, "status_bar")
    assert app.getvar(status.cget("textvariable")) == "Enter a temperature value"


def test_preference_changes_reformat_results_without_new_history(make_app):
    app = make_app()
    celsius, fahrenheit, _ = _entries(_frame(app, "Temperature"))
    celsius.insert(0, "37.123456")
    quick = _named(app, "quick_convert_entry")
    quick.insert(0, "10 km in mi")
    _named(app, "quick_convert_button").invoke()
    _wait(app)
    history = list(app.app_state.history)

    spin = _named(app, "precision_spinbox")
    spin.set("1")
    spin.focus_force()
    app.update()
    spin.event_generate("<Return>")
    _wait(app)

    assert fahrenheit.get() == "98.8"
    assert _named(app, "quick_convert_result").cget("text") == "6.2 Miles"
    assert app.app_state.history == history


@pytest.mark.parametrize(
    "value,precision,expected",
    [
        (100.0, 0, "100"),
        (1e-15, 6, "1e-15"),
        (5.399568034557236e-07, 6, "5.399568e-07"),
        (-1e-12, 6, "-1e-12"),
        (0.0, 6, "0"),
        (-0.0, 6, "0"),
        (0.0001, 6, "0.0001"),
        (6.213711922, 6, "6.213712"),
    ],
)
def test_format_number_keeps_small_and_round_values(value, precision, expected):
    assert utils.format_number(value, precision, False) == expected


def test_release_version_is_written_at_build_time(tmp_path):
    import subprocess

    target = tmp_path / "_build_version.py"
    script = ROOT / "scripts" / "write_version.py"
    subprocess.run([sys.executable, str(script), "3.4.5", str(target)], check=True)
    assert target.read_text(encoding="utf-8").strip().endswith('VERSION = "3.4.5"')
    bad = subprocess.run([sys.executable, str(script), "3.4\n", str(target)])
    assert bad.returncode != 0
    workflow = (ROOT / ".github/workflows/cross-platform-release.yml").read_text(
        encoding="utf-8")
    assert workflow.count("scripts/write_version.py") == 3


@pytest.mark.parametrize(
    "expression,expected",
    [
        ("5 lb to kg", 2.26796185),
        ("2 oz to g", 56.69904625),
        ("1 stone to lb", 14),
        ("1 t to kg", 1000),
        ("1 GiB to MB", 1073.741824),
        ("5ft to m", 1.524),
        ("10km in mi", 10_000 / 1609.344),
        ("1,000 m to km", 1),
        ("1,00,000 m to km", 100),
        ("100 kmph to mph", 100_000 / 1609.344),
        ("5 sq m to sq ft", 5 / 0.09290304),
        ("1 sq km to sq m", 1_000_000),
    ],
)
def test_quick_convert_accepts_common_input(expression, expected):
    assert convert_expression(expression).value == pytest.approx(expected)


@pytest.mark.parametrize("expression", ["1,5 m to km", "1,0000 m to km", "1.2.3 m to km"])
def test_quick_convert_rejects_ambiguous_numbers(expression):
    with pytest.raises(ValueError):
        convert_expression(expression)


@pytest.mark.parametrize(
    "alias,label",
    [
        ("acre", "Acres"), ("barn", "Barns"), ("kg", "Kilograms"),
        ("cup", "US cups"), ("sec", "Seconds"), ("pa", "Pascals"),
    ],
)
def test_unit_names_are_plural_and_plain(alias, label):
    assert resolve_unit(alias).label == label


def test_every_tab_unit_has_a_factor_and_a_registry_entry():
    from src.categories import CATEGORIES

    assert len(CATEGORIES) == 13
    for category in CATEGORIES:
        labels = category.unit_labels()
        assert set(labels.values()) <= set(category.converter.factors)
        assert set(category.default_pair) <= set(labels.values())
        for label, code in labels.items():
            if category.registry_name != "data_rate":
                assert resolve_unit(label).code == code or label == "Bits"


def test_tabs_start_with_defaults_and_remember_the_last_pair(make_app):
    app = make_app()
    frame = _frame(app, "Length")
    source, target = _combos(frame)
    assert (source.get(), target.get()) == ("Kilometers", "Miles")
    source.set("Feet")
    target.set("Meters")
    _entries(frame)[0].insert(0, "3")
    app.update()
    frame.reset_tab()
    assert _entries(frame)[0].get() == ""
    assert (source.get(), target.get()) == ("Feet", "Meters")
    _wait(app)
    app.destroy()

    source, target = _combos(_frame(make_app(), "Length"))
    assert (source.get(), target.get()) == ("Feet", "Meters")


def test_all_units_table_shows_the_amount_in_every_unit(make_app):
    app = make_app()
    frame = _frame(app, "Length")
    _entries(frame)[0].insert(0, "1")
    app.update()
    table = _named(frame, "all_units")
    rows = {table.item(i, "values")[0]: str(table.item(i, "values")[1])
            for i in table.get_children()}
    assert len(rows) == 9
    assert rows["Meters"] == "1000"
    meters = next(i for i in table.get_children()
                  if table.item(i, "values")[0] == "Meters")
    table.selection_set(meters)
    table.event_generate("<<Copy>>")
    app.update()
    assert app.clipboard_get() == "1000"


def test_history_entry_restores_its_converter(make_app):
    app = make_app()
    frame = _frame(app, "Length")
    source, target = _combos(frame)
    source.set("Feet")
    target.set("Meters")
    amount = _entries(frame)[0]
    amount.insert(0, "3")
    _wait(app)
    source.set("Miles")
    amount.delete(0, "end")
    _notebook(app).select(0)
    _wait(app)
    history = list(app.app_state.history)

    app.restore_history(0)
    _wait(app)

    assert _notebook(app).index("current") == 1
    assert (amount.get(), source.get(), target.get()) == ("3", "Feet", "Meters")
    assert app.app_state.history == history
    app.copy_history(0)
    assert app.clipboard_get() == history[0]


def test_history_sources_and_unit_pairs_survive_reload(tmp_path):
    state = AppState()
    state.add_history("10 km in mi = 6.213712 Miles", {"quick": "10 km in mi"})
    state.add_history("older entry")
    state.set_unit_pair("length", "ft", "m")
    path = tmp_path / "settings.json"
    save_settings(state, path)
    loaded, warning = load_settings(path)
    assert warning is None
    assert loaded.history == state.history
    assert loaded.history_sources == state.history_sources
    assert loaded.unit_pairs == {"length": ["ft", "m"]}


def test_settings_from_before_this_change_still_load(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text('{"version": 1, "precision": 3, "history": ["a = b"]}',
                    encoding="utf-8")
    state, warning = load_settings(path)
    assert warning is None
    assert (state.precision, state.history, state.unit_pairs) == (3, ["a = b"], {})


@pytest.mark.skipif(sys.platform == "darwin", reason="aqua follows the system")
def test_dark_mode_styles_the_ttk_widgets(make_app, monkeypatch):
    from src import brand

    monkeypatch.setattr(brand, "detect_system_dark_mode", lambda: True)
    app = make_app()
    style = ttk.Style(app)
    assert style.theme_use() == "clam"
    for name in ("TFrame", "TLabel", "TLabelframe", "Treeview"):
        assert style.lookup(name, "background").lower() in {
            brand.DARK_BG.lower(), brand.DARK_CARD.lower()}
    assert style.lookup("TEntry", "fieldbackground").lower() == brand.DARK_INPUT.lower()


def test_windows_dpi_awareness_is_declared_only_on_windows():
    from src import dpi

    calls = []

    class Shcore:
        def SetProcessDpiAwareness(self, level):
            calls.append(level)

    class Windll:
        shcore = Shcore()

    assert dpi.enable_dpi_awareness("linux", Windll()) is False
    assert dpi.enable_dpi_awareness("win32", Windll()) is True
    assert calls == [1]
    assert dpi.enable_dpi_awareness("win32", object()) is False


def test_quick_convert_errors_use_the_error_style(make_app):
    app = make_app()
    entry = _named(app, "quick_convert_entry")
    result = _named(app, "quick_convert_result")
    entry.insert(0, "1 furlong to mi")
    _named(app, "quick_convert_button").invoke()
    assert str(result.cget("style")) == "Error.TLabel"
    entry.delete(0, "end")
    entry.insert(0, "1 km to mi")
    _named(app, "quick_convert_button").invoke()
    assert str(result.cget("style")) == "Result.TLabel"


def test_category_icons_are_distinct_and_example_appears_once(make_app):
    app = make_app()
    items = _named(app, "category_listbox").get(0, "end")
    assert len({item.split()[0] for item in items}) == len(items)
    texts = [str(w.cget("text")) for w in _walk(app) if isinstance(w, ttk.Label)]
    assert sum("10 km in mi" in text for text in texts) == 1


def test_packages_bundle_only_runtime_assets():
    workflow = (ROOT / ".github/workflows/cross-platform-release.yml").read_text(
        encoding="utf-8")
    setup = (ROOT / "setup-macos.py").read_text(encoding="utf-8")
    assert '"assets/brand;assets/brand"' not in workflow
    assert '"assets/brand:assets/brand"' not in workflow
    assert '"resources": ["assets"]' not in setup
    for unused in ("social-preview", "wordmark", "icon-1024", "screenshots"):
        assert unused not in workflow and unused not in setup


def test_docs_say_automatic_tagging_is_disabled():
    for name in ("docs/README-full.md", "AGENTS.md"):
        text = (ROOT / name).read_text(encoding="utf-8").lower()
        assert "auto tag and release" in text and "disabled" in text
        assert "each push to `main` also creates" not in text
        assert "pushing to `main` creates a patch tag" not in text


def test_clicking_a_history_entry_selects_it_for_copy(make_app):
    app = make_app()
    app.app_state.add_history("older = 1")
    app.app_state.add_history("newer = 2")
    app.app_state.update_history_display()
    history = _named(app, "history_text")
    history.focus_force()
    app.update()
    x, y = history.bbox(history.tag_ranges("entry1")[0])[:2]
    history.event_generate("<Button-1>", x=x + 2, y=y + 2)
    history.event_generate("<ButtonRelease-1>", x=x + 2, y=y + 2)
    app.update()
    history.event_generate("<<Copy>>")
    assert app.clipboard_get() == "older = 1"


def test_identical_entries_keep_their_own_restore_source(make_app, tmp_path):
    app = make_app()
    for label in ("Volume", "Cooking"):
        frame = _frame(app, label)
        source, target = _combos(frame)
        source.set("Liters")
        target.set("Milliliters")
        _entries(frame)[0].insert(0, "1")
        _wait(app)
    assert app.app_state.history[0] == app.app_state.history[1]
    app.restore_history(1)
    assert _notebook(app).index("current") == 5
    save_settings(app.app_state, tmp_path / "copy.json")
    loaded, _ = load_settings(tmp_path / "copy.json")
    assert [loaded.source_for(i)["tab"] for i in (0, 1)] == ["cooking", "volume"]


def test_target_overflow_keeps_the_other_table_rows(make_app):
    app = make_app()
    frame = _frame(app, "Angle")
    source, target = _combos(frame)
    source.set("Turns")
    target.set("Radians")
    _entries(frame)[0].insert(0, "1e308")
    app.update()
    table = _named(frame, "all_units")
    rows = {table.item(i, "values")[0]: str(table.item(i, "values")[1])
            for i in table.get_children()}
    assert _entries(frame)[1].get() == ""
    assert rows["Radians"] == "—"
    assert rows["Turns"] not in ("", "—")


def test_restoring_a_temperature_drops_the_pending_entry(make_app):
    app = make_app()
    frame = _frame(app, "Temperature")
    celsius = _entries(frame)[0]
    celsius.insert(0, "100")
    frame.restore({"field": "c", "amount": "0"})
    _wait(app)
    assert celsius.get() == "0"
    assert app.app_state.history == []


@pytest.mark.parametrize("former", [
    "Square millimeter", "U.S. customary teaspoon", "U.S. customary tablespoon",
    "U.S. customary cup", "U.S. customary fluid ounce", "U.S. customary liquid pint",
    "U.S. customary liquid quart", "U.S. customary liquid gallon",
    "Average Gregorian month", "Average Gregorian year", "Calorie (thermochemical)",
    "Kilocalorie (thermochemical)", "Watt-hour", "Kilowatt-hour", "Foot-pound force",
])
def test_former_display_names_are_still_accepted(former):
    assert resolve_unit(former)
