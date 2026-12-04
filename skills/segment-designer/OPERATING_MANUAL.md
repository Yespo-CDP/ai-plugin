# Customer segment operating manual

## Read and discover

1. Discover installed MCP tools and their current schemas on the selected customer OAuth connection. Honor product and role restrictions. No local credential, publisher proxy, session descriptor, or custom HTTP authentication belongs in this workflow.
2. Resolve saved segment names and `GROUP` choices through `list_groups(query={"search":"name"})`; require an unambiguous ID. Never use `list_groups` to resolve event types or event-parameter values. Read rules with `get_segment(segment_id="ID", include_schema=true)`. A static segment has explicit membership, not dynamic rules. Saved audience previews use `get_segment_contacts`; static membership uses `get_group_contacts`. Follow each discovered pagination schema. Do not silently add an active-contact filter to an unsaved count.
3. Discover capabilities using `list_segment_definition_facets(segment_id?)`, then `list_segment_definitions(segment_id?, query?, id?, category_type?, group_type?, group?, condition_type?, type?, include_details?)`. The `get_segment_definition` alias may be available. Compact results omit explicitly unsupported operators and support reasoning. The signed raw SDK catalog retains their metadata; never use an operator marked `isSupported: false` or edit the flag. Resolve definition IDs, supported operators, static options, entity references and feature gates from live definitions and authorized lookups, never examples. Scalar event-parameter literals follow the rule below.
4. Explain include/exclude branches, AND/OR between and inside cards, whole-card negation, nested conditions, event dates and counts. Mention unresolved definitions and unsupported comparisons explicitly.

## Prepare the dynamic rules

Read live definitions scoped to the saved segment being edited. Identify the business meaning, operator, value, time mode, Boolean grouping and final formula of each requested condition. Compare the complete UI-mode schema against the saved rules so unrelated cards and exclusions survive. Use the selected server’s `count_segment_contacts`, `create_dynamic_segment` or `update_dynamic_segment` as appropriate. The server runs the SDK validation and returns the formula. Re-read after any mutation. Stop on a lossy conversion, denial or an unresolved outcome.

The SDK supports include/exclude cards with AND/OR and negation, field conditions, custom events, ecommerce events, activity/widget activity, push/token, customer-data, lifecycle and predicted conditions when live definitions and feature gates permit them. See the SDK reference for full intents and atomic operations.

A rolling 90-day window uses the offered relative period operator (for example `{kind:"relative", operator:"LAST_DAYS", value:90}`), never a fixed calendar cutoff. Verify that this operator is offered by the selected date definition and that the account/event retention period permits 90 days. Some families have stricter available periods; do not silently shorten the requested window. Event identity, first/last date mode, occurrence/count and optional event parameters must be resolved together.

For request-backed scalar `EVENT_PARAMS.*` and `SC_EVENT_PARAMS.*` autocomplete conditions, use the exact literal supplied by the user or observed in live data and omit `label`; the SDK derives the display label. A user-supplied literal does not require an autocomplete lookup or proof that matching events exist; a completed count may be zero. Do not search saved segments to validate these literals. If the literal is unspecified or ambiguous, clarify it rather than guess. For entity references, including groups and activity messages, still resolve both the exact value and its label through an authorized lookup.

For channel behavior, use the offered activity event plus its exact media/channel criterion, or the appropriate push/token application and subscription field. An activity event alone does not imply email. Presence of an address or token does not imply consent, deliverability, or subscription; explain which property the condition actually tests. Activity requires an offered non-system criterion.

Scalar comparisons (equals, greater/less, ranges, occurrence count/rate, date-relative predicates) are limited to the chosen definition's operators. The SDK does **not** expose arbitrary SQL, field-to-field comparisons, comparing two event counts, ratios across aggregates, arbitrary nested Boolean expression builders, or event-sequence joins. Do not approximate “purchases greater than refunds” by two independent thresholds or rewrite an imported custom formula into a lossy card formula. State the precise unsupported predicate and ask for an acceptable supported alternative only if needed.

## Host operations and verification

Use one selected account. Treat denied or missing operations as unavailable.

- **Create.** Resolve the requested name and identify any prior partial creation before writing. Call `create_dynamic_segment(name, schema, description?, tags?)` with the complete validated UI-mode rules. Retain the ID. Read back the stored schema and compare its verified formula with the intended audience.
- **Update.** Read the complete selected segment again before the write. If the rules changed, reconcile them and rebuild the edit. Call `update_dynamic_segment(segment_id, schema)` on the same ID. Verify its receipt and read back the complete saved schema, including untouched rules.
- **Unsaved count.** Call `count_segment_contacts(schema)` with the requested rule set and no extra active filter. Accept a completed, nonnegative integer totalCount and retain mediaChannels. Denied, pending, incomplete or timed-out calculations remain unavailable. Do not automatically repeat an unknown calculation.
- **Saved audience freshness:** Saving changed conditions does not establish that the saved audience has been recalculated. The native editor requires **Recalculate** before comparing its saved count with the new rules. Report rule read-back and audience freshness separately; an unsaved schema count is not proof that saved membership refreshed. If the selected MCP exposes no recalculation operation, identify the native Recalculate step rather than inventing an endpoint or reporting a stale count as a failed save.
- **Uncertain writes:** Respect `commitStatus`, `retrySafe`, and returned IDs. Reconcile live state before any retry; retrieved readback alone does not establish that an uncertain update committed. Report what is and is not confirmed.

Static membership mutations are outside this local dynamic SDK flow. Do not infer membership changes from a request to inspect or count an audience.
