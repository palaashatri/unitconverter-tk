# Unit Converter

![Unit Converter main window](assets/screenshots/main-window.png)

![Quick convert and history](assets/screenshots/quick-convert.png)

## Build / Run / Install

Requires Python 3.12+ and Tkinter.

Run from source:

```bash
python app.py
```

Build a standalone executable:

```bash
python -m pip install -r requirements-build.txt
python -m PyInstaller --clean --onefile --name unitconverter app.py
```

On macOS, build the app bundle with `python setup-macos.py py2app`.

## License

MIT. See [LICENSE](LICENSE).
