#!/usr/bin/env python3
import json, sys
from pathlib import Path
if len(sys.argv) != 2: raise SystemExit("Usage: triage-events.py FILE.jsonl")
for line in Path(sys.argv[1]).read_text().splitlines():
    event = json.loads(line)
    if event.get("priority") in {"CRITICAL","ERROR","ALERT","EMERGENCY"}:
        print(f"REVIEW [{event['priority']}] {event.get('namespace')} {event.get('rule')} (synthetic={event.get('test',False)})")
