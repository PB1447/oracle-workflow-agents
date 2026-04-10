# Agents Directory

This folder is the local "agent factory" for reusable workflow agents.

## Structure
- `registry.yaml`: active/paused agents and metadata
- `specs/`: one spec per agent
- `templates/`: reusable templates for future agents
- `logs/`: per-run artifacts, summaries, and audit trails

## Build Standard
Each agent should define:
- Business objective and KPI
- Trigger
- Inputs and context sources
- Decision rules
- Actions
- Human approval gate(s)
- Failure/rollback behavior
- Logging and audit output
