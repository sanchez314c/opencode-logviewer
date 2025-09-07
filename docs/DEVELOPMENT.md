# Development

## Local setup

```bash
git clone https://github.com/sanchez314c/opencode-logviewer
cd opencode-logviewer
```

No build step. No dependencies to install.

For UI testing without real OpenCode data:

```bash
mkdir -p data
echo '[]' > data/index.json
python3 server.py
```

Open `http://localhost:8000`. You'll see the app in its empty state.

## Project layout

```
extract_logs.py      data extraction
server.py            HTTP server
index.html           app shell
app.js               all frontend logic
styles.css           styles + dark mode
launch_viewer.sh     convenience launcher
run-source-linux.sh  Linux runner
run-source-mac.sh    macOS runner
run-source-windows.bat  Windows runner
data/                generated, gitignored
docs/                documentation
archive/             displaced files
```

## Code constraints

- **Python**: stdlib only, 3.6 compatible. No f-strings with `=`. No walrus operator. No `asyncio`.
- **JavaScript**: vanilla ES6+. No bundler, no transpilation, no npm, no modules.
- No new files in the root without updating `CLAUDE.md` and `AGENTS.md`.

## Making changes to extract_logs.py

The main entry points:

- `get_all_sessions()` -- finds session files
- `extract_messages_by_session_id(session_id)` -- finds message files for a session
- `get_parts_for_message(message_id)` -- loads part files for a message
- `extract_text_from_parts(parts)` -- assembles content dict from parts list
- `save_sessions_to_files(sessions_data)` -- writes output JSON

When adding support for new part types, edit `extract_text_from_parts()`. The return dict has keys `text`, `tool_calls`, `tool_results`, `reasoning`.

When changing the output format, update both `save_sessions_to_files()` and the consuming code in `app.js` (`loadConversationData`, `renderConversation`, `createMessageElement`).

## Making changes to app.js

The rendering pipeline:

1. `loadConversationData()` fetches `data/index.json`, calls `populateDateFilter()` and `renderConversationList()`
2. Click on conversation item calls `loadConversation(filePath)` which fetches `data/<filePath>`
3. `renderConversation(conversation)` builds the header, controls, and messages container
4. `createMessageElement(message, index, isAlt)` builds each message DOM node

If you change the data format, start with `createMessageElement`. The content object structure (`text`, `tool_calls`, `tool_results`, `reasoning`) is the contract between the extractor and the frontend.

## Making changes to styles.css

CSS variables are defined in `:root` and overridden in `@media (prefers-color-scheme: dark)`. Add new variables there rather than hardcoding colors.

Class naming follows BEM loosely: `.message`, `.message-user`, `.message-assistant`, `.message-system`, `.message-header`, `.message-content`, `.message-role`, `.message-timestamp`.

## Testing

No automated tests. Manual test protocol:

1. Run `python3 extract_logs.py` with real OpenCode data. Verify exit with no errors, `data/index.json` is populated.
2. Run `python3 server.py`. Verify port 8000 is listening.
3. Open `http://localhost:8000`. Verify:
   - Conversation list populates in sidebar
   - Date filter dropdown has options
   - Search box filters in real time
   - Clicking a conversation loads it in the main view
   - Tool calls render with expandable input/output
   - Compact view toggle works
   - System message toggle works
   - Expand/collapse all works
   - Dark mode works (toggle system preference)
4. Click Refresh button. Confirm dialog appears, extraction runs, data reloads.

## Pull request checklist

- [ ] No new dependencies introduced
- [ ] Python 3.6 compatible syntax
- [ ] Manual test protocol passed
- [ ] CHANGELOG.md updated
- [ ] Relevant docs updated if behavior changed
