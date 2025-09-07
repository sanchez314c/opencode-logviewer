# TODO

## Known gaps

**Full-text search**
Currently search only matches against `title` and `first_message` in `index.json`. Searching full message content requires either loading all conversation JSON files (slow) or building a separate search index during extraction. The index approach is the right one.

**Pagination for large conversations**
Very long sessions (500+ messages) can produce multi-megabyte JSON files. The browser loads and parses the whole thing at once. A pagination approach (load 50 messages at a time, fetch more on scroll) would improve performance significantly.

**tool_use / tool_result part type compatibility**
Older versions of OpenCode may store tool interactions as separate `tool_use` and `tool_result` part types rather than the combined `tool` type with `state.input` and `state.output`. If someone reports missing tool output on old sessions, this is likely why.

**Windows path handling**
The extractor hardcodes the OpenCode storage path as `~/.local/share/opencode`. Windows uses a different location. The `run-source-windows.bat` script launches the server but doesn't address the path issue.

**Extraction log location**
`extract_logs.py` writes to `~/Desktop/opencode_log_viewer/extraction.log`. This is a specific path that may not exist on all systems and puts a file on the Desktop. Should be configurable or default to the project directory.

**Output directory inconsistency**
`extract_logs.py` standalone writes to `~/Desktop/opencode_log_viewer/data/`. The server serves from `data/` relative to itself. If you run the extractor standalone and then start the server in a different location, data won't be found. Should be unified.

**No handling for `reasoning` part type with no text field**
`extract_text_from_parts()` accesses `part.get("text", "")` for reasoning parts. If a future OpenCode version stores reasoning differently, this will silently produce empty reasoning blocks.

## Potential improvements

- Add a "copy conversation as markdown" export button
- Add keyboard shortcuts (next/previous conversation, search focus)
- Show message count in the sidebar list item
- Add a "jump to latest message" button in long conversations
- Allow clicking session ID or directory path to copy to clipboard
- Show total conversation count in the sidebar header
- Add search highlighting in the conversation list
