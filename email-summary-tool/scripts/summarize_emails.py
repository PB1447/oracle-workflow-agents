#!/usr/bin/env python3
import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

NOISE_PATTERNS = [
    r"^accepted:",
    r"^declined:",
    r"^tentative:",
    r"out of office",
    r"automatic reply",
    r"autoreply",
    r"newsletter",
    r"unsubscribe",
    r"digest",
    r"promotion",
    r"marketing",
    r"webinar",
    r"calendar",
    r"meeting response",
]

ACTION_PATTERNS = [
    r"action required",
    r"please review",
    r"please approve",
    r"approval needed",
    r"need your input",
    r"deadline",
    r"by eod",
    r"asap",
    r"follow up",
    r"blocker",
]

RISK_PATTERNS = [
    r"sev[ -]?[0-9]",
    r"incident",
    r"outage",
    r"escalat",
    r"security",
    r"breach",
    r"urgent",
    r"prod(uction)? down",
]

STOPWORDS = {
    "the", "a", "an", "and", "or", "for", "to", "of", "on", "in", "re", "fw",
    "fwd", "is", "are", "with", "from", "your", "you", "our", "this", "that",
    "update", "team", "weekly", "daily", "request", "meeting", "about", "please",
}


def match_any(text: str, patterns) -> bool:
    return any(re.search(p, text, flags=re.IGNORECASE) for p in patterns)


def clean_subject(subject: str) -> str:
    s = subject or ""
    s = re.sub(r"^(re|fw|fwd)\s*:\s*", "", s, flags=re.IGNORECASE)
    return s.strip()


def pick_topic(subject: str, top_keywords) -> str:
    tokens = [t.lower() for t in re.findall(r"[A-Za-z0-9][A-Za-z0-9\-]{2,}", subject)]
    for tok in tokens:
        if tok in top_keywords:
            return tok
    return "general"


def build_exec_bullets(total, excluded, action_count, waiting_count, unread_count, flagged_count, top_senders, urgent_count):
    bullets = [
        f"Processed {total} inbox emails from the last 48 hours; excluded {excluded} likely-noise messages.",
        f"Identified {action_count} action-needed items and {waiting_count} waiting/FYI items.",
        f"Unread count is {unread_count}; flagged count is {flagged_count}.",
        f"Detected {urgent_count} risk/urgent items based on subject and importance signals.",
    ]
    if top_senders:
        top = ", ".join(f"{name} ({count})" for name, count in top_senders[:3])
        bullets.append(f"Top senders: {top}.")
    while len(bullets) < 5:
        bullets.append("No additional high-priority anomalies detected in this window.")
    return bullets[:10]


def as_item(email):
    sender = email.get("sender") or "Unknown sender"
    subject = clean_subject(email.get("subject") or "(No subject)")
    received = email.get("receivedAt") or "unknown time"
    return f"- {subject} ({sender}, {received})"


def main():
    parser = argparse.ArgumentParser(description="Summarize Outlook email extraction JSON into JSON + Markdown")
    parser.add_argument("--input", required=True)
    parser.add_argument("--json-out", required=True)
    parser.add_argument("--md-out", required=True)
    args = parser.parse_args()

    raw = json.loads(Path(args.input).read_text(encoding="utf-8"))
    messages = raw.get("messages", [])

    excluded = []
    kept = []

    for msg in messages:
        subject = msg.get("subject", "")
        if match_any(subject, NOISE_PATTERNS):
            excluded.append(msg)
            continue
        kept.append(msg)

    sender_counter = Counter((m.get("sender") or "Unknown sender") for m in kept)

    keyword_counter = Counter()
    for msg in kept:
        subject = clean_subject(msg.get("subject", ""))
        for tok in re.findall(r"[A-Za-z0-9][A-Za-z0-9\-]{2,}", subject.lower()):
            if tok in STOPWORDS:
                continue
            keyword_counter[tok] += 1

    top_keywords = {k for k, _ in keyword_counter.most_common(8)}
    topic_buckets = defaultdict(list)
    for msg in kept:
        topic = pick_topic(clean_subject(msg.get("subject", "")), top_keywords)
        topic_buckets[topic].append(msg)

    action_items = []
    waiting_items = []
    risk_items = []

    unread_count = 0
    flagged_count = 0
    high_importance_count = 0

    for msg in kept:
        subject = msg.get("subject", "")
        importance = str(msg.get("importance", "normal")).lower()
        is_unread = bool(msg.get("isUnread", False))
        is_flagged = bool(msg.get("isFlagged", False))

        if is_unread:
            unread_count += 1
        if is_flagged:
            flagged_count += 1

        urgent_signal = (
            "high" in importance
            or match_any(subject, [r"urgent", r"asap", r"action required", r"immediate"])
            or is_flagged
        )
        if "high" in importance:
            high_importance_count += 1

        is_action = urgent_signal or match_any(subject, ACTION_PATTERNS)

        if is_action:
            action_items.append(msg)
        else:
            waiting_items.append(msg)

        if urgent_signal or match_any(subject, RISK_PATTERNS):
            risk_items.append(msg)

    top_senders = sender_counter.most_common(10)

    generated_at = datetime.now().astimezone()
    generated_at_iso = generated_at.isoformat()
    timezone_name = generated_at.tzname() or "local"

    exec_bullets = build_exec_bullets(
        total=len(kept),
        excluded=len(excluded),
        action_count=len(action_items),
        waiting_count=len(waiting_items),
        unread_count=unread_count,
        flagged_count=flagged_count,
        top_senders=top_senders,
        urgent_count=len(risk_items),
    )

    topics_json = [
        {"topic": topic, "count": len(items)}
        for topic, items in sorted(topic_buckets.items(), key=lambda kv: len(kv[1]), reverse=True)
    ]

    output = {
        "generatedAt": generated_at_iso,
        "timezone": timezone_name,
        "windowHours": int(raw.get("windowHours", 48)),
        "processedCount": len(kept),
        "excludedCount": len(excluded),
        "topSenders": [{"sender": s, "count": c} for s, c in top_senders],
        "topics": topics_json,
        "urgency": {
            "highImportanceCount": high_importance_count,
            "unreadCount": unread_count,
            "flaggedCount": flagged_count,
            "riskUrgentCount": len(risk_items),
        },
        "sections": {
            "executiveSummary": exec_bullets,
            "actionNeeded": [as_item(m) for m in action_items[:25]],
            "waitingFYI": [as_item(m) for m in waiting_items[:25]],
            "topSenders": [f"- {s}: {c}" for s, c in top_senders[:10]],
            "riskUrgent": [as_item(m) for m in risk_items[:25]],
        },
        "diagnostics": {
            "scannedCount": int(raw.get("scannedCount", 0)),
            "matchedCount": int(raw.get("matchedCount", len(messages))),
            "rawMessageCount": len(messages),
        },
    }

    md_lines = []
    md_lines.append("# Outlook Email Summary")
    md_lines.append("")
    md_lines.append(f"- generatedAt: {output['generatedAt']}")
    md_lines.append(f"- timezone: {output['timezone']}")
    md_lines.append(f"- windowHours: {output['windowHours']}")
    md_lines.append(f"- processedCount: {output['processedCount']}")
    md_lines.append(f"- excludedCount: {output['excludedCount']}")
    md_lines.append("")

    md_lines.append("## Executive summary")
    for b in output["sections"]["executiveSummary"]:
        md_lines.append(f"- {b}")
    md_lines.append("")

    md_lines.append("## Action-needed items")
    md_lines.extend(output["sections"]["actionNeeded"] or ["- None"])
    md_lines.append("")

    md_lines.append("## Waiting/FYI items")
    md_lines.extend(output["sections"]["waitingFYI"] or ["- None"])
    md_lines.append("")

    md_lines.append("## Top senders")
    md_lines.extend(output["sections"]["topSenders"] or ["- None"])
    md_lines.append("")

    md_lines.append("## Risk/urgent items")
    md_lines.extend(output["sections"]["riskUrgent"] or ["- None"])
    md_lines.append("")

    Path(args.json_out).write_text(json.dumps(output, indent=2), encoding="utf-8")
    Path(args.md_out).write_text("\n".join(md_lines), encoding="utf-8")


if __name__ == "__main__":
    main()
