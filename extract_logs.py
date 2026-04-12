#!/usr/bin/env python3
"""
OpenCode Chat Log Extractor (Improved Version)

This script extracts chat logs from OpenCode CLI and saves them as JSON files
for use with the chat log viewer. It uses a more robust approach to ensure
complete conversations.
"""

import os
import json
import datetime
import re
import traceback
from pathlib import Path
import shutil
from collections import defaultdict
import sys
import logging

# Configure logging — ensure log directory exists before opening the file handler
_log_dir = os.path.expanduser("~/Desktop/opencode_log_viewer")
os.makedirs(_log_dir, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(_log_dir, "extraction.log")),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("extractor")

# Paths
OPENCODE_DIR = Path(os.path.expanduser("~/.local/share/opencode"))
SESSION_DIR = OPENCODE_DIR / "storage" / "session"
MESSAGE_DIR = OPENCODE_DIR / "storage" / "message"
PART_DIR = OPENCODE_DIR / "storage" / "part"
OUTPUT_DIR = Path(os.path.expanduser("~/Desktop/opencode_log_viewer/data"))
INDEX_FILE = OUTPUT_DIR / "index.json"


def ensure_dir(directory):
    """Ensure the directory exists"""
    os.makedirs(directory, exist_ok=True)


def timestamp_to_date(timestamp, date_format="%Y-%m-%d"):
    """Convert timestamp to human-readable date"""
    if not timestamp:
        return "Unknown_date"
    try:
        # Handle milliseconds
        if timestamp > 1000000000000:  # If in milliseconds
            timestamp = timestamp / 1000
        return datetime.datetime.fromtimestamp(timestamp).strftime(date_format)
    except (OSError, OverflowError, ValueError):
        return "Unknown_date"


def attempt_json_repair(content):
    """Attempt to repair malformed JSON"""
    try:
        # Try to parse as is first
        json_obj = json.loads(content)
        return json_obj
    except json.JSONDecodeError as e:
        logger.debug("Attempting to repair JSON: %s", e)

        # Try to fix unterminated strings
        if "Unterminated string" in str(e):
            # Try adding closing quotes at the end
            try:
                fixed_content = content + '"'
                json_obj = json.loads(fixed_content)
                return json_obj
            except json.JSONDecodeError:
                pass

            # Try inserting a closing quote at the error position
            try:
                error_pos = e.pos
                fixed_content = content[:error_pos] + '"' + content[error_pos:]
                json_obj = json.loads(fixed_content)
                return json_obj
            except json.JSONDecodeError:
                pass

        # If we can't repair, raise the original error
        raise


def safe_load_json(file_path):
    """Safely load a JSON file, attempting repair if necessary"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            return attempt_json_repair(content)
    except json.JSONDecodeError as e:
        logger.warning(f"Error decoding JSON from {file_path}: {e}")
        return None
    except UnicodeDecodeError as e:
        logger.warning(f"Unicode decode error from {file_path}: {e}")
        try:
            # Try with different encoding
            with open(file_path, 'r', encoding='latin-1') as f:
                content = f.read()
                return attempt_json_repair(content)
        except Exception as e2:
            logger.error(f"Failed with alternate encoding: {e2}")
            return None
    except IOError as e:
        logger.error(f"IO error reading {file_path}: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error reading {file_path}: {e}")
        return None


def get_all_sessions():
    """Get all session files from the storage structure"""
    sessions = []

    # Look for sessions in both global and project directories
    # First check global directory
    global_dir = SESSION_DIR / "global"
    if global_dir.exists():
        for session_file in global_dir.glob("ses_*.json"):
            sessions.append((session_file, "global"))

    # Then check project directories
    for project_dir in SESSION_DIR.glob("*"):
        if project_dir.is_dir() and project_dir.name != "global":
            for session_file in project_dir.glob("ses_*.json"):
                sessions.append((session_file, project_dir.name))

    return sessions


def extract_direct_session_messages():
    """Find all message files directly in the message directory structure"""
    # This is a fallback approach to find messages that might not be properly
    # linked to sessions
    session_messages = defaultdict(list)

    # Scan the message directory for direct message files
    for message_dir in MESSAGE_DIR.glob("ses_*"):
        if message_dir.is_dir():
            session_id = message_dir.name

            # Find all message files for this session
            for message_file in message_dir.glob("msg_*.json"):
                message_data = safe_load_json(message_file)
                if message_data:
                    # Get basic message data
                    message_id = message_data.get("id", "")
                    role = message_data.get("role", "unknown")
                    timestamp = message_data.get("time", {}).get("created", 0)

                    # Extract content
                    content = extract_message_content(message_id, message_data)

                    # Add to the session's messages
                    session_messages[session_id].append({
                        "id": message_id,
                        "role": role,
                        "timestamp": timestamp,
                        "content": content
                    })

    # Sort each session's messages by timestamp
    for session_id in session_messages:
        session_messages[session_id].sort(key=lambda x: x["timestamp"])

    return session_messages


def get_parts_for_message(message_id):
    """Get all parts for a message"""
    parts = []
    parts_dir = PART_DIR / message_id

    if not parts_dir.exists():
        return parts

    # Get all part files
    for part_file in sorted(parts_dir.glob("prt_*.json")):
        part_data = safe_load_json(part_file)
        if part_data:
            parts.append(part_data)

    return parts


def extract_text_from_parts(parts):
    """Extract text content from parts with proper formatting"""
    text_content = ""
    tool_calls = []
    tool_results = []
    reasoning = ""

    # First collect all content by type
    for part in parts:
        part_type = part.get("type", "")

        # Handle different types of parts
        if part_type == "text":
            content = part.get("text", "")
            if content:
                if text_content:
                    text_content += "\n\n"
                text_content += content

        elif part_type == "tool":
            # Handle tool use
            tool_name = part.get("tool", "")
            tool_state = part.get("state", {})
            tool_input = tool_state.get("input", {})
            tool_output = tool_state.get("output", "")

            if tool_name:
                tool_calls.append({
                    "tool": tool_name,
                    "input": tool_input
                })

                # Keep tool_results parallel to tool_calls so the frontend can
                # index both arrays by the same position (tool_results[idx]).
                # Use None when a tool has no output rather than omitting the entry.
                if tool_output:
                    tool_results.append({
                        "tool": tool_name,
                        "output": tool_output
                    })
                else:
                    tool_results.append(None)

        elif part_type == "reasoning":
            # Include reasoning as it's part of the assistant's thought process
            content = part.get("text", "")
            if content:
                if reasoning:
                    reasoning += "\n\n"
                reasoning += content

    # Return all content parts separately
    return {
        "text": text_content,
        "tool_calls": tool_calls,
        "tool_results": tool_results,
        "reasoning": reasoning
    }


def extract_message_content(message_id, message_data=None):
    """Extract content for a message, combining parts and direct content"""
    # Get parts for this message
    parts = get_parts_for_message(message_id)
    content = extract_text_from_parts(parts)

    # If no content was extracted from parts and message_data is provided
    if (not content["text"] and not content["tool_calls"]) and message_data:
        # Some message files might have a 'content' field directly
        direct_content = message_data.get("content", "")
        if direct_content:
            if isinstance(direct_content, str):
                content["text"] = direct_content
            elif isinstance(direct_content, dict):
                # Merge the direct content with our structure
                for key, value in direct_content.items():
                    if key in content and value:
                        content[key] = value

    return content


def clean_for_filename(text):
    """Clean text for use in filenames (ASCII-safe, no path separators)"""
    if not text:
        return "untitled"
    # Remove anything that isn't ASCII alphanumeric, space, or hyphen
    cleaned = re.sub(r'[^a-zA-Z0-9\s-]', '', text).strip()
    # Replace runs of spaces/hyphens with a single underscore
    cleaned = re.sub(r'[-\s]+', '_', cleaned)
    # Limit length and strip trailing underscores
    return cleaned[:50].strip('_') or "untitled"


def extract_messages_by_session_id(session_id):
    """Extract all messages for a specific session"""
    messages = []
    message_dir = MESSAGE_DIR / session_id

    # Check if the session-specific message directory exists
    if message_dir.exists() and message_dir.is_dir():
        for message_file in message_dir.glob("msg_*.json"):
            message_data = safe_load_json(message_file)
            if message_data:
                # Get message ID and role
                message_id = message_data.get("id", "")
                role = message_data.get("role", "unknown")
                timestamp = message_data.get("time", {}).get("created", 0)

                # Extract content
                content = extract_message_content(message_id, message_data)

                # Add message to list with its content
                messages.append({
                    "id": message_id,
                    "role": role,
                    "timestamp": timestamp,
                    "content": content
                })

    # Sort messages by timestamp
    messages.sort(key=lambda x: x["timestamp"])
    return messages


def extract_all_sessions_data():
    """Extract data for all sessions"""
    # Get all session files
    session_files = get_all_sessions()
    logger.info(f"Found {len(session_files)} session files")

    # Also get all messages organized by session ID (as a fallback)
    direct_session_messages = extract_direct_session_messages()
    logger.info(f"Found {len(direct_session_messages)} sessions with direct messages")

    # Process all sessions
    sessions_data = []

    # Show progress indicator
    total = len(session_files)
    completed = 0

    if total == 0:
        logger.info("No session files found to process")

    for session_file, project_id in session_files:
        try:
            # Update progress
            completed += 1
            if completed % 10 == 0 or completed == total:
                percent = int(completed / total * 100) if total > 0 else 100
                sys.stdout.write(
                    f"Processing sessions: {percent}% complete ({completed}/{total})\r")
                sys.stdout.flush()

            # Load session data
            session_data = safe_load_json(session_file)
            if not session_data:
                logger.warning(f"Could not load session data from {session_file}")
                continue

            # Get session ID
            session_id = session_data.get("id", "")
            if not session_id:
                logger.warning(f"No session ID found in {session_file}")
                continue

            # Get timestamp and title
            created_ts = session_data.get("time", {}).get("created", 0)
            updated_ts = session_data.get("time", {}).get("updated", 0)
            title = session_data.get("title", "Untitled Conversation")
            directory = session_data.get("directory", "")

            # Extract messages using the session ID
            messages = extract_messages_by_session_id(session_id)

            # If no messages found but we have direct messages for this session ID
            if not messages and session_id in direct_session_messages:
                messages = direct_session_messages[session_id]
                logger.info(f"Used direct messages for session {session_id}")

            # Skip sessions with no messages
            if not messages:
                logger.debug(f"No messages found for session {session_id}, skipping")
                continue

            # Check if any message has actual content
            has_real_content = False
            first_user_message = None

            for msg in messages:
                if msg["role"] == "user" and not first_user_message:
                    first_user_message = msg["content"]["text"] if isinstance(
                        msg["content"], dict) and "text" in msg["content"] else str(msg["content"])

                content = msg["content"]
                if isinstance(content, dict):
                    if content.get("text") or content.get("tool_calls"):
                        has_real_content = True
                        break
                else:
                    if content and len(str(content)) > 20:
                        has_real_content = True
                        break

            if not has_real_content:
                logger.debug(f"No real content found in session {session_id}, skipping")
                continue

            # If title is generic, use the first user message
            if title.startswith("New session"):
                if first_user_message:
                    # Use first line of first user message, truncated
                    first_line = first_user_message.split("\n")[0].strip()
                    if first_line:
                        title = first_line[:50] + ("..." if len(first_line) > 50 else "")

            # Create a date string for grouping
            date_str = timestamp_to_date(created_ts)

            # Add to sessions data
            sessions_data.append({
                "session_id": session_id,
                "project_id": project_id,
                "title": title,
                "directory": directory,
                "created_timestamp": created_ts,
                "updated_timestamp": updated_ts,
                "created_date": date_str,
                "first_message": first_user_message,
                "messages": messages
            })

        except Exception as e:
            logger.error(f"Error processing session {session_file}: {e}", exc_info=True)

    # Create sessions from direct messages that don't match any existing session
    session_ids = set(s["session_id"] for s in sessions_data)
    orphaned_sessions = [sid for sid in direct_session_messages.keys() if sid not in session_ids]

    logger.info(f"Found {len(orphaned_sessions)} orphaned sessions with direct messages")

    for session_id in orphaned_sessions:
        messages = direct_session_messages[session_id]

        # Skip if no messages
        if not messages:
            continue

        # Get first timestamp as created time (messages is non-empty here)
        created_ts = min(msg["timestamp"] for msg in messages)
        # Get last timestamp as updated time
        updated_ts = max(msg["timestamp"] for msg in messages)

        # Try to find a title
        title = "Recovered Conversation"
        first_user_message = None

        for msg in messages:
            if msg["role"] == "user":
                content = msg["content"]
                if isinstance(content, dict) and "text" in content:
                    first_user_message = content["text"]
                elif isinstance(content, str):
                    first_user_message = content

                if first_user_message:
                    first_line = first_user_message.split("\n")[0].strip()
                    if first_line:
                        title = first_line[:50] + ("..." if len(first_line) > 50 else "")
                    break

        # Create a date string for grouping
        date_str = timestamp_to_date(created_ts)

        # Add to sessions data
        sessions_data.append({
            "session_id": session_id,
            "project_id": "recovered",
            "title": title,
            "directory": "",
            "created_timestamp": created_ts,
            "updated_timestamp": updated_ts,
            "created_date": date_str,
            "first_message": first_user_message,
            "messages": messages
        })

    return sessions_data


def save_sessions_to_files(sessions_data):
    """Save extracted sessions to files and create index"""
    # Ensure output directory exists
    ensure_dir(OUTPUT_DIR)

    # Clear existing data
    for item in os.listdir(OUTPUT_DIR):
        item_path = os.path.join(OUTPUT_DIR, item)
        if os.path.isfile(item_path) and item != ".DS_Store":
            os.unlink(item_path)
        elif os.path.isdir(item_path):
            shutil.rmtree(item_path)

    # Process and save sessions
    session_index = []

    logger.info(f"Saving {len(sessions_data)} sessions to files...")

    total_sessions = len(sessions_data)
    for i, session_data in enumerate(sessions_data):
        if i % 10 == 0 or i == total_sessions - 1:
            percent = int(i / total_sessions * 100) if total_sessions > 0 else 100
            sys.stdout.write(f"Saving sessions: {percent}% complete ({i}/{len(sessions_data)})\r")
            sys.stdout.flush()

        try:
            # Get session details
            session_id = session_data["session_id"]
            date_str = session_data["created_date"]
            title = session_data["title"]

            # Create a filename with date prefix and clean title
            filename = f"{date_str}_{clean_for_filename(title)}_{session_id[:8]}.json"

            # Ensure directory for date exists
            date_dir = OUTPUT_DIR / date_str
            ensure_dir(date_dir)

            # Create output path
            output_path = date_dir / filename

            # Remove messages from the index data to keep it small
            index_data = {k: v for k, v in session_data.items() if k != "messages"}

            # Add to index
            index_data["file_path"] = str(output_path.relative_to(OUTPUT_DIR))
            session_index.append(index_data)

            # Write the session data to a file
            with open(output_path, 'w', encoding='utf-8') as out_file:
                json.dump(session_data, out_file, indent=2)

        except Exception as e:
            sid = session_data.get('session_id', 'unknown')
            logger.error("Error saving session %s: %s", sid, e, exc_info=True)

    # Create the index file
    with open(INDEX_FILE, 'w', encoding='utf-8') as index_file:
        json.dump(session_index, index_file, indent=2)

    return len(session_index)


def main():
    """Main function"""
    print("OpenCode Chat Log Extractor (Improved)")
    print("=====================================")

    # Show start time
    start_time = datetime.datetime.now()
    logger.info(f"Started at: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")

    try:
        # Extract all sessions data
        print("\nExtracting sessions data...")
        sessions_data = extract_all_sessions_data()

        # Sort sessions by timestamp (newest first)
        sessions_data.sort(key=lambda x: x["created_timestamp"], reverse=True)

        # Save sessions to files and create index
        print("\nSaving sessions to files...")
        saved_count = save_sessions_to_files(sessions_data)

        # Calculate elapsed time
        end_time = datetime.datetime.now()
        elapsed = end_time - start_time
        elapsed_str = str(elapsed).split('.')[0]  # Remove microseconds

        logger.info("Extraction complete!")
        logger.info(f"All conversations have been extracted and organized in: {OUTPUT_DIR}")
        logger.info(f"Total found: {len(sessions_data)}")
        logger.info(f"Total saved: {saved_count}")
        logger.info(f"Time taken: {elapsed_str}")
        logger.info(f"Finished at: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")

        print("\nExtraction complete!")
        print(f"All conversations have been extracted and organized in: {OUTPUT_DIR}")
        print(f"Total found: {len(sessions_data)}")
        print(f"Total saved: {saved_count}")
        print(f"Time taken: {elapsed_str}")

    except Exception as e:
        logger.error("Error during extraction: %s", e, exc_info=True)
        print("Error during extraction: {}".format(e))
        traceback.print_exc()


if __name__ == "__main__":
    main()
