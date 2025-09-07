# Installation

## Requirements

- Python 3.6 or later
- A browser with JavaScript enabled
- OpenCode CLI installed and used at least once (so storage files exist at `~/.local/share/opencode/storage/`)

No pip packages. No npm. No virtualenv needed.

## Linux

```bash
git clone https://github.com/sanchez314c/opencode-logviewer
cd opencode-logviewer
chmod +x launch_viewer.sh
./launch_viewer.sh
```

The launcher auto-detects `python3` or `python`. On first run it asks if you want to extract data. Say yes.

After that, open `http://localhost:8000`.

### If Python is not found

Check your Python installation:

```bash
which python3
python3 --version
```

On Ubuntu/Debian:

```bash
sudo apt install python3
```

## macOS

```bash
git clone https://github.com/sanchez314c/opencode-logviewer
cd opencode-logviewer
./run-source-mac.sh
```

Or just:

```bash
python3 server.py
```

macOS ships Python 3 via Xcode Command Line Tools. If you don't have it:

```bash
xcode-select --install
```

## Windows

```bat
git clone https://github.com/sanchez314c/opencode-logviewer
cd opencode-logviewer
run-source-windows.bat
```

Or directly:

```bat
python extract_logs.py
python server.py
```

Note: Windows stores OpenCode data at `%LOCALAPPDATA%\opencode\storage\` not `~/.local/share/opencode/storage/`. You may need to update the paths in `extract_logs.py` if OpenCode uses a different location on your system.

## Manual setup without the launcher

```bash
# Step 1: extract data
python3 extract_logs.py

# Step 2: start server
python3 server.py
```

The extractor writes to `~/Desktop/opencode_log_viewer/data/` and logs to `~/Desktop/opencode_log_viewer/extraction.log`.

The server serves from the directory it lives in, creating a `data/` subdirectory if it doesn't exist.

## Verifying the install

1. `python3 server.py` starts without errors
2. `http://localhost:8000` loads a page with "OpenCode Chat Log Viewer" in the header
3. The sidebar shows conversations (if data was extracted)

If the sidebar shows "Loading conversations..." and stays there, run `python3 extract_logs.py` first and then refresh the browser.
