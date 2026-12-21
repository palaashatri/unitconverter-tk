# Unit Converter

<img src="../assets/brand/icon-128.png" alt="Unit Converter Icon" width="96" align="right" />

[![Cross-Platform Release](https://github.com/palaashatri/unitconverter-tk/actions/workflows/cross-platform-release.yml/badge.svg)](https://github.com/palaashatri/unitconverter-tk/actions/workflows/cross-platform-release.yml)
[![CI](https://github.com/palaashatri/unitconverter-tk/actions/workflows/ci.yml/badge.svg)](https://github.com/palaashatri/unitconverter-tk/actions/workflows/ci.yml)

A native Tkinter desktop app for quick everyday unit conversions. It runs on Windows, macOS, and Linux, features a custom sculpted 3D brand identity, adheres to Apple Human Interface Guidelines on macOS with a functional menu bar, and keeps preferences and conversion history locally.

[Brand assets and identity specification](../assets/brand/README.md)

## Screenshots

| Main Window (macOS HIG Design) | Quick Convert & History |
|:---:|:---:|
| <img src="../assets/screenshots/main-window.png" alt="Main Window" width="500"/> | <img src="../assets/screenshots/quick-convert.png" alt="Quick Convert" width="500"/> |

<p align="center">
  <img src="../assets/screenshots/about-dialog.png" alt="About Dialog with 3D Brand Logo" width="420"/>
  <br/>
  <em>Native macOS About modal dialog featuring the 3D sculpted directional arrow brand emblem</em>
</p>

## Features

The app has fourteen tabs: Temperature, Length, Area, Digital storage, Weight, Volume, Speed, Time, Pressure, Energy, Angle, Data rate, Fuel economy, and Cooking.

Use the global type-to-convert field for expressions such as:

```text
10 km in mi     → 6.213712 Miles
72 F to C       → 22.222222 Celsius
5ft to m        → 1.524 Meters
1,000 m to km   → 1 Kilometers
```

Most unit names are case-insensitive. Data-rate symbols preserve case to distinguish bits from bytes: `kb/s` is kilobits per second, while `kB/s` is kilobytes per second; `kib/s` and `KiB/s` make the same distinction for binary rates. In digital storage, standalone `b` and `B` are ambiguous, so enter `bit` or `byte`.

Each factor-based converter tab (every category except Temperature) also lists the amount in every unit of the category; double-click a row to copy it. Click a recent conversion to restore it, or right-click to copy it.

The app remembers decimal precision, scientific notation, the last unit pair used on each tab, and up to ten recent conversions. Settings use versioned JSON with atomic writes and stay on the device. If the settings file is invalid or unavailable, conversions remain usable and the app reports the issue.

| Platform | Settings file |
| --- | --- |
| Linux | `${XDG_CONFIG_HOME:-~/.config}/unitconverter/settings.json` |
| macOS | `~/Library/Application Support/UnitConverter/settings.json` |
| Windows | `%LOCALAPPDATA%\UnitConverter\settings.json` |

The supported unit definitions and conventions are listed in [docs/unit-definitions.md](unit-definitions.md). This includes U.S. customary cooking measures, thermochemical calories, IT BTU, the distinction between Torr and mmHg, average Gregorian month/year values, and the Mach reference condition.

## Run from source

Install Python 3.12 or newer and Tkinter. The Python installer for Windows includes Tkinter. On Debian or Ubuntu, install the matching Tk package, for example `sudo apt install python3-tk`.

```bash
python app.py
```

## Development and tests

Create a virtual environment and install the pinned development tools:

```bash
python3.12 -m venv .venv
source .venv/bin/activate       # Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

Run the test suite and required lint check:

```bash
pytest -q
flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
```

GUI tests use the current desktop display. On a headless Linux machine, install Xvfb and run `xvfb-run -a pytest -q`. The CI workflow runs the full test suite with coverage under Xvfb and uploads `coverage.xml` as an artifact. Workflow edits can be checked with `actionlint .github/workflows/*.yml .github/workflows/*.yaml`.

## Build locally

Local builds are unsigned. Install the pinned packaging tools, then use the native builder for your platform:

```bash
python -m pip install -r requirements-build.txt
python -m PyInstaller --clean --onefile --name unitconverter app.py
```

On macOS, create the app bundle with `python setup-macos.py py2app`. A source smoke check that opens the UI, verifies all fourteen tabs, and exits is available as `python app.py --smoke-test`.

## Signed releases

Pushing a stable `vMAJOR.MINOR.PATCH` tag starts a release. Each platform builds and smoke-tests its package before a final job publishes the complete set:

- `unitconverter-<version>-windows.exe`
- `unitconverter-<version>-macos.zip`, containing `UnitConverter.app`
- `unitconverter-<version>-linux-x86_64.AppImage`
- `SHA256SUMS` and per-file `.sha256` checksums

The `Auto Tag and Release` workflow, which would tag every push to `main`, is currently disabled in repository settings, so releases start from a tag pushed by a maintainer. When signing credentials are configured, the release is signed. When they are not, the release still builds, smoke-tests, and publishes every platform, but the packages are unsigned and the release notes say so. Publication never happens with partial platform output.

Signing is optional. Repository maintainers who want signed releases configure these in **Settings → Secrets and variables → Actions**. Certificate files should be base64-encoded before storing them as secrets:

| Secret | Value |
| --- | --- |
| `WINDOWS_SIGNING_CERTIFICATE` | Base64-encoded Windows publisher PFX certificate |
| `WINDOWS_SIGNING_PASSWORD` | PFX password |
| `APPLE_CERTIFICATE` | Base64-encoded Apple Developer ID `.p12` certificate |
| `APPLE_CERTIFICATE_PASSWORD` | `.p12` password |
| `APPLE_ID` | Apple account email used for notarization |
| `APPLE_APP_SPECIFIC_PASSWORD` | Apple app-specific password |
| `APPLE_TEAM_ID` | Apple Developer team ID |

When credentials are configured, the Windows executable is signed and timestamped and the macOS app is signed, notarized, and stapled. Signing helps users verify the publisher and can improve software reputation; it cannot guarantee that every antivirus or reputation service will give a file the same verdict. Unsigned releases (no credentials configured) are labelled as such. Windows may show a SmartScreen prompt (choose More info, then Run anyway). On macOS, right-click the app and choose Open the first time, or run `xattr -dr com.apple.quarantine UnitConverter.app`. Verify downloads against `SHA256SUMS`.

## References

- [Python downloads](https://www.python.org/downloads/)
- [Tkinter documentation](https://docs.python.org/3/library/tkinter.html)
- [GitHub Actions documentation](https://docs.github.com/en/actions)
