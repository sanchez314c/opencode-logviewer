# Troubleshooting

## Server won't start

**Error: `Address already in use`**

Port 8000 is taken. Find and kill the process:

```bash
lsof -i :8000
kill <PID>
```

Or change the port in `server.py`:

```python
PORT = 8001  # pick any free port
```

**Error: `Permission denied` on `extract_logs.py`**

```bash
chmod +x extract_logs.py
```

**Python not found**

```bash
which python3
python3 --version
```

Install if missing. On Ubuntu: `sudo apt install python3`.

## Extraction errors

**`JSONDecodeError` in extraction log**

The extractor has a `attempt_json_repair()` function that handles some malformed JSON. If repair fails, the file is skipped and logged as a warning. Check `~/Desktop/opencode_log_viewer/extraction.log`:

```bash
cat ~/Desktop/opencode_log_viewer/extraction.log | grep -i error
```

**`UnicodeDecodeError`**

The extractor falls back to `latin-1` encoding if UTF-8 fails. If both fail, the file is skipped. This sometimes happens with very old OpenCode data. No fix currently; affected files are skipped.

**OpenCode storage directory not found**

The extractor looks for `~/.local/share/opencode/storage/`. Verify:

```bash
ls ~/.local/share/opencode/storage/
```

If it doesn't exist, OpenCode hasn't been run yet, or it's installed in a different location. Update `OPENCODE_DIR` in `extract_logs.py`:

```python
OPENCODE_DIR = Path(os.path.expanduser("~/.local/share/opencode"))
```

**Extraction completes but `data/index.json` is empty (`[]`)**

All sessions were skipped. Causes:
- Sessions exist but have no message files
- Message files exist but all parts are empty
- All content failed JSON parsing

Check the extraction log:

```bash
grep -i skip ~/Desktop/opencode_log_viewer/extraction.log
grep -i "no messages" ~/Desktop/opencode_log_viewer/extraction.log
```

## UI problems

**Conversations load but content is blank**

The conversation JSON has messages but each message's `content.text` is empty and `content.tool_calls` is empty. This usually means part files exist but couldn't be read. Check the extraction log for warnings about specific message IDs.

**Tool calls render but no output shown**

The part file for that tool call has a `state.output` that's empty or missing. This can happen when the tool was interrupted mid-run.

**Search isn't finding a conversation I know exists**

Search matches against `title` and `first_message` fields in `index.json`. It doesn't search the full message content. If the conversation title is generic ("New session...") and the first message doesn't contain your search term, it won't appear.

**Date filter shows wrong dates**

Dates come from `session.time.created` divided by 1000 (milliseconds to seconds) and formatted as `YYYY-MM-DD`. If a session has a corrupt timestamp, `timestamp_to_date()` returns `"Unknown_date"`. Check the extraction log.

**Dark mode colors look wrong**

Verify your browser is respecting system dark mode. In Chrome DevTools you can emulate it: open DevTools, press Ctrl+Shift+P, type "Render", open the Rendering tab, set "Emulate CSS media feature prefers-color-scheme" to dark.

## Finding specific content manually

If the viewer can't find something, search the raw storage directly:

```bash
# Search all part files for specific text
grep -r "your search text" ~/.local/share/opencode/storage/part/ --include="*.json" -l

# Find which session a message belongs to
grep -r "your search text" ~/.local/share/opencode/storage/part/ --include="*.json" -l | \
  xargs -I{} dirname {} | \
  xargs -I{} basename {} | \
  head -5
```

The basename of a part directory is a `msg_<id>`, which you can then find in `~/.local/share/opencode/storage/message/ses_*/msg_<id>.json`.
