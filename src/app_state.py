"""Runtime preferences and bounded conversion history."""

from dataclasses import dataclass, field
from typing import Callable


@dataclass
class AppState:
    precision: int = 6
    use_scientific: bool = False
    history: list[str] = field(default_factory=list)
    dark_mode: bool = False
    # How to restore each history entry, keyed by the entry's text.
    history_sources: dict[str, dict[str, str]] = field(default_factory=dict)
    # Last (from, to) unit codes used on each converter tab.
    unit_pairs: dict[str, list[str]] = field(default_factory=dict)
    on_change: Callable[[], None] | None = field(
        default=None, repr=False, compare=False
    )

    def add_history(self, entry: str, source: dict[str, str] | None = None) -> None:
        cleaned = str(entry).strip()
        if not cleaned:
            return
        self.history.insert(0, cleaned)
        del self.history[10:]
        if source:
            self.history_sources[cleaned] = dict(source)
        self.history_sources = {
            key: value for key, value in self.history_sources.items()
            if key in self.history
        }
        if self.on_change is not None:
            self.on_change()

    def set_unit_pair(self, category: str, source: str, target: str) -> None:
        if self.unit_pairs.get(category) == [source, target]:
            return
        self.unit_pairs[category] = [source, target]
        if self.on_change is not None:
            self.on_change()
