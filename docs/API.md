# API Reference

`server.py` extends Python's `http.server.SimpleHTTPRequestHandler`. It has one custom endpoint. Everything else is static file serving.

## GET /

Serves `index.html` from the viewer directory.

## GET /<path>

Standard static file serving. Any file in the viewer directory is accessible. The most important:

- `GET /styles.css`
- `GET /app.js`
- `GET /data/index.json` -- fetched by `app.js` on startup
- `GET /data/<YYYY-MM-DD>/<filename>.json` -- fetched when a conversation is clicked

## POST /refresh-data

Re-runs `extract_logs.py` and returns a JSON response.

**Request:** No body required.

**Success response (200):**

```json
{
  "success": true
}
```

**Failure response (200):**

The HTTP status is still 200, but the body indicates failure:

```json
{
  "success": false,
  "error": "<stderr from extract_logs.py>"
}
```

**Error response (500):**

If the subprocess call itself throws an exception:

```json
{
  "success": false,
  "error": "<exception message>"
}
```

**Implementation:** `handle_refresh_data()` in `server.py` calls `subprocess.run([sys.executable, str(EXTRACT_SCRIPT)], capture_output=True, text=True)`. `EXTRACT_SCRIPT` is resolved at startup as `Path(os.path.dirname(os.path.abspath(__file__))) / "extract_logs.py"`.

## Data file format

### data/index.json

Flat JSON array. Each element:

```json
{
  "session_id": "ses_654f11738ffe9PBfz67e92zuqb",
  "project_id": "global",
  "title": "Conversation title",
  "directory": "/path/to/working/directory",
  "created_timestamp": 1759511505095,
  "updated_timestamp": 1759521799871,
  "created_date": "2026-02-07",
  "first_message": "First line of first user message (may be null)",
  "file_path": "2026-02-07/2026-02-07_conversation_title_ses12345.json"
}
```

`file_path` is relative to `data/`.

### data/YYYY-MM-DD/*.json

Full conversation file. Same fields as index entry, plus `messages`:

```json
{
  "session_id": "ses_...",
  "project_id": "global",
  "title": "...",
  "directory": "...",
  "created_timestamp": 1759511505095,
  "updated_timestamp": 1759521799871,
  "created_date": "2026-02-07",
  "first_message": "...",
  "messages": [
    {
      "id": "msg_...",
      "role": "user",
      "timestamp": 1759511505100,
      "content": {
        "text": "message text",
        "tool_calls": [
          {
            "tool": "bash",
            "input": { "command": "ls -la" }
          }
        ],
        "tool_results": [
          {
            "tool": "bash",
            "output": "total 48\n..."
          }
        ],
        "reasoning": "assistant internal reasoning text"
      }
    }
  ]
}
```

`role` is one of: `user`, `assistant`, `system`

`content` may also be a plain string in legacy/fallback cases -- `app.js` handles both formats in `createMessageElement()`.

All timestamps are Unix epoch milliseconds.
