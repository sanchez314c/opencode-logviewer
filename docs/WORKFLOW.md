# Workflow

## Daily use

The typical workflow after initial setup:

1. Open a terminal
2. `cd opencode-logviewer && ./launch_viewer.sh`
3. Browser opens automatically to `http://localhost:8000`
4. Browse conversations in the sidebar
5. Use Ctrl+C to stop the server when done

If you've had new OpenCode sessions since the last extraction, click the Refresh button in the UI header.

## First-time extraction

On first run, `server.py` detects that `data/index.json` doesn't exist and prompts:

```
WARNING: Data has not been extracted yet.
Would you like to extract data now? (y/n)
```

Type `y`. Extraction can take a while if you have many sessions. Progress is printed to the terminal.

## Manual extraction

Run extraction independently of the server:

```bash
python3 extract_logs.py
```

Output goes to `~/Desktop/opencode_log_viewer/data/`. Log goes to `~/Desktop/opencode_log_viewer/extraction.log`.

## Browsing conversations

**Sidebar:** Shows all conversations sorted newest-first by `created_timestamp`. Title comes from the session title in OpenCode, or the first user message if the title is generic ("New session...").

**Date filter:** Dropdown populated from unique `created_date` values. Selecting a date shows only conversations from that day.

**Search:** Filters by title and first message. Updates as you type. Not a full-text search of message content.

**Clicking a conversation:** Loads the full conversation JSON and renders all messages in the main view.

## Reading a conversation

Messages are displayed in chronological order with a timeline indicator on the left.

Color coding:
- Blue left border: user messages
- Green left border: assistant messages
- Orange left border: system messages

Each message header shows the role, message number, and timestamp.

**Toggle Compact View:** Collapses all message bodies to 100px height. Useful for skimming long conversations.

**Hide System Messages:** Hides messages with `role: system`. These are typically prompt context injected by OpenCode.

**Collapse All Messages / Expand All Messages:** Batch collapse or expand all message bodies.

Individual messages can also be collapsed/expanded with the Collapse/Expand button in their header.

## Tool calls

If a message contains tool calls, they appear in a grouped section below the message text. Each tool call shows:
- Tool name
- Input (JSON, scrollable, max 200px height)
- Output (text, scrollable, max 300px height)

## Reasoning blocks

If the assistant used extended thinking, the reasoning content appears in a separate block below the message, labeled "Assistant Reasoning" with an italic style.

## Refreshing data

The Refresh button in the header triggers `POST /refresh-data`, which runs `python3 extract_logs.py` via subprocess. On success, the frontend reloads `data/index.json` and re-renders the conversation list.
