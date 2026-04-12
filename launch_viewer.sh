#!/bin/bash

# OpenCode Chat Log Viewer Launcher

# Get the directory of this script
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Set Python command based on what's available
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "Error: Python is not installed or not in PATH"
    exit 1
fi

# Make sure server.py is executable
chmod +x "$SCRIPT_DIR/server.py"

# Run server.py
echo "Starting OpenCode Chat Log Viewer..."
cd "$SCRIPT_DIR" || exit 1
"$PYTHON_CMD" server.py

# Exit gracefully
exit 0
