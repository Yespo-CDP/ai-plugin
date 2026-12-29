---
name: segment-designer
description: Inspect, count, create or change a Yespo/eSputnik dynamic audience using account-specific fields, event windows and exclusions.
---

# Segment Designer

If the intended account is unclear, ask before calling any tool. Resolve a saved name with `list_groups` and confirm a unique exact match. Clarify ambiguous targets or rules. Write only when the user requested that change and the account permits it.

## Choose the read

- **Saved active count.** Call `get_segment_contacts` with `include_contacts=false`. After a rule change, report that membership may need recalculation. Fetch contacts only on request, advancing `offset` by `pagination.returned` while `hasMore` is true. Stop on zero progress.
- **Explicit group membership.** When requested and permitted, use `get_group_contacts`. Start at `query.startindex=1` and set `query.maxrows` (1–500) to the requested page size. For a complete list or proof of absence, check every page. Advance `startindex` by the number returned until an empty page. If a page repeats or a read fails, stop and report incomplete results. An active preview cannot prove absence from an explicit group.
- **Rules estimate.** Use `count_segment_contacts` for unsaved rules or a requested estimate. Apply only the specified filters, including active status only if requested. Check the returned formula against the request. Label the population and retain `mediaChannels`. Accept a nonnegative integer `totalCount`, including zero, on success with status omitted or `COMPLETED`. Report failed, incomplete or invalid counts as unknown. Do not retry uncertain calculations automatically.
- **Explanation or verification.** Read `get_segment_schema` by ID. Preserve omitted or null relations and stored operator details. For metadata alone use `get_segment` with `include_schema=false`.
- **Editing.** Read `get_segment` without `include_schema`. Require type `DYNAMIC`, editable `schema`, `formula` and `schemaRevision` from that same read. Read again when resuming. Never edit from stored rules. Leave read-only or lossy conversions unchanged.

## Match the audience before estimating or saving

Narrow `list_segment_definitions` to the relevant fields or events. Include the segment ID when editing. Resolve IDs with `include_details=true` and inspect supported operators and options with `raw=true`. Use the complete editor model in `schema` with filter cards inside `include.segments` or `exclude.segments`. Preserve AND/OR at each level, negation, parameters, exclusions and unrelated rules. Stop if exact matching is unsupported. For example, `CONTAINS` can broaden an exact domain match.

- Start custom event aggregates with `EVENT_TYPE_ID`, messaging activity with `ACTIVITY_EVENT_ID` and commerce with `SC_EVENT_NAME`. Place any event dates immediately after that selector. Resolve workflow and message type filters against `ACTIVITY_WORKFLOW_ID` and `ACTIVITY_MESSAGE_TYPE`. `ACTIVITY_STRATEGY_GROUPID` has a different scope.
- Keep channel, event identity, first/last mode, criteria, occurrence threshold and period together. Preserve absent constraints. Use `LAST_{unit}` for the last N units. For two offsets distinguish a rolling interval (`LAST_{unit}_RANGE`) from calendar buckets (`{unit}_AGO_RANGE`) in the account time zone. Never freeze or shorten a relative window.
- Use exact supplied or observed event parameter literals. For single-value autocomplete use the literal as its label. For `ONE_OF` or `CONTAINS_ONE_OF` use an array even for one value and encode matching selections as a JSON string in `label`.
- For `GROUP`, look up each ID and name in the connected account. Use one ID for `EQUALS` or `DOES_NOT_EQUAL` and an array for `ONE_OF`. Encode a selection array in `label` even for one ID. An `EQUALS` condition for group 42 named VIP uses `{"value":"42","label":"[{\"value\":\"42\",\"label\":\"VIP\"}]"}`. Preserve exact IDs in both places. Use decimal strings above 9007199254740991. Stop if the ID was rounded. For activity messages, callouts and instant messages, encode the same selection array with the actual channel in each `selectedOption`.
- Convert each new hour-only `TIME` value to UTC once using today's date in the account time zone. Keep `label` local. For example, 09:00–11:00 in Tokyo gives `[0,1]` in `value`. Use `DD/MM/YYYY` for dates and `DD/MM/YYYY HH:mm` for date-times. Convert standard `DATETIME` and both comma-separated `DATE_TIME_RANGE` endpoints to UTC once. Keep custom field date-times local and leave existing values unchanged.

## Save and verify

Before `create_dynamic_segment`, check the exact name for previous attempts. Reuse an ID only for a matching request and rules. Stop on collisions. For `update_dynamic_segment` pass the complete edited schema and its original `schemaRevision` as `expected_schema_revision`.

Check `segmentId`, `commitStatus=committed`, `verified=true`, formula and warnings. Read the saved rules on that ID. Report any mismatch with the requested audience or untouched rules even if verification passed.

On conflict or uncertainty, reconcile by ID or, for a lost create ID, by exact name. If already applied, report the observed state and stop. Respect `retrySafe=false`. For a fresh edit preserve concurrent changes, resolve overlaps with the user and rebuild only the requested change on the latest editable schema and revision.
