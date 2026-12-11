"""Application version, recorded by scripts/write_version.py at build time."""


def get_version() -> str:
    try:
        from ._build_version import VERSION
    except ImportError:
        return "development"
    return VERSION
