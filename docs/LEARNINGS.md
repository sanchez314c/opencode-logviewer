# Learnings

Notes on OpenCode's storage format, edge cases discovered during development, and decisions made as a result.

## OpenCode storage is more fragmented than expected

A single 118-exchange conversation generates 237+ files. Two message files per exchange (user + assistant), plus one or more part files per message for the actual content. This makes simple `grep` impractical for finding content, which is the whole reason this viewer exists.

## Timestamps are in milliseconds everywhere

All `time.created` and `time.updated` values in session, message, and part files are Unix epoch milliseconds. The check `if timestamp > 1000000000000` in `timestamp_to_date()` handles cases where a value might accidentally be in seconds.

## Session titles are unreliable

OpenCode auto-generates titles like "New session - 2025-10-03T17:11:45.095Z". The extractor detects these and replaces them with the first line of the first user message, truncated to 50 characters. This is much more useful for browsing.

## Part files can be truncated

When OpenCode is interrupted mid-response, the last part file may have unterminated JSON (an unclosed string). The `attempt_json_repair()` function tries two heuristic fixes:

1. Append a closing quote
2. Insert a closing quote at the error position reported by `json.JSONDecodeError`

Neither is guaranteed to work, but they cover most real-world cases encountered.

## Session files and message files can be out of sync

The fallback path `extract_direct_session_messages()` handles the case where message files exist in `message/ses_<id>/` but there's no corresponding `session/global/ses_<id>.json`. This happens when OpenCode crashes during session creation. These are recovered as "Recovered Conversation" entries.

## The `global` project is the default

Most sessions land in `session/global/`. Project-specific sessions appear in `session/<projectID>/` where the project ID is derived from the working directory. The extractor scans both.

## UTF-8 isn't guaranteed

Some older sessions contain message content with non-UTF-8 characters (e.g., from pasted terminal output). The extractor falls back to `latin-1` on `UnicodeDecodeError`. If both fail, the file is skipped.

## The `role` field can be anything in theory

In practice only `user`, `assistant`, and `system` appear. `app.js` applies different CSS classes based on `message-${message.role}`, so unknown roles will render without special styling (which is fine).

## Tool parts have changed structure across OpenCode versions

The current extractor handles parts with `type: "tool"` and `state.input` / `state.output`. Earlier OpenCode versions may use `type: "tool_use"` and `type: "tool_result"` as separate parts. If you're seeing empty tool sections, check the raw part files:

```bash
cat ~/.local/share/opencode/storage/part/msg_<id>/prt_*.json | python3 -m json.tool | grep type
```

## Reasoning blocks are stored as separate parts

Extended thinking output appears as `type: "reasoning"` parts with a `text` field. They're separate from the main text response. The extractor collects them and the frontend renders them in a distinct styled block.

## Large sessions are slow to load in the browser

A conversation with 500+ messages can generate a JSON file several megabytes in size. The browser's JSON parse and DOM construction are the bottleneck. The compact view toggle helps for reading, but the initial load is unavoidably slow for very large sessions. Consider adding pagination if this becomes a common issue.
