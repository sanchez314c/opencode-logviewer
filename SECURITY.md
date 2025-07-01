# Security Policy

## Overview

OpenCode Log Viewer is a local-only tool. It runs an HTTP server bound to `localhost:8000` and reads from your local OpenCode storage directory. It does not make outbound network requests and has no authentication layer because it is not designed to be exposed to a network.

## Supported Versions

| Version | Supported |
|---------|-----------|
| 1.0.x   | Yes       |

## Threat Model

**In scope:**
- Path traversal in file serving (the Python `http.server` module handles this, but review any changes to `server.py` carefully)
- Command injection via the `/refresh-data` endpoint (currently calls `subprocess.run` with a fixed script path, not user input)
- XSS via unsanitized message content rendered in `app.js` (the `markdownToHtml` function uses `escapeHtml` for code blocks; other content uses `innerHTML`)

**Out of scope:**
- Authentication and authorization (this is a local single-user tool)
- HTTPS (localhost only, no sensitive data transmitted)
- Denial of service attacks

## Known Limitations

The `markdownToHtml` function in `app.js` passes some message text through `innerHTML` without sanitization. This is acceptable only because the data source is your own local OpenCode storage. If you ever point this tool at untrusted data, sanitize the output.

The `/refresh-data` POST endpoint runs `extract_logs.py` via subprocess. The script path is resolved at server startup from `__file__`, not from user input. Do not modify `server.py` to accept the script path as a parameter.

## Reporting a Vulnerability

If you find a genuine security issue, open a GitHub issue marked `[SECURITY]` or contact the maintainer directly via GitHub. Do not disclose vulnerabilities publicly before giving a reasonable window for a fix.
