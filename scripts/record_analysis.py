#!/usr/bin/env python3

import argparse
import csv
import json
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "pif_month1_config.json"
TSV_LOG = ROOT / "logs" / "analysis_log.tsv"
MD_LOG = ROOT / "docs" / "ANALYSIS_LOG.md"

parser = argparse.ArgumentParser(
    description="Record a reproducible PIF research analysis step."
)
parser.add_argument("--step", required=True)
parser.add_argument("--status", required=True)
parser.add_argument("--details", required=True)
args = parser.parse_args()

with CONFIG.open() as f:
    config = json.load(f)

timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")

record = {
    "timestamp_utc": timestamp,
    "step": args.step,
    "status": args.status,
    "details": args.details,
    "python": sys.version.split()[0],
    "platform": platform.platform()
}

TSV_LOG.parent.mkdir(parents=True, exist_ok=True)
MD_LOG.parent.mkdir(parents=True, exist_ok=True)

new_file = not TSV_LOG.exists()

with TSV_LOG.open("a", newline="") as f:
    writer = csv.DictWriter(
        f, fieldnames=record.keys(), delimiter="\t"
    )
    if new_file:
        writer.writeheader()
    writer.writerow(record)

if not MD_LOG.exists():
    MD_LOG.write_text(
        "# PIF Month 1 — Analysis Log\n\n"
        "Chronological record of research procedures and decisions.\n\n"
    )

with MD_LOG.open("a") as f:
    f.write(f"## {args.step}\n\n")
    f.write(f"- **Date (UTC):** {timestamp}\n")
    f.write(f"- **Status:** {args.status}\n")
    f.write(f"- **Details:** {args.details}\n")
    f.write(f"- **Python:** {record['python']}\n\n")

print("Analysis step recorded successfully.")
print("TSV:", TSV_LOG)
print("Markdown:", MD_LOG)
