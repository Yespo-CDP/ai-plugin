---
name: segment-designer
description: Inspect, count, create or change a Yespo/eSputnik dynamic audience using account-specific fields, event windows and exclusions.
---

# Segment Designer

Use one selected organization. For the active membership of a saved group, use `get_segment_contacts` with its saved ID. Use `count_segment_contacts` only for unsaved rules or an explicitly requested estimate. If a stored aggregate cannot be converted, read `get_segment_schema` to explain it, resolve the labels and report any uncertainty. An edit requires a lossless conversion. For explicitly requested static membership work see [static membership](static-membership.md). Use [the operating manual](OPERATING_MANUAL.md) for rule resolution and recovery.

For a saved segment call `get_segment` with its ID. Its default includes the complete editable UI schema and formula for a dynamic segment. Pass `include_schema` as false for metadata only. Read again when resuming an edit. Static segments have their own membership tools.

Use `list_segment_definitions` with the segment ID when editing. Narrow by the desired category, field or event. Inspect detailed definitions and supported operators before building a condition. Keep existing include, exclude and parameter groups and every unrelated condition. Supply complete UI-mode JSON in `schema`. Respect the account timezone. Resolve any ambiguous audience rule with the user.

Use `count_segment_contacts` to estimate without saving. Use `create_dynamic_segment` for a named new segment and `update_dynamic_segment` to replace the rules on the selected ID. Confirm the returned formula and verified receipt and re-read the saved schema. An unsupported stored aggregate rule needs a lossless editor conversion. Leave the segment intact when the model cannot be hydrated. For an ambiguous create, search by name before another write.
