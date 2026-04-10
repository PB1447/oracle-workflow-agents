# Outlook Mac Local Email Summary Tool

This tool reads recent Outlook for Mac Inbox emails locally via AppleScript automation, filters noise, and writes:

- machine-readable JSON summary
- human-readable Markdown summary

It does not use Microsoft Graph/Azure auth.

## Prerequisites

- macOS (Apple Silicon supported)
- Microsoft Outlook for Mac installed and signed in
- Outlook opened at least once
- Terminal automation permission for Outlook

Grant permission in:
`System Settings -> Privacy & Security -> Automation`

## Run Once (Exact Command)

```bash
cd /Users/jamesudall/Desktop/ConfluenceJiraToWord
./email-summary-tool/scripts/run_daily_summary.sh ./email-summary-tool/output
```

Optional environment variable:

```bash
WINDOW_HOURS=48 ./email-summary-tool/scripts/run_daily_summary.sh ./email-summary-tool/output
```

## Outputs

Each run writes timestamped files and updates `latest-*` copies:

- `email-summary-tool/output/email-summary-YYYYMMDD-HHMMSS.json`
- `email-summary-tool/output/email-summary-YYYYMMDD-HHMMSS.md`
- `email-summary-tool/output/latest-email-summary.json`
- `email-summary-tool/output/latest-email-summary.md`

## launchd (Daily 08:00)

Sample plist included at:

- `/Users/jamesudall/Desktop/ConfluenceJiraToWord/email-summary-tool/com.local.outlook-email-summary.plist`

Install and start:

```bash
mkdir -p ~/Library/LaunchAgents
cp /Users/jamesudall/Desktop/ConfluenceJiraToWord/email-summary-tool/com.local.outlook-email-summary.plist ~/Library/LaunchAgents/
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.local.outlook-email-summary.plist
launchctl kickstart -k gui/$(id -u)/com.local.outlook-email-summary
```

Check status/logs:

```bash
launchctl print gui/$(id -u)/com.local.outlook-email-summary
cat /Users/jamesudall/Desktop/ConfluenceJiraToWord/email-summary-tool/output/launchd.log
cat /Users/jamesudall/Desktop/ConfluenceJiraToWord/email-summary-tool/output/launchd.err.log
```
