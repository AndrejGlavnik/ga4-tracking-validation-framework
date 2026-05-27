# GA4 Tracking QA Report

## Summary

- Rows checked: 10
- Findings: 8
- Critical/high findings: 6

## Findings

### HIGH - add_to_cart_item_id_missing

- Issue: add_to_cart events are missing required field item_id.
- Rows: 4
- Recommended next action: Pass item_id with the add_to_cart event before ecommerce reporting is used.

### HIGH - duplicate_event_id

- Issue: Duplicate event_id values were found.
- Rows: 5, 10
- Recommended next action: Check whether duplicate events are being sent or exported more than once.

### HIGH - invalid_conversion_flag

- Issue: Some conversion flags are applied to non-approved conversion events.
- Rows: 7
- Recommended next action: Confirm conversion definitions with business owners and update GA4 configuration.

### HIGH - missing_page_type

- Issue: Some events are missing page_type values.
- Rows: 8
- Recommended next action: Align page_type values with the agreed page taxonomy before dashboard filtering.

### HIGH - purchase_value_missing

- Issue: purchase events are missing required field value.
- Rows: 5
- Recommended next action: Pass value with the purchase event before ecommerce reporting is used.

### HIGH - unapproved_event_name

- Issue: Some events are not in the approved GA4 event list.
- Rows: 7, 9
- Recommended next action: Fix event names in the tracking implementation or update the approved taxonomy.

### MEDIUM - campaign_taxonomy_mismatch

- Issue: Some utm_campaign values do not match the approved naming pattern.
- Rows: 5
- Recommended next action: Use the approved campaign convention, for example country_campaign_yyyy.

### MEDIUM - incomplete_utm_group

- Issue: Some rows have partial UTM/source attribution values.
- Rows: 7, 11
- Recommended next action: Populate source, medium and campaign together or classify the traffic as an agreed exception.

## Suggested Delivery Use

Attach this report to the tracking QA ticket, confirm ownership for each finding, and re-run validation after implementation fixes.
