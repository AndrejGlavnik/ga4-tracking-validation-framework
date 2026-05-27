from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ga4_tracking_validation import load_rules, validate_events


def test_validator_flags_tracking_quality_issues():
    events = pd.read_csv(ROOT / "data" / "ga4_events.csv")
    rules = load_rules(str(ROOT / "config" / "validation_rules.yml"))

    codes = {finding.code for finding in validate_events(events, rules)}

    assert "unapproved_event_name" in codes
    assert "purchase_value_missing" in codes
    assert "duplicate_event_id" in codes
    assert "campaign_taxonomy_mismatch" in codes
