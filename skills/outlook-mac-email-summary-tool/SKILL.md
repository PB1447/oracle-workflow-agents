---
name: outlook-mac-email-summary-tool
description: Build or maintain a standalone local email-summary tool for Outlook on macOS (Apple Silicon) using local automation only (AppleScript/JXA via osascript) and no Graph/Azure APIs. Use when a user wants daily Outlook Inbox summarization, JSON and Markdown outputs, noise filtering, sender/theme grouping, urgency detection, launchd scheduling, and robust macOS automation error handling.
---

# Outlook Mac Email Summary Tool

## Overview

Implement and validate a local, repo-contained Outlook-for-Mac email-summary workflow.
Assume `new Outlook for Mac` by default unless the user explicitly asks for classic Outlook behavior.

## Workflow

1. Confirm scope and paths.
2. Build a single-entry script (usually `zsh`) plus helper scripts as needed.
3. Pull Inbox messages from the last 48 hours through local Outlook automation (`osascript`).
4. Filter likely noise by subject/type heuristics.
5. Summarize by sender, topic/theme, and urgency signals.
6. Write JSON and Markdown outputs with `generatedAt` and timezone metadata.
7. Add README run instructions and a `launchd` schedule example for 08:00 daily.
8. Run once and report processed count, output paths, and exact failure remediation if blocked.

## Implementation Rules

- Use local desktop automation only; do not use Graph/Azure/cloud auth.
- Prefer robust shell defaults in entry scripts: `set -euo pipefail`.
- Handle Outlook automation failures clearly:
  - Outlook not running
  - Automation permission denied
  - Inbox not accessible
  - Empty result set
- Keep output deterministic and concise.
- Use short, explicit heuristics for noise filtering and urgency signals.

## Required Output Sections

Generate Markdown with these sections:

- Executive summary (5-10 bullets)
- Action-needed items
- Waiting/FYI items
- Top senders
- Risk/urgent items

Generate JSON containing:

- `generatedAt` (ISO-8601)
- `timezone`
- `windowHours`
- `processedCount`
- `excludedCount`
- `topSenders`
- `topics`
- `urgency`
- `sections` (matching markdown categories)

## Conventions

- Prefer repo-local paths for scripts and outputs.
- Keep helper logic modular if parsing or clustering becomes non-trivial.
- If an assumption is needed (mailbox name, output directory), choose a sensible default and state it in output.
- After implementation, ask whether to keep `new Outlook for Mac` defaults or adapt for classic Outlook.

## Resources

- Use [requirements-checklist.md](references/requirements-checklist.md) as the execution checklist and acceptance criteria.
