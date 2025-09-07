# Tech Stack

## Overview

Deliberately minimal. No build tools, no package managers, no frameworks. The goal was a tool you can download and run with just Python installed.

## Backend

**Python 3.6+ stdlib only**

| Module | Used for |
|--------|----------|
| `http.server` | Static file serving and custom POST handler |
| `socketserver` | TCPServer wrapper |
| `subprocess` | Running `extract_logs.py` from the Refresh endpoint |
| `threading` | Browser auto-open thread at startup |
| `pathlib` | Path manipulation throughout `extract_logs.py` |
| `json` | Reading OpenCode storage files, writing output |
| `logging` | Extraction progress and error logging |
| `shutil` | Clearing the output directory before re-extraction |
| `collections.defaultdict` | Grouping messages by session during direct scan |
| `re` | Filename sanitization in `clean_for_filename()` |
| `datetime` | Timestamp conversion |
| `webbrowser` | Opening the browser at startup |
| `os`, `sys`, `glob`, `uuid`, `time` | Various utilities |

Python 3.6 minimum was chosen to match older machines and keep the compatibility range wide. The code avoids 3.8+ features.

## Frontend

**Vanilla HTML/CSS/JavaScript, no bundler**

| Technology | Used for |
|------------|----------|
| HTML5 | App shell (`index.html`) |
| CSS3 with custom properties | Styling and dark mode via `prefers-color-scheme` |
| ES6+ JavaScript | All app logic (`app.js`) |
| Fetch API | Loading `data/index.json` and individual conversation files |
| DOM API | Rendering conversation list and message threads |

No frameworks, no React, no Vue, no jQuery. The app is small enough that a framework would add more complexity than it removes.

## Storage format consumed

OpenCode CLI stores data as:
- Individual JSON files per session, message, and message part
- Three-level directory hierarchy: `session/`, `message/`, `part/`
- All timestamps in Unix milliseconds

See `docs/ARCHITECTURE.md` for the full schema.

## Why no JavaScript bundler?

This is a local single-user tool. The entire JS is one ~476-line file. A bundler would require Node.js as a dev dependency and produce a build artifact that needs to be kept in sync. The raw source is more transparent and easier to debug.

## Why Python stdlib only?

Every additional Python package is a potential install problem. Using only stdlib means the tool works on any Python 3.6+ install with zero setup. The tradeoff is that JSON repair is manual rather than using a library like `demjson`, and there's no async HTTP server. Both are acceptable for a local tool serving small files.

## Why no template engine?

For the same reason as no bundler. DOM construction in `app.js` is verbose but has zero dependencies and is straightforward to debug with browser DevTools.
