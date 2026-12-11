"""Atomic local persistence for preferences and recent conversions."""

import json
import os
import sys
import tempfile
from pathlib import PurePosixPath, Path
from typing import Mapping

from .app_state import AppState, trim_sources


SETTINGS_VERSION = 1


def settings_path(
    environ: Mapping[str, str] | None = None,
    home: Path | None = None,
    platform: str | None = None,
) -> Path:
    environment = os.environ if environ is None else environ
    user_home = Path.home() if home is None else Path(home)
    current_platform = sys.platform if platform is None else platform

    if current_platform.startswith("win"):
        base = Path(environment.get("LOCALAPPDATA", user_home / "AppData" / "Local"))
        return base / "UnitConverter" / "settings.json"
    if current_platform == "darwin":
        return user_home / "Library" / "Application Support" / "UnitConverter" / "settings.json"

    # Evaluate XDG paths with POSIX semantics even when the tests run on
    # Windows; ``Path("/config").is_absolute()`` is False on Windows because
    # the path has no drive letter.
    config_home = environment.get("XDG_CONFIG_HOME")
    if not config_home or not PurePosixPath(config_home).is_absolute():
        config_home = str(user_home / ".config")
    return Path(config_home) / "unitconverter" / "settings.json"


def _defaults_with_warning(message: str) -> tuple[AppState, str]:
    return AppState(), message


def _is_source(source) -> bool:
    return isinstance(source, dict) and all(
        isinstance(value, str) for value in source.values()
    )


def load_settings(path: Path) -> tuple[AppState, str | None]:
    settings_file = Path(path)
    try:
        contents = settings_file.read_text(encoding="utf-8")
    except FileNotFoundError:
        return AppState(), None
    except (OSError, UnicodeError):
        return _defaults_with_warning("Saved settings could not be read; defaults are in use.")

    try:
        data = json.loads(contents)
    except (json.JSONDecodeError, UnicodeError):
        return _defaults_with_warning("Saved settings are invalid; defaults are in use.")
    if not isinstance(data, dict) or data.get("version") != SETTINGS_VERSION:
        return _defaults_with_warning("Saved settings use an unsupported version; defaults are in use.")

    warning = False
    precision = data.get("precision", 6)
    if isinstance(precision, bool) or not isinstance(precision, int):
        precision = 6
        warning = True
    else:
        bounded_precision = min(15, max(0, precision))
        warning |= bounded_precision != precision
        precision = bounded_precision

    use_scientific = data.get("use_scientific", False)
    if not isinstance(use_scientific, bool):
        use_scientific = False
        warning = True

    history = data.get("history", [])
    if not isinstance(history, list):
        history = []
        warning = True
    else:
        valid_history = [
            entry.strip()
            for entry in history
            if isinstance(entry, str) and entry.strip()
        ]
        warning |= len(valid_history) != len(history)
        history = valid_history[:10]
        warning |= len(valid_history) > 10

    # Both keys are optional so that older settings files keep loading, and
    # older app versions ignore them.
    sources = data.get("history_sources", [])
    raw_history = data.get("history", [])
    history_sources = []
    if isinstance(sources, list) and isinstance(raw_history, list):
        for position, entry in enumerate(raw_history):
            # Skip the same entries that were dropped from the history above.
            if not isinstance(entry, str) or not entry.strip():
                continue
            source = sources[position] if position < len(sources) else None
            history_sources.append(source if _is_source(source) else None)
    else:
        warning = True
    history_sources = trim_sources(history_sources[:10])

    pairs = data.get("unit_pairs", {})
    unit_pairs = {}
    if isinstance(pairs, dict):
        for category, pair in pairs.items():
            if (isinstance(pair, list) and len(pair) == 2
                    and all(isinstance(code, str) for code in pair)):
                unit_pairs[category] = pair
            else:
                warning = True
    else:
        warning = True

    state = AppState(
        precision=precision,
        use_scientific=use_scientific,
        history=history,
        history_sources=history_sources,
        unit_pairs=unit_pairs,
    )
    return state, "Some saved settings were invalid and have been reset." if warning else None


def save_settings(state: AppState, path: Path) -> None:
    settings_file = Path(path)
    settings_file.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": SETTINGS_VERSION,
        "precision": min(15, max(0, int(state.precision))),
        "use_scientific": bool(state.use_scientific),
        "history": [str(entry) for entry in state.history[:10]],
    }
    sources = [state.source_for(index) for index in range(len(state.history[:10]))]
    if any(sources):
        payload["history_sources"] = sources
    if state.unit_pairs:
        payload["unit_pairs"] = dict(state.unit_pairs)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=settings_file.parent,
            prefix=settings_file.name + ".",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            json.dump(payload, temporary_file, ensure_ascii=False, indent=2)
            temporary_file.write("\n")
            temporary_file.flush()
            os.fsync(temporary_file.fileno())
        temporary_path.replace(settings_file)
    except OSError:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise
