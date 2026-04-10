#!/bin/bash

# This script sets up a weekly launchd job on macOS to run the automation.
# It creates a plist file in ~/Library/LaunchAgents and loads it.

JOB_LABEL="com.confluencejira.weekly"
PLIST_PATH="$HOME/Library/LaunchAgents/${JOB_LABEL}.plist"

# Resolve the path to the virtual environment's python interpreter
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}") && pwd)"
PYTHON="${SCRIPT_DIR}/venv/bin/python"

# Create the plist content
cat > "${PLIST_PATH}" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key><string>${JOB_LABEL}</string>
    <key>ProgramArguments</key>
    <array>
        <string>${PYTHON}</string>
        <string>${SCRIPT_DIR}/main.py</string>
    </array>
    <key>WorkingDirectory</key><string>${SCRIPT_DIR}</string>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Weekday</key><integer>1</integer>   <!-- Monday -->
        <key>Hour</key><integer>7</integer>
        <key>Minute</key><integer>0</integer>
    </dict>
    <key>StandardOutPath</key><string>${SCRIPT_DIR}/automation.log</string>
    <key>StandardErrorPath</key><string>${SCRIPT_DIR}/automation.log</string>
    <key>RunAtLoad</key><false/>
</dict>
</plist>
EOF

echo "LaunchAgent plist written to ${PLIST_PATH}"

# Load the job
launchctl unload "${PLIST_PATH}" 2>/dev/null || true
launchctl load "${PLIST_PATH}"

echo "LaunchAgent ${JOB_LABEL} loaded. Script will run weekly on Monday at 07:00 AM."
