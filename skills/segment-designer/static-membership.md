# Static segment membership

For an explicitly requested new static list, first check whether the selected connection offers `create_static_segment`. If unavailable, explain the restriction and stop. Otherwise call `create_static_segment(name, description?, tags?)`. It creates an empty list or reuses the unique exact-name static segment. Check the `segmentId`, `type: STATIC`, `readback: retrieved` and `reused` before reporting the result. Add members only when the user requested them.

Read explicit members with `get_group_contacts(group_id, query={"startindex":1,"maxrows":500})`. Advance the one-based index by the number returned. Continue until the requested members are found or the list is exhausted. For full lists and proof of absence, cover every page. For addition-time order, use `orderByTs` and `asc`. Stop on an inconsistent empty page. `get_segment_contacts` gives an active-audience count or preview with its own offset pagination.

Before a membership write, verify `type: STATIC` on the exact segment. Resolve each requested person to one unique existing contact. Deduplicate and batch up to 500 IDs, using either `contactIds` or `externalCustomerIds` per payload. Call `attach_group_contacts(group_id, payload)` or `detach_group_contacts(group_id, payload)`. An empty detach removes every member and is allowed only for an explicit request to clear that exact group. If no identifiers resolve for a targeted change, stop without sending an empty batch.

Read the group membership back to verify the affected identifiers for each batch, or the complete empty group after a clear. On partial or uncertain outcomes, reconcile current membership before retrying and report any unresolved identifiers.
