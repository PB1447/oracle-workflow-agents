#!/usr/bin/env zsh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
TOOL_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
OUTPUT_DIR="${1:-$TOOL_DIR/output}"
WINDOW_HOURS="${WINDOW_HOURS:-48}"

mkdir -p "$OUTPUT_DIR"

TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
RAW_JSON="${TMPDIR:-/tmp}/outlook-raw-${TIMESTAMP}-$$.json"
ERR_LOG="${TMPDIR:-/tmp}/outlook-raw-${TIMESTAMP}-$$.err"
JSON_OUT="$OUTPUT_DIR/email-summary-${TIMESTAMP}.json"
MD_OUT="$OUTPUT_DIR/email-summary-${TIMESTAMP}.md"
LATEST_JSON="$OUTPUT_DIR/latest-email-summary.json"
LATEST_MD="$OUTPUT_DIR/latest-email-summary.md"

cleanup() {
  rm -f "$RAW_JSON" "$ERR_LOG"
}
trap cleanup EXIT

if ! osascript "$SCRIPT_DIR/extract_outlook.applescript" "$WINDOW_HOURS" >"$RAW_JSON" 2>"$ERR_LOG"; then
  echo "ERROR: Outlook extraction failed."
  echo "--- osascript error ---"
  cat "$ERR_LOG"
  echo "-----------------------"
  echo "Next steps:"
  echo "1) Open Outlook and confirm you are signed in."
  echo "2) Allow automation in System Settings -> Privacy & Security -> Automation."
  echo "3) Re-run: $0 ${1:-$OUTPUT_DIR}"
  exit 1
fi

python3 "$SCRIPT_DIR/summarize_emails.py" \
  --input "$RAW_JSON" \
  --json-out "$JSON_OUT" \
  --md-out "$MD_OUT"

cp "$JSON_OUT" "$LATEST_JSON"
cp "$MD_OUT" "$LATEST_MD"

PROCESSED_COUNT="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["processedCount"])' "$JSON_OUT")"
EXCLUDED_COUNT="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["excludedCount"])' "$JSON_OUT")"

cat <<REPORT
SUCCESS
processedCount: $PROCESSED_COUNT
excludedCount: $EXCLUDED_COUNT
jsonPath: $JSON_OUT
markdownPath: $MD_OUT
latestJsonPath: $LATEST_JSON
latestMarkdownPath: $LATEST_MD
REPORT
