# GA4 Tracking QA Checklist

Use this checklist before dashboards, conversion reports or stakeholder readouts depend on GA4 event data.

## Tracking Plan

- Confirm the approved event list.
- Confirm which events count as conversions.
- Confirm page type taxonomy.
- Confirm ecommerce events and required parameters.
- Confirm UTM naming rules with media and agency owners.

## Implementation Review

- Check that event names match the approved taxonomy exactly.
- Check ecommerce events for `item_id`, `value` and `currency` where required.
- Check that conversion flags do not include non-approved conversion events.
- Check that UTM source, medium and campaign values are populated as a group.
- Check duplicate event IDs before creating QA tickets.

## Reporting Readiness

- Document known exceptions before dashboard sign-off.
- Separate tracking defects from dashboard calculation defects.
- Add the QA report to the delivery ticket or handover document.
- Re-run validation after developer or agency fixes.
