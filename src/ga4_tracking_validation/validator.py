from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any

import pandas as pd
import yaml


@dataclass(frozen=True)
class Finding:
    severity: str
    code: str
    message: str
    rows: list[int]
    recommendation: str


def load_rules(path: str) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def _is_blank(value: Any) -> bool:
    if pd.isna(value):
        return True
    return str(value).strip() == ""


def _row_numbers(indexes: pd.Index) -> list[int]:
    return [int(index) + 2 for index in indexes]


def _as_bool(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.lower().isin({"true", "1", "yes", "y"})


def validate_events(events: pd.DataFrame, rules: dict[str, Any]) -> list[Finding]:
    findings: list[Finding] = []

    required_columns = rules.get("required_columns", [])
    missing_columns = [column for column in required_columns if column not in events.columns]
    if missing_columns:
        findings.append(
            Finding(
                severity="critical",
                code="missing_required_columns",
                message=f"Missing required columns: {', '.join(missing_columns)}",
                rows=[],
                recommendation="Update the export or mapping so the QA workflow can test the expected fields.",
            )
        )
        return findings

    blank_page_type = events["page_type"].apply(_is_blank)
    if blank_page_type.any():
        findings.append(
            Finding(
                severity="high",
                code="missing_page_type",
                message="Some events are missing page_type values.",
                rows=_row_numbers(events.index[blank_page_type]),
                recommendation="Align page_type values with the agreed page taxonomy before dashboard filtering.",
            )
        )

    allowed_page_types = set(rules.get("allowed_page_types", []))
    invalid_page_type = (~events["page_type"].isin(allowed_page_types)) & (~blank_page_type)
    if invalid_page_type.any():
        findings.append(
            Finding(
                severity="medium",
                code="invalid_page_type",
                message="Some page_type values are outside the approved taxonomy.",
                rows=_row_numbers(events.index[invalid_page_type]),
                recommendation="Map page types to approved values or document the exception.",
            )
        )

    approved_events = set(rules.get("approved_events", []))
    invalid_events = ~events["event_name"].isin(approved_events)
    if invalid_events.any():
        findings.append(
            Finding(
                severity="high",
                code="unapproved_event_name",
                message="Some events are not in the approved GA4 event list.",
                rows=_row_numbers(events.index[invalid_events]),
                recommendation="Fix event names in the tracking implementation or update the approved taxonomy.",
            )
        )

    conversion_events = set(rules.get("conversion_events", []))
    conversion_flagged = _as_bool(events["is_conversion"])
    invalid_conversion = conversion_flagged & (~events["event_name"].isin(conversion_events))
    if invalid_conversion.any():
        findings.append(
            Finding(
                severity="high",
                code="invalid_conversion_flag",
                message="Some conversion flags are applied to non-approved conversion events.",
                rows=_row_numbers(events.index[invalid_conversion]),
                recommendation="Confirm conversion definitions with business owners and update GA4 configuration.",
            )
        )

    ecommerce_rules = rules.get("ecommerce_events", {})
    for event_name, event_rules in ecommerce_rules.items():
        subset = events["event_name"] == event_name
        if not subset.any():
            continue
        for field in event_rules.get("required_fields", []):
            missing = subset & events[field].apply(_is_blank)
            if missing.any():
                findings.append(
                    Finding(
                        severity="high",
                        code=f"{event_name}_{field}_missing",
                        message=f"{event_name} events are missing required field {field}.",
                        rows=_row_numbers(events.index[missing]),
                        recommendation=f"Pass {field} with the {event_name} event before ecommerce reporting is used.",
                    )
                )

    utm_fields = ["session_source", "session_medium", "utm_campaign"]
    utm_present_count = events[utm_fields].apply(lambda row: sum(not _is_blank(value) for value in row), axis=1)
    incomplete_utm = (utm_present_count > 0) & (utm_present_count < len(utm_fields))
    if incomplete_utm.any():
        findings.append(
            Finding(
                severity="medium",
                code="incomplete_utm_group",
                message="Some rows have partial UTM/source attribution values.",
                rows=_row_numbers(events.index[incomplete_utm]),
                recommendation="Populate source, medium and campaign together or classify the traffic as an agreed exception.",
            )
        )

    campaign_pattern = rules.get("utm_campaign_pattern")
    if campaign_pattern:
        campaign_values = events["utm_campaign"].fillna("").astype(str)
        invalid_campaign = campaign_values.str.strip().ne("") & (~campaign_values.str.match(re.compile(campaign_pattern)))
        if invalid_campaign.any():
            findings.append(
                Finding(
                    severity="medium",
                    code="campaign_taxonomy_mismatch",
                    message="Some utm_campaign values do not match the approved naming pattern.",
                    rows=_row_numbers(events.index[invalid_campaign]),
                    recommendation="Use the approved campaign convention, for example country_campaign_yyyy.",
                )
            )

    duplicate_event_ids = events["event_id"].duplicated(keep=False) & events["event_id"].astype(str).str.strip().ne("")
    if duplicate_event_ids.any():
        findings.append(
            Finding(
                severity="high",
                code="duplicate_event_id",
                message="Duplicate event_id values were found.",
                rows=_row_numbers(events.index[duplicate_event_ids]),
                recommendation="Check whether duplicate events are being sent or exported more than once.",
            )
        )

    return findings


def render_markdown_report(events: pd.DataFrame, findings: list[Finding]) -> str:
    severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    ordered = sorted(findings, key=lambda finding: (severity_order.get(finding.severity, 99), finding.code))

    lines = [
        "# GA4 Tracking QA Report",
        "",
        "## Summary",
        "",
        f"- Rows checked: {len(events)}",
        f"- Findings: {len(findings)}",
        f"- Critical/high findings: {sum(1 for finding in findings if finding.severity in {'critical', 'high'})}",
        "",
    ]

    if not findings:
        lines.extend(["No QA findings were detected against the configured rules.", ""])
        return "\n".join(lines)

    lines.extend(["## Findings", ""])
    for finding in ordered:
        row_text = ", ".join(str(row) for row in finding.rows) if finding.rows else "not row-specific"
        lines.extend(
            [
                f"### {finding.severity.upper()} - {finding.code}",
                "",
                f"- Issue: {finding.message}",
                f"- Rows: {row_text}",
                f"- Recommended next action: {finding.recommendation}",
                "",
            ]
        )

    lines.extend(
        [
            "## Suggested Delivery Use",
            "",
            "Attach this report to the tracking QA ticket, confirm ownership for each finding, and re-run validation after implementation fixes.",
            "",
        ]
    )
    return "\n".join(lines)
