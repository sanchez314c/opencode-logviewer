#!/bin/bash
#
# OpenCode Log Viewer - macOS Source Runner
#

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${CYAN}"
echo "╔══════════════════════════════════════════════════════════╗"
echo "║        OpenCode Log Viewer - macOS Source Runner        ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo -e "${NC}"

echo -e "${BLUE}[INFO]${NC} Working directory: $(pwd)"
echo ""

# Check Python
if command -v python3 &>/dev/null; then
    PYTHON=python3
elif command -v python &>/dev/null; then
    PYTHON=python
else
    echo -e "${RED}[ERROR]${NC} Python not found. Install Python 3.6+ (brew install python)."
    exit 1
fi
echo -e "${GREEN}[OK]${NC} $($PYTHON --version)"

# Kill any existing server on port 8000
PORT_PID=$(lsof -ti :8000 2>/dev/null || true)
if [ -n "$PORT_PID" ]; then
    echo -e "${YELLOW}[CLEANUP]${NC} Killing existing process on port 8000 (PID: $PORT_PID)"
    kill -9 "$PORT_PID" 2>/dev/null || true
    sleep 0.5
fi

# Extract logs if data/ is empty
if [ ! -f "data/index.json" ]; then
    echo -e "${BLUE}[SETUP]${NC} Extracting OpenCode logs..."
    $PYTHON extract_logs.py || echo -e "${YELLOW}[WARN]${NC} Extraction had issues — continuing anyway"
fi

echo ""
echo -e "${GREEN}[START]${NC} Starting server on http://localhost:8000"
echo -e "${BLUE}[NOTE]${NC} Open browser at http://localhost:8000"
echo -e "${BLUE}[NOTE]${NC} Press Ctrl+C to stop"
echo ""

# Auto-open browser on macOS
(sleep 2 && open "http://localhost:8000") &

$PYTHON server.py
