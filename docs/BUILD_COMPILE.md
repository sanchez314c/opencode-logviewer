# Build and Compile

## Normal usage: no build needed

For day-to-day use, there is nothing to build. Run directly from source:

```bash
python3 server.py
```

The frontend is plain HTML/CSS/JS served as static files.

## Packaging as a standalone script

If you want a single-file distribution that bundles the HTML, CSS, and JS into one Python file:

1. Read `index.html`, `app.js`, and `styles.css` as strings
2. Embed them into `server.py` as constants
3. Override `do_GET` to serve them from memory instead of disk

This is not currently implemented but is straightforward. The upside is a single `server.py` with no adjacent files required for the UI.

## Packaging as a zip

For sharing without git:

```bash
cd /home/user/RAID/Development/Projects/portfolio/
zip -r opencode-logviewer.zip opencode-logviewer/ \
  --exclude "*/data/*" \
  --exclude "*/__pycache__/*" \
  --exclude "*/.git/*" \
  --exclude "*/archive/*" \
  --exclude "*/*.pyc"
```

Recipients unzip and run `python3 server.py`.

## Packaging as a PyInstaller binary

If you want a single executable with no Python dependency:

```bash
pip install pyinstaller
cd opencode-logviewer
pyinstaller --onefile --add-data "index.html:." --add-data "styles.css:." --add-data "app.js:." server.py
```

The binary will be at `dist/server`. Recipients can run it without installing Python.

Note: this requires updating the path resolution in `server.py` to use `sys._MEIPASS` when running as a PyInstaller bundle. The `VIEWER_DIR` and `EXTRACT_SCRIPT` constants would need adjustment.

## Cross-platform run scripts

The three platform scripts in root (`run-source-linux.sh`, `run-source-mac.sh`, `run-source-windows.bat`) handle detection of Python and launching `server.py`. They also handle the Electron sandbox fix on Linux (not relevant for this tool, but included for portfolio template consistency).

To run without the scripts:

```bash
# Linux / macOS
python3 server.py

# Windows
python server.py
```
