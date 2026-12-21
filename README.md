# Unit Converter

Unit Converter is a native Tkinter desktop app for quick everyday unit
conversions on Windows, macOS and Linux. It has fourteen converter tabs, a
global type-to-convert field, and keeps preferences and conversion history
locally.

![Unit Converter main window](assets/screenshots/main-window.png)

![Quick convert and history](assets/screenshots/quick-convert.png)

## Features

- **Fourteen categories**: Temperature, Length, Area, Digital storage, Weight, Volume, Speed, Time, Pressure, Energy, Angle, Data rate, Fuel economy and Cooking.
- **Type-to-convert field** for expressions such as `10 km in mi`, `72 F to C`, `5ft to m` or `1,000 m to km`.
- **Full unit tables**: each factor-based tab lists the amount in every unit of the category; double-click a row to copy it.
- **History**: click a recent conversion to restore it, right-click to copy it.
- **Preferences**: decimal precision, scientific notation and the last unit pair used on each tab are remembered.
- **Local and private**: settings (versioned JSON, atomic writes) and up to ten recent conversions stay on the device.
- **macOS-friendly UI** that follows the Apple Human Interface Guidelines, with a functional menu bar.

## Requirements

- Python 3.12 or newer
- Tkinter (included with the Windows Python installer; `python3-tk` on Debian/Ubuntu)

## Run

```bash
python app.py
```

## Build

Local builds are unsigned. Install the pinned packaging tools, then use the native builder for your platform:

```bash
python -m pip install -r requirements-build.txt
python -m PyInstaller --clean --onefile --name unitconverter app.py
```

On macOS, create the app bundle with:

```bash
python setup-macos.py py2app
```

## Usage

Type a conversion in the quick field, or pick a unit pair on the matching tab.
Most unit names are case-insensitive; data-rate symbols preserve case (`kb/s`
is kilobits per second, while `kB/s` is kilobytes per second).

## License

MIT. See [LICENSE](LICENSE).
