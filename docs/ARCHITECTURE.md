# Architecture

## Overview

OpenCode Log Viewer is a three-part local tool:

1. **Extractor** (`extract_logs.py`) -- reads OpenCode's distributed storage and writes normalized JSON
2. **Server** (`server.py`) -- Python `http.server` that serves static files and one POST endpoint
3. **Frontend** (`index.html`, `app.js`, `styles.css`) -- single-page app that fetches and renders conversations

No database. No build step. No dependencies outside Python stdlib.

## OpenCode Storage Format

OpenCode stores each conversation split across three directory layers:

```
~/.local/share/opencode/storage/
├── session/
│   ├── global/
│   │   └── ses_<id>.json          # session metadata (title, directory, timestamps)
│   └── <projectID>/
│       └── ses_<id>.json
├── message/
│   └── ses_<id>/
│       └── msg_<id>.json          # message metadata (role, timestamps)
└── part/
    └── msg_<id>/
        └── prt_<id>.json          # actual content (text, tool calls, reasoning)
```

All timestamps are Unix epoch in milliseconds.

### ID prefixes

- `ses_` -- session
- `msg_` -- message
- `prt_` -- part (message content fragment)

### Session file schema

```json
{
  "id": "ses_654f11738ffe9PBfz67e92zuqb",
  "version": "0.13.5",
  "projectID": "global",
  "directory": "/path/to/working/dir",
  "title": "Session title or New session - <ISO date>",
  "time": {
    "created": 1759511505095,
    "updated": 1759521799871
  }
}
```

### Message file schema

```json
{
  "id": "msg_9ab0ee8c8001qMxLy6yKbXJ35s",
  "role": "user",
  "sessionID": "ses_654f11738ffe9PBfz67e92zuqb",
  "time": {
    "created": 1759511505100
  }
}
```

### Part file schema (text)

```json
{
  "id": "prt_9ab0ee8c8002vVFv2B3bhBxkJA",
  "type": "text",
  "text": "message content here",
  "synthetic": false,
  "time": { "start": 0, "end": 0 },
  "messageID": "msg_9ab0ee8c8001qMxLy6yKbXJ35s",
  "sessionID": "ses_654f11738ffe9PBfz67e92zuqb"
}
```

### Part file schema (tool)

```json
{
  "type": "tool",
  "tool": "bash",
  "state": {
    "input": { "command": "ls -la" },
    "output": "total 48\n..."
  }
}
```

### Part file schema (reasoning)

```json
{
  "type": "reasoning",
  "text": "assistant's internal reasoning text"
}
```

## Extraction Data Flow

```
get_all_sessions()
  --> scans session/global/ and session/<projectID>/ for ses_*.json

For each session:
  extract_messages_by_session_id(session_id)
    --> scans message/ses_<id>/ for msg_*.json

  For each message:
    extract_message_content(message_id)
      --> get_parts_for_message(message_id)
            --> scans part/msg_<id>/ for prt_*.json
      --> extract_text_from_parts(parts)
            --> aggregates text, tool_calls, tool_results, reasoning

Fallback: extract_direct_session_messages()
  --> direct scan of message/ for ses_* dirs (catches sessions without session files)

Orphan recovery: sessions found in message/ but not session/
  --> labeled "Recovered Conversation"
```

## Output Format

`data/index.json` -- flat array, one entry per conversation, no messages field:

```json
[
  {
    "session_id": "ses_...",
    "project_id": "global",
    "title": "Conversation title",
    "directory": "/working/dir",
    "created_timestamp": 1759511505095,
    "updated_timestamp": 1759521799871,
    "created_date": "2026-02-07",
    "first_message": "First line of first user message",
    "file_path": "2026-02-07/2026-02-07_title_ses12345.json"
  }
]
```

`data/YYYY-MM-DD/<filename>.json` -- full conversation with messages array:

```json
{
  "session_id": "ses_...",
  "title": "...",
  "messages": [
    {
      "id": "msg_...",
      "role": "user",
      "timestamp": 1759511505100,
      "content": {
        "text": "...",
        "tool_calls": [],
        "tool_results": [],
        "reasoning": ""
      }
    }
  ]
}
```

## Server Architecture

`server.py` extends `http.server.SimpleHTTPRequestHandler`. The only custom behavior:

- `do_POST` handles `POST /refresh-data`: runs `extract_logs.py` via `subprocess.run`, returns `{"success": true}` or `{"success": false, "error": "..."}` as JSON

All other requests fall through to the default static file serving behavior, rooted at the viewer directory.

The server starts a daemon thread to open the browser after 1.5 seconds, then calls `httpd.serve_forever()`.

## Frontend Architecture

`app.js` is a single flat file with no module system. Global state:

- `allConversations` -- array from `data/index.json`
- `currentFilter` -- selected date string or `'all'`
- `currentSearch` -- current search term

Rendering is fully DOM-based, no virtual DOM, no template engine. `documentFragment` is used for list rendering to batch DOM operations.

The `markdownToHtml()` function handles code fences and inline code only. Code content is escaped via `escapeHtml()`. All other text goes through `innerHTML` directly.

## File Size Context

A single conversation with ~118 exchanges in OpenCode generates:
- ~236 message files
- ~1 part file per message minimum
- ~300 bytes per session file
- ~157 bytes per user message file
- ~57KB per assistant message file (includes response metadata)
