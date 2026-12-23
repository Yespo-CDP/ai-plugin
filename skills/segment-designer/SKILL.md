---
name: segment-designer
description: Inspect saved Yespo or eSputnik segments, count active members, estimate audiences, and create or edit dynamic rules.
---

# Segment Designer

Use the selected Yespo or eSputnik connection. If the intended account is unclear, ask before calling any tool. Check available operations and their inputs. Resolve a saved name or group reference with `list_groups(query={"search":"name"})` and confirm a unique ID. Clarify ambiguous rules or targets. Respect missing tools, permissions and feature limits. A segment write requires a request for that change. Inspection, counting or onboarding alone gives no such authority.

## Choose the right read

- **Saved membership.** Call `get_segment_contacts(segment_id, include_contacts=false)` for the active count. Only when requested, fetch contacts in pages of up to 100. Advance `offset` by `pagination.returned` while `hasMore` is true. Stop on zero progress. After editing rules, the saved count may still need **Recalculate** in the editor. Report freshness separately. For the complete list of explicit group members, use `get_group_contacts` and follow its pagination. An active-only preview cannot establish absence.
- **Stored rules.** Use `get_segment_schema(segment_id)` to explain or return saved rules. Preserve missing or null relations separately from an explicit AND. The editor fills in defaults and can omit stored operator details. Date fields may include extra `normalizedValue` annotations. Explain inclusion, exclusions, negation, parameters and time windows. Return the schema only on request. Analyze supplied JSON as given.
- **Editing.** Use `get_segment(segment_id)` without `include_schema`. For metadata alone pass `include_schema=false`. Never edit from stored rules, even if a revision is present. If conversion is unsupported, explain the limitation and leave the segment unchanged. Stop on denied access.
- **Estimate.** Only for unsaved rules or a requested estimate, use `count_segment_contacts(schema)` without adding an active filter or saving a segment. Preserve `mediaChannels` and the formula. Accept a nonnegative integer `totalCount`, including zero, on success with no status or status `COMPLETED`. On error, denial, timeout, pending or invalid results report the count as unknown. Do not retry an uncertain calculation automatically.

## Build the editor model

Use `list_segment_definitions` with the saved segment ID when editing. Narrow the search with `list_segment_definition_facets`. Resolve exact IDs with `list_segment_definitions(id=[...], include_details=true)` and report unresolved IDs. Inspect the selected definitions with `raw=true` for operator types, autocomplete controls and options. Skip unsupported operators. Resolve IDs in this account. Never approximate unsupported conditions, comparisons between aggregates or a custom formula that cannot round-trip.

Supply the complete UI model in `schema`. Put filter cards inside `include.segments` or `exclude.segments`. Never place a filter directly on a branch. Omit storage-only `originOperator` and `aggregate.rule`. For custom profile fields use a null `columnId`, the definition's type and its numeric `profileInputId`.

For the exact domain `example.com`, use the following model only when the live catalog offers `EMAIL_DOMAIN` with `EQUALS`. An email field supporting `ENDS_WITH` can instead match the suffix `@example.com`. If neither operation is supported, stop. `CONTAINS` would also include `a@example.com.ua`.

`{"include":{"relation":"AND","segments":[{"filter":{"relation":"AND","negation":false,"conditions":[{"column":{"columnId":"EMAIL_DOMAIN","type":"EMAIL_DOMAIN","profileInputId":null},"operator":"EQUALS","value":"example.com","negation":false,"isValid":true}]}}]},"exclude":{"relation":"AND","segments":[]},"parameters":[]}`

- Preserve AND/OR between cards and within filters, whole-card negation, nested conditions, exclusions and parameters.
- Verify the account time zone. Use `DD/MM/YYYY` for dates. Convert new standard DATETIME values to UTC once in `DD/MM/YYYY HH:mm` format. Join the two DATE_TIME_RANGE endpoints with a comma. Keep custom field date-times local and leave existing values unchanged.
- For a new hour-only `TIME` condition, convert each local hour using today’s date in the account time zone. Store UTC hours in `value` and keep `label` local. In Tokyo, `9:00 - 11:00` maps to `[0,1]`. Preserve existing hours on unrelated edits.
- Keep event identity, first/last mode, period, occurrences and criteria together. For a custom event, put these conditions in `{"aggregate":{"collection":"EVENTS","negation":false,"conditions":[…]}}` within a filter. Use the offered relative operator for rolling periods, such as `LAST_DAYS` with value `"90"`. Check feature support and retention. Never silently shorten a window. For email activity include the email channel criterion. An address or token alone does not establish consent.
- For request-backed scalar autocomplete on `EVENT_PARAMS.*` or `SC_EVENT_PARAMS.*`, use the exact supplied or observed literal. Set `label` to that text for a single value. For `ONE_OF` or `CONTAINS_ONE_OF`, send `value` as an array even for a single item and `label` as a JSON string encoding the corresponding selections, such as `[{"value":"x","label":"x"}]`. Clarify a missing literal. Do not search groups to validate it.
- Resolve entity IDs and names through authorized lookups. Preserve group IDs exactly, including their string or integer type. Use decimal strings for IDs above `9007199254740991` in both the rule and its selection label. If only a rounded number is available, stop and request the exact ID.
- For `GROUP` and activity messages, encode `label` as a JSON string containing an array of matching selections even for one ID. Each entry has `value` and `label`. Message, callout and instant message selections also require the actual channel in `selectedOption`, for example `[{"value":"77","label":"News","selectedOption":"EMAIL"}]`. Preserve existing labels.

## Save and verify

- **Create.** Check the exact name for previous attempts. Resolve collisions before calling `create_dynamic_segment(name, schema, description?, tags?)` once. Keep the returned ID. Do not reuse a same-name segment with different rules.
- **Edit.** Read the selected ID afresh with `get_segment(segment_id)`. Require type `DYNAMIC`, editable `schema`, `formula` and `schemaRevision` from that same read. If missing or read-only, stop. Apply only the requested change. Send the complete edited model to `update_dynamic_segment(segment_id, schema, expected_schema_revision=schemaRevision)`. Never drop the revision. On conflict read again, reconcile concurrent changes and rebuild the edit. Confirm any changed scope with the user.
- **Verify.** Check the intended ID, `commitStatus=committed`, `verified=true`, returned formula and warnings. Read that ID again and compare the requested and untouched rules. If the result is uncertain, reconcile by ID or exact name before any retry. Respect `retrySafe=false`. A retrieved record alone cannot prove the write succeeded.
