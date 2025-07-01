# Changelog

All notable changes to this project will be documented here.

## [2.0.0] - 2026-03-27

### Full pipeline pass: audit, lint, wire audit, restyle, code review

**UI Overhaul**
- Complete restyle with Neo-Noir Glass Monitor design system: dark #0a0a0f base, glassmorphism surfaces, cyan #00d4ff accent, glow effects
- Dark-only UI (light mode removed)
- System monospace fonts (JetBrains Mono, Fira Code, Cascadia Code fallback chain)
- Subtle scan-line overlay and grid texture

**Security Fixes**
- `infoBox` in conversation header: DOM methods replace `innerHTML` with unsanitized field values
- `showErrorState()` and `loadConversation()` error handlers: `textContent` replaces `innerHTML`
- `markdownToHtml()` inline code: content now escaped via `escapeHtml()`
- `loadConversation()`: path traversal guard rejects `..` segments and absolute paths
- `toolCallsHeader` and `reasoningHeader`: DOM-constructed instead of `innerHTML`

**Bug Fixes**
- `extract_logs.py`: `format` parameter renamed to `date_format` (no longer shadows builtin)
- `extract_logs.py`: `timestamp_to_date()` catches overflow/invalid timestamps
- `extract_logs.py`: bare `except: pass` replaced with `except json.JSONDecodeError`
- `extract_logs.py`: log directory created before `FileHandler` init
- `extract_logs.py`: `clean_for_filename()` uses ASCII-only character range
- `extract_logs.py`: `tool_results` array kept parallel to `tool_calls` with None sentinels
- `extract_logs.py`: Python 3.12-only multi-line f-string fixed for 3.6 compatibility
- `server.py`: extraction subprocess gets 5-minute timeout
- `server.py`: `TimeoutExpired` caught with clear error response
- `app.js`: `renderConversation()` no longer mutates original message timestamps
- `app.js`: `messagesContainer` declaration hoisted before control button listeners
- `app.js`: `markdownToHtml()` preserves newlines inside fenced code blocks

**Code Quality**
- Removed unused imports (time, uuid, glob from extract_logs.py; urllib.parse from server.py)
- Removed dead `do_GET` override in server.py
- Removed unused `.temp` directory logic in extract_logs.py
- Removed dead `dataset.id` assignment in app.js
- Removed 23 lines of duplicate CSS rules
- Fixed all PEP 8 violations, shellcheck warnings, jshint issues
- Added missing `.error` CSS class

**Documentation**
- PRD enhanced with technical architecture section (entry points, data flow diagram, file metrics)
- Git repository initialized

## [1.0.1] - 2026-03-14

### Changed
- Documentation standardization: added CHANGELOG, CONTRIBUTING, LICENSE, CODE_OF_CONDUCT, SECURITY, CLAUDE, AGENTS, VERSION_MAP at root
- Added full docs/ suite: ARCHITECTURE, INSTALLATION, DEVELOPMENT, API, BUILD_COMPILE, DEPLOYMENT, FAQ, TROUBLESHOOTING, TECHSTACK, WORKFLOW, QUICK_START, LEARNINGS, PRD, TODO
- Added GitHub issue and PR templates
- Relocated extraction guide content into docs/ARCHITECTURE.md and docs/TROUBLESHOOTING.md

## [1.0.0] - 2026-02-07

### Added
- `extract_logs.py`: Reads OpenCode CLI storage from `~/.local/share/opencode/storage/`, assembles session, message, and part files into structured JSON conversations
- JSON repair logic for malformed or truncated part files
- Fallback message discovery via direct directory scan (catches sessions not properly linked)
- Orphaned session recovery for messages with no matching session file
- `server.py`: Python HTTP server on port 8000 with `POST /refresh-data` endpoint that re-runs extraction
- `index.html` / `app.js` / `styles.css`: Single-page viewer with sidebar conversation list, date filter, full-text search
- Message view with tool call display, tool output, and assistant reasoning blocks
- Compact view mode, system message toggle, expand/collapse all controls
- Dark mode via CSS `prefers-color-scheme`
- `launch_viewer.sh`: Auto-detects python3 or python, starts server
- `run-source-linux.sh`, `run-source-mac.sh`, `run-source-windows.bat`: Cross-platform run scripts
