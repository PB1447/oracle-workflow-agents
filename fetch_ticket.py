#!/usr/bin/env python3
"""Quick script to fetch a specific Jira ticket."""

import sys
import yaml
import json
import requests

# Load config
with open("config.yaml") as f:
    cfg = yaml.safe_load(f)

# Get ticket key from command line
ticket_key = sys.argv[1] if len(sys.argv) > 1 else "OHFI-1780"

# Fetch the ticket
base = cfg["jira"]["base_url"].rstrip("/")
auth = (cfg["jira"]["email"], cfg["jira"]["api_token"])
url = f"{base}/rest/api/3/issue/{ticket_key}"

print(f"Fetching {ticket_key} from {url}...\n")

r = requests.get(url, auth=auth)
r.raise_for_status()
data = r.json()

# Pretty print the data
print(json.dumps(data, indent=2))
