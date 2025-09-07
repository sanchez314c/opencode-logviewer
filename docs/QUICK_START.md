# Quick Start

## Requirements

- Python 3.6+
- OpenCode CLI used at least once (storage files at `~/.local/share/opencode/storage/`)

## 60-second setup

```bash
git clone https://github.com/sanchez314c/opencode-logviewer
cd opencode-logviewer
./launch_viewer.sh
```

On first run you'll be asked if you want to extract data. Say yes. Then open `http://localhost:8000`.

## Manual steps if you prefer

```bash
python3 extract_logs.py   # extract OpenCode data to data/
python3 server.py         # start server on port 8000
```

Open `http://localhost:8000`.

## What you'll see

- Left sidebar: all conversations, newest first
- Date filter dropdown at top of sidebar
- Search box filters by title or first message
- Click any conversation to open it in the main view
- Refresh button in header re-runs extraction

## Stopping the server

Press `Ctrl+C` in the terminal.

## Getting new sessions after an OpenCode session

Click the **Refresh** button in the top-right of the UI, or re-run `python3 extract_logs.py` and refresh the browser.
