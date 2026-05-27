#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ga4_tracking_validation import load_rules, render_markdown_report, validate_events


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate GA4 tracking export data.")
    parser.add_argument("--input", required=True, help="CSV export with GA4-style events.")
    parser.add_argument("--rules", required=True, help="YAML validation rule file.")
    parser.add_argument("--out", required=True, help="Markdown report output path.")
    args = parser.parse_args()

    events = pd.read_csv(args.input)
    rules = load_rules(args.rules)
    findings = validate_events(events, rules)
    report = render_markdown_report(events, findings)

    output_path = Path(args.out)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    print(f"Wrote {output_path} with {len(findings)} finding(s).")


if __name__ == "__main__":
    main()
