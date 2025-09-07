# Deployment

This is a local utility. It's not designed for network deployment. These notes cover running it persistently on your own machine.

## Running as a systemd user service (Linux)

Create `~/.config/systemd/user/opencode-logviewer.service`:

```ini
[Unit]
Description=OpenCode Log Viewer
After=network.target

[Service]
Type=simple
WorkingDirectory=/path/to/opencode-logviewer
ExecStart=/usr/bin/python3 /path/to/opencode-logviewer/server.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
```

Enable and start:

```bash
systemctl --user enable opencode-logviewer
systemctl --user start opencode-logviewer
systemctl --user status opencode-logviewer
```

The service starts the browser auto-open thread, but since this runs in the background you'll want to disable that. In `server.py`, the `open_browser()` thread is started before `serve_forever()`. You can comment out:

```python
# threading.Thread(target=open_browser, daemon=True).start()
```

to prevent it from opening a browser tab every time the service starts.

## Running as a launchd service (macOS)

Create `~/Library/LaunchAgents/com.sanchez314c.opencode-logviewer.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>com.sanchez314c.opencode-logviewer</string>
  <key>ProgramArguments</key>
  <array>
    <string>/usr/bin/python3</string>
    <string>/path/to/opencode-logviewer/server.py</string>
  </array>
  <key>WorkingDirectory</key>
  <string>/path/to/opencode-logviewer</string>
  <key>RunAtLoad</key>
  <true/>
  <key>KeepAlive</key>
  <true/>
</dict>
</plist>
```

Load it:

```bash
launchctl load ~/Library/LaunchAgents/com.sanchez314c.opencode-logviewer.plist
```

## Port

The server binds to `0.0.0.0:8000` via `socketserver.TCPServer`. If port 8000 is taken, edit `PORT = 8000` at the top of `server.py`.

## Security note

Do not expose port 8000 to a network. The server has no authentication and serves your entire OpenCode conversation history as static files. Keep it on localhost.

If you need to access it from another machine on your LAN, use an SSH tunnel:

```bash
ssh -L 8000:localhost:8000 user@machine
```

Then access `http://localhost:8000` on the machine running the tunnel.
