# FAQ

## Why does the sidebar show "Loading conversations..." and not load?

You haven't extracted data yet. Run:

```bash
python3 extract_logs.py
```

Then refresh the browser. If `data/index.json` exists but is empty (`[]`), there are no sessions with content in your OpenCode storage.

## Where does the extracted data go?

When run standalone, `extract_logs.py` writes to `~/Desktop/opencode_log_viewer/data/`. When triggered via the Refresh button in the UI, `server.py` runs `extract_logs.py` as a subprocess, and the same path applies.

The `data/` directory relative to the viewer itself is what `server.py` serves. These may be different locations depending on how you run the extractor.

## The Refresh button does nothing / shows an error

Check that `extract_logs.py` is in the same directory as `server.py`. The server resolves the script path at startup relative to its own `__file__` location:

```python
EXTRACT_SCRIPT = VIEWER_DIR / "extract_logs.py"
```

Also check that `python3` is available in the PATH that the server's subprocess inherits. The server uses `sys.executable` (the same Python running the server), so this should be reliable.

## Some conversations are missing

A few things to check:

1. The extractor skips sessions with no messages. If a session file exists but has no corresponding `message/` directory, it's skipped.
2. Sessions with no "real content" are skipped. A message with empty text and no tool calls doesn't count.
3. Check `~/Desktop/opencode_log_viewer/extraction.log` for skip/warning messages.

## Some conversations have titles like "Recovered Conversation"

These are sessions where messages exist in the `message/` directory but there's no matching `session/` file. The extractor recovers them with a generated title based on the first user message.

## The tool outputs are cut off

Tool input and output are rendered in `<pre>` elements with `max-height: 200px` (input) and `max-height: 300px` (output). Scroll within those boxes to see the full content.

## Dark mode isn't working

Dark mode follows your system preference via `@media (prefers-color-scheme: dark)`. Toggle your OS dark mode setting. There's no manual toggle in the UI.

## Can I run this on a server and share it with my team?

Technically yes, but the tool has no authentication. Anyone who can reach the port can read all your conversations. Use an SSH tunnel or a reverse proxy with auth if you need to share it.

## Does this modify my OpenCode data?

No. The extractor reads from `~/.local/share/opencode/storage/` and only writes to the `data/` output directory. The original storage files are never touched.

## What Python version do I need?

Python 3.6 or later. No third-party packages required.

## Can I use this with OpenCode on a different machine?

Yes. Copy or mount the `~/.local/share/opencode/storage/` directory from the remote machine to your local machine, then update the path constants at the top of `extract_logs.py`:

```python
OPENCODE_DIR = Path("/path/to/mounted/storage/parent")
```
