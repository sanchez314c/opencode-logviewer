#!/usr/bin/env python3
"""
OpenCode Chat Log Viewer Server

This script serves the web UI and handles the refresh data action.
"""

import os
import sys
import json
import subprocess
import http.server
import socketserver
import webbrowser
import threading
import time
from pathlib import Path

# Configuration
PORT = 8000
VIEWER_DIR = Path(os.path.dirname(os.path.abspath(__file__)))
EXTRACT_SCRIPT = VIEWER_DIR / "extract_logs.py"

# Ensure the extract script is executable
os.chmod(EXTRACT_SCRIPT, 0o755)


class ViewerHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        # Set the directory to serve files from
        self.directory = str(VIEWER_DIR)
        super().__init__(*args, **kwargs)

    def do_POST(self):
        # Handle POST requests
        if self.path == '/refresh-data':
            self.handle_refresh_data()
        else:
            self.send_error(404, "Not Found")

    def handle_refresh_data(self):
        """Handle the refresh data action by running the extract script"""
        try:
            # Run the extract script with a timeout to prevent indefinite hangs
            result = subprocess.run(
                [sys.executable, str(EXTRACT_SCRIPT)],
                capture_output=True,
                text=True,
                timeout=300  # 5 minutes max
            )

            # Check if the script was successful
            if result.returncode == 0:
                response = {"success": True}
            else:
                # Include both stderr and any stdout output for diagnostics
                error_detail = result.stderr or result.stdout or "No output from script"
                response = {"success": False, "error": error_detail}

            # Send the response
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))

        except subprocess.TimeoutExpired:
            response = {"success": False, "error": "Extraction timed out after 5 minutes"}
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
        except Exception as e:
            # Send error response
            response = {"success": False, "error": str(e)}
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))


def main():
    """Start the server"""
    print(f"Starting OpenCode Chat Log Viewer server on port {PORT}...")
    print(f"Serving files from: {VIEWER_DIR}")
    print(f"Open your browser to: http://localhost:{PORT}")
    print("Press Ctrl+C to quit")

    # Create the data directory if it doesn't exist
    data_dir = VIEWER_DIR / "data"
    os.makedirs(data_dir, exist_ok=True)

    # Check if extract script has been run
    index_file = data_dir / "index.json"
    if not index_file.exists():
        print("\nWARNING: Data has not been extracted yet.")
        print("Would you like to extract data now? (y/n)")
        if input().lower().startswith('y'):
            try:
                print("\nExtracting data...")
                subprocess.run([sys.executable, str(EXTRACT_SCRIPT)], check=True)
                print("Data extraction complete.")
            except subprocess.CalledProcessError:
                print("Error extracting data. You can try again later using the 'Refresh' button.")

    # Function to open browser after a short delay
    def open_browser():
        # Wait for server to start
        time.sleep(1.5)
        print(f"\nOpening browser to: http://localhost:{PORT}")
        webbrowser.open(f"http://localhost:{PORT}")

    # Start browser in a separate thread
    threading.Thread(target=open_browser, daemon=True).start()

    # Start the server.
    # NOTE: Binds to all interfaces ("") intentionally so the viewer is
    # reachable from other machines on the local network. This is a local
    # development tool only — do not expose to untrusted networks.
    with socketserver.TCPServer(("", PORT), ViewerHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server...")
            httpd.shutdown()


if __name__ == "__main__":
    main()
