# OHIPS CP Agent Program Plan

## Mission
Build a small set of reliable agents that reduce manual reporting/admin effort across Jira, Confluence, email, and Word document workflows.

## Success Metrics
- Hours saved per week (target: 4-8+ in first month)
- Cycle time from data collection to executive-ready output (target: 50% reduction)
- Manual error rate in reports (target: <2%)
- Adoption: number of team workflows actively using agents

## First-Principles Constraints
- Start with high-frequency, rules-heavy workflows
- Keep a human approval gate before any external side effect
- Keep credentials in local config/secrets only
- Every run should produce an audit log

## Phase 1 Scope (2 weeks)
1. Stand up an agent factory pattern in this repo
2. Launch one production pilot: `OHIPS CP Agent` (Jira + Confluence -> Word)
3. Measure baseline and post-agent effort
4. Decide scale-up candidates for Phase 2

## Program Operating Model
- Intake: capture workflow, owner, trigger, approvals, systems touched
- Build: define spec, prompts, guardrails, test cases
- Validate: dry-run against known tickets/pages
- Deploy: scheduled or manual run with logs
- Review: weekly KPI check and backlog reprioritization

## Initial Agent Backlog
1. `OHIPS CP Agent` (Pilot)
Purpose: Produce weekly report artifacts from Jira/Confluence data with consistent formatting.
2. `Email Summary Agent`
Purpose: Summarize mailbox threads and extract action items.
3. `Jira Reconciliation Agent`
Purpose: Compare ticket states across sources and flag mismatches.

## Resource Requests
- GitHub repo initialization for versioned change tracking
- Named owners for each workflow and approval checkpoint
- Shared KPI sheet (baseline and weekly outcomes)

## Immediate Next Decision
Pick the pilot run mode for `OHIPS CP Agent`:
- Manual on-demand first
- Scheduled weekly first
