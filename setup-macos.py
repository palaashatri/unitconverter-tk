"""py2app metadata for the native macOS application bundle."""

import os

from setuptools import setup


APP = ["app.py"]
VERSION = os.environ.get("UNITCONVERTER_VERSION", "0.1.0")
# Only the icons loaded at run time (see src/brand.py).
DATA_FILES = [(
    "assets/brand",
    [f"assets/brand/icon-{size}.png" for size in (32, 64, 128, 512)],
)]
OPTIONS = {
    "argv_emulation": False,
    "iconfile": "assets/brand/icon.icns",
    "includes": ["tkinter"],
    "packages": ["src"],
    "plist": {
        "CFBundleIdentifier": "com.palaashatri.unitconverter",
        "CFBundleName": "Unit Converter",
        "CFBundleDisplayName": "Unit Converter",
        "NSHighResolutionCapable": True,
    },
}


if __name__ == "__main__":
    setup(
        app=APP,
        data_files=DATA_FILES,
        name="UnitConverter",
        version=VERSION,
        options={"py2app": OPTIONS},
    )
