"""Runtime preferences and bounded conversion history."""

from dataclasses import dataclass, field
from typing import Callable


def trim_sources(sources: list) -> list:
    while sources and sources[-1] is None:
        sources.pop()
    return sources


@dataclass
class AppState:
    precision: int = 6
    use_scientific: bool = False
    history: list[str] = field(default_factory=list)
    dark_mode: bool = False
    # How to restore each history entry, by position. Two tabs can produce the
    # same text, so the text cannot identify an entry. Trailing Nones are omitted.
    history_sources: list[dict[str, str] | None] = field(default_factory=list)
    # Last (from, to) unit codes used on each converter tab.
    unit_pairs: dict[str, list[str]] = field(default_factory=dict)
    on_change: Callable[[], None] | None = field(
        default=None, repr=False, compare=False
    )

    def add_history(self, entry: str, source: dict[str, str] | None = None) -> None:
        cleaned = str(entry).strip()
        if not cleaned:
            return
        sources = [self.source_for(index) for index in range(len(self.history))]
        self.history.insert(0, cleaned)
        sources.insert(0, dict(source) if source else None)
        del self.history[10:]
        self.history_sources = trim_sources(sources[:10])
        if self.on_change is not None:
            self.on_change()

    def source_for(self, index: int) -> dict[str, str] | None:
        if 0 <= index < len(self.history_sources):
            return self.history_sources[index]
        return None

    def set_unit_pair(self, category: str, source: str, target: str) -> None:
        if self.unit_pairs.get(category) == [source, target]:
            return
        self.unit_pairs[category] = [source, target]
        if self.on_change is not None:
            self.on_change()
