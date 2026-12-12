"""Windows display-scaling support."""

import ctypes
import sys


def enable_dpi_awareness(platform=None, windll=None) -> bool:
    """Ask Windows not to bitmap-stretch the window. Call before creating Tk."""
    if not (platform or sys.platform).startswith("win"):
        return False
    try:
        library = windll if windll is not None else ctypes.windll
        library.shcore.SetProcessDpiAwareness(1)  # System DPI aware.
    except (AttributeError, OSError):
        return False
    return True


def ui_scale(root) -> float:
    """Return the factor for fixed pixel sizes (1.0 everywhere but Windows)."""
    if not sys.platform.startswith("win"):
        return 1.0
    return max(1.0, root.winfo_fpixels("1i") / 96)
