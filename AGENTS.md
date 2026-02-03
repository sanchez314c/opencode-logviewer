# CLAUDE.md

Instructions for AI agents working on this codebase.

## What this project is

A local web UI for browsing OpenCode CLI chat logs. No build step, no dependencies, no framework. Python stdlib only for the server and extractor. Vanilla JS for the frontend.

## File map

```
extract_logs.py   -- reads ~/.local/share/opencode/storage/, writes data/
server.py         -- http.server on port 8000, handles POST /refresh-data
index.html        -- app shell
app.js            -- all frontend logic (fetch, render, filter, search)
styles.css        -- CSS with dark mode via prefers-color-scheme
launch_viewer.sh  -- auto-detects python3/python, starts server.py
data/             -- generated output, gitignored
  index.json      -- flat array of session metadata (no messages)
  YYYY-MM-DD/     -- one directory per date
    *.json        -- one file per conversation, includes full messages
```

## Key constraints

- Python 3.6+ compatibility. No f-strings with `=` specifier. No walrus operator.
- No third-party Python packages. stdlib only.
- No JavaScript bundler. No npm. No transpilation.
- The logging path in `extract_logs.py` writes to `~/Desktop/opencode_log_viewer/extraction.log`. This is intentional.
- Output directory in `extract_logs.py` is `~/Desktop/opencode_log_viewer/data`. When running via `server.py`, the data dir is relative to the script's own location.
- Port 8000 is hardcoded in `server.py`. If you change it, update `launch_viewer.sh` too.

## OpenCode storage format

Sessions: `~/.local/share/opencode/storage/session/{global,<projectID>}/ses_*.json`
Messages: `~/.local/share/opencode/storage/message/ses_<id>/msg_*.json`
Parts (content): `~/.local/share/opencode/storage/part/msg_<id>/prt_*.json`

All timestamps are Unix epoch in milliseconds.

Part types: `text`, `tool` (has `.tool`, `.state.input`, `.state.output`), `reasoning`

## Data flow

1. `extract_logs.py` scans session files, finds messages by session ID, loads parts per message
2. JSON repair handles truncated part files (unterminated strings)
3. Orphaned sessions (messages with no session file) are recovered as "Recovered Conversation"
4. Output is a flat `index.json` + per-conversation JSON files under date subdirectories
5. `app.js` fetches `data/index.json` on load, then fetches individual conversation JSON on click

## XSS note

`markdownToHtml()` in `app.js` uses `innerHTML`. Code blocks are escaped via `escapeHtml()`. Other text content is inserted as-is. This is acceptable for local data only. Do not expose this to untrusted data without sanitizing.

## Testing

No automated tests exist. Manual validation: run `python3 extract_logs.py` against real OpenCode data, then `python3 server.py`, then verify conversations render correctly in browser.

For UI-only testing with no OpenCode data, create `data/index.json` with content `[]`.

## Do not

- Add third-party dependencies
- Add a build step
- Change the data directory structure without updating both `extract_logs.py` and `app.js`
- Modify the port without updating all three: `server.py`, `launch_viewer.sh`, and `docs/QUICK_START.md`
