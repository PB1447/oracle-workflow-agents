# Requirements Checklist

## Context

- OS: macOS on Apple Silicon (M1/M2/M3)
- Client: Microsoft Outlook for Mac (default to new Outlook unless user says otherwise)
- Auth model: local desktop automation only (no Graph, no Azure)

## Deliverables

- A primary executable script in the chosen folder (`zsh` preferred)
- Optional helper script(s) (AppleScript/JXA/Python) for extraction and parsing
- JSON output file
- Markdown output file
- README update with run and scheduling instructions

## Functional Requirements

1. Connect to Outlook for Mac through `osascript` automation.
2. Read Inbox messages from the last 48 hours.
3. Exclude obvious noise using heuristics:
   - Calendar response patterns
   - Auto-reply/out-of-office patterns
   - Newsletter/promo subject patterns
4. Group and summarize by:
   - sender
   - topic/theme (subject keyword clustering is acceptable)
   - urgency signals (importance, unread volume, flagged count)
5. Produce Markdown sections:
   - Executive summary (5-10 bullets)
   - Action-needed items
   - Waiting/FYI items
   - Top senders
   - Risk/urgent items

## Output Requirements

JSON should include:

- `generatedAt`
- `timezone`
- `windowHours`
- `processedCount`
- `excludedCount`
- `topSenders`
- `topics`
- `urgency`
- `sections`

Markdown should include matching summary sections and a metadata header.

## Robustness Requirements

- `set -euo pipefail` in shell entrypoint
- Clear error reporting for Outlook permission/session issues
- Temporary artifacts cleanup via `trap`
- No cloud APIs or external auth dependencies

## Documentation Requirements

README additions must include:

- Exact command to run the script manually
- `launchd` plist example for daily run at 08:00 local time
- `launchctl` load/start commands

## Verification Requirements

After implementation, run once and report:

- number of emails processed
- exact output paths
- exact error and remediation if automation/session blocks execution

## Common Remediation Notes

- Grant automation in System Settings -> Privacy & Security -> Automation
- Ensure Outlook has mailbox access and is signed in
- Open Outlook at least once in GUI before first automation run
