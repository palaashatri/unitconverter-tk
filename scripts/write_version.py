"""Record the release version inside the source tree before packaging."""

from pathlib import Path
import re
import sys


DEFAULT_TARGET = Path(__file__).resolve().parents[1] / "src" / "_build_version.py"


def main(argv: list[str]) -> int:
    if not argv or not re.fullmatch(r"\d+\.\d+\.\d+", argv[0]):
        print("usage: write_version.py MAJOR.MINOR.PATCH [target]", file=sys.stderr)
        return 2
    target = Path(argv[1]) if len(argv) > 1 else DEFAULT_TARGET
    target.write_text(f'VERSION = "{argv[0]}"\n', encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
