# OHIPS CP Agent

## 1) Business Objective
- Outcome: Generate consistent weekly OHIPS reporting documents from Jira and Confluence sources with minimal manual editing.
- Primary KPI: End-to-end report prep time reduced by at least 50%.
- Secondary KPI: Formatting/data defects under 2% per run.

## 2) Trigger
- Current mode: Manual on-demand
- Planned mode: Weekly scheduled run after pilot stability

## 3) Inputs and Context
- Systems: Jira, Confluence, local Word template
- Required files/config:
  - `config.yaml`
  - `main.py`
  - `html_to_professional_docx.py`
- Data boundaries:
  - Pull only configured pages/tickets
  - No write-back to Jira/Confluence

## 4) Decision Logic
- Validate config presence and required keys before run
- Halt run if auth fails or required fields are missing
- Produce explicit exception log for unresolved ticket references

## 5) Actions
- Read actions:
  - Fetch configured Confluence content
  - Fetch referenced Jira ticket fields
- Transform actions:
  - Merge and normalize data for document structure
- Write actions:
  - Produce local `.docx` output
- External side effects:
  - Optional upload/distribution only after human approval

## 6) Human Approval Gates
- Gate 1: Approve data completeness summary before final distribution
- Gate 2: Approve upload destination and final file name

## 7) Failure Handling
- Retry transient HTTP failures with backoff
- On partial data failure, produce report + missing-data appendix
- Never auto-distribute if any blocking validation fails

## 8) Logging and Audit
- Required fields: run_id, timestamp, source IDs, ticket count, failures, output filename
- Output artifacts:
  - run summary text file in `agents/logs/`
  - generated report document

## 9) Test Plan
- Happy path: known page/ticket set generates document with expected sections
- Bad input: invalid Jira token fails fast with clear log
- Integration: manual review of one weekly run against prior baseline
