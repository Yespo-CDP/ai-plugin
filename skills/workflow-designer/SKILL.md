---
name: workflow-designer
description: Inspect, create inactive drafts, and edit Yespo or eSputnik workflows through available authenticated MCP tools and the guarded remote Workflow SDK. Detect account capability restrictions before writing.
---

# Workflow designer

Use the selected Yespo or eSputnik connection. If the intended account is unclear, ask before calling any tool. Check the available tools, input schemas and account permissions before writing. If a required operation is missing or denied, stop and explain the limitation.

## Read and plan

1. Confirm the selected organization and request scope from current context. For edits, retain the first model page’s `workflowId`, `orgId`, `modelHash`, name, `tagNames`, `paused`, `startConfig` and `stopConfig`.
2. Use `get_workflow_export(workflow_id, view="model")` to read every graph page. For each `nextOffset`, repeat the same ID and view with `offset=nextOffset` and `expected_model_hash` set to the first page’s `modelHash`. Restart on a conflict. If a single node exceeds the inline limit, call `get_workflow_export(workflow_id, view="artifacts")` without pagination. Use its `modelHash` if no page was returned. If the hash differs from a page already read, restart. Retrieve the matching signed graph without account headers.
3. Consult the [workflow SDK methods](methods.md). For new designs confirm the trigger, audience, messages, delays, branch outcomes, re-entry and stop rules.
4. Resolve identifiers through `get_organisation_info` and other available account lookups. Clarify missing decisions, references and unknown parameter shapes. Keep incomplete drafts inactive and identify missing assets.

For a fully specified relative Timer edit, match the live node ID and branch. Check a connection with `sdk.findConnections({sourceId: knownSourceId, targetId: knownTargetId})` and its returned `id`; use `sourcePort.name` or `targetPort.name` only when a port check is needed. Returned connections have no `sourceId`/`targetId` fields, and raw `getSource()`/`getTarget()` return ports, not node IDs. Do not compare a port object with a string. Assert `waitTime === true`, `waitUntilDate === false`, and the expected existing duration/unit in code before changing only the requested fields with `sdk.updateShape`. Durations are positive integer strings; units are `Minutes`, `Hours`, `Days`, `Months`. Finish with `sdk.finish()`.

For a bounded existing edit, review the resolved parameters and structure in one combined approval. Refresh the graph after approval and apply only the approved change. For new workflows and broad rewrites, confirm any unresolved design decisions or changes in scope before saving. A fully specified, authorized request needs no second approval. Preserve unrelated intervening edits and positions. A fully specified relative Timer change follows the focused procedure above.

## Apply changes

For a new inactive copy, create or reconcile this task’s own paused shell as described below. Use an existing destination only when the user explicitly identifies it and approves replacing its entire graph and start and stop settings. A paused workflow can still contain work the user wants to keep. Read the source and distinct paused destination from the same account. Call `copy_workflow(source_workflow_id, source_model_hash, workflow_id, expected_model_hash)` with both fresh hashes. Verify the receipt and compare the destination graph and settings with the source. Check that the destination retained its ID, name, tags and paused status. Do not follow a successful copy with another update.

Before creating any shell, first check live workflow inventory for the intended identity and any earlier partial creation from this task. Create exactly one shell with `create_workflow(name=..., tags=...)`. Record its returned `workflowId` immediately. Export that shell, confirm `paused: true`, and retain its hash. For a copy, use the copy procedure above. For a new design, apply the planned SDK code via `update_workflow(workflow_id=..., expected_model_hash=..., code=...)`. Shell creation alone is not a completed workflow. Read back the same ID after updating.

For a generic edit, call `update_workflow` with the ID and hash from the export actually used to author the code. Send only one of `code` or `uploadSessionId`; this skill uses `code`. Do not pass helper-style `mode`, `createWorkflow`, camelCase `workflowId`, an idempotency key, revision, or other invented concurrency fields.

SDK code must preserve untouched graph, start/stop configuration, name, tags, and paused status. Use SDK mutations rather than hand-generating raw graph JSON. The remote service loads current state, executes and validates SDK code, and MCP checks the hash and verifies persistence. End code with `sdk.finish()`; local JavaScript syntax checks alone cannot establish SDK validity.

Creating/editing is separate from activation or sending. New shells are paused. Updating preserves the existing paused status, so editing an active workflow may immediately affect running behavior: disclose this consequence and require explicit authorization for an active-workflow edit. A request to create a draft does not authorize editing an active source. No activation or send operation is part of this skill. For a requested inactive copy, use only a discovered, documented copy/import capability that preserves source graph and configurations; otherwise report that copying is unavailable. Do not rebuild an unchanged source by hand.

## Verification and recovery

Claim a saved update only when `commitStatus: "committed"`, `updated: true` and `verification.verified: true` agree. Then export the same workflow and compare requested changes, graph nodes/connections by ID, references, start/stop configurations, metadata, and paused state. The returned `modelHash` should match the verified update result. If later state differs, report the discrepancy and reconcile; do not claim success from SDK execution alone.

Saved-definition verification (`verification.scope: "saved_definition"`) is separate from native save/deployment outcome. Inspect `saveOutcome` on create and update: `draft_only` can mean an invalid drawing was saved without replacing the deployed definition; `deployment_triggered` reports a native acknowledgement, not runtime execution. `runtimeVerified` remains false. Missing, lost, mismatched or contradictory native receipts leave the outcome unavailable even when graph readback confirms `updated: true`. Never infer validity or deployment from paused state, a matching graph, or `commitStatus: "committed"`; report the saved-definition and native outcome separately. Older responses without these fields provide no native-outcome evidence.

For timer edits, compare the full graph and configuration. For the graph comparison, disregard only these exact top-level additions
   when the field was absent in the original block and the block type is
   unchanged. Compare JSON values with their types.

   | Block | Default fields the editor may materialize |
   | --- | --- |
   | `esputnik.shape.Clock` with `waitTime: true` and `waitUntilDate: false` in both exports | `useContactsTimeZone: false`, `waitUntilType: "SPECIFIC_TIME"`, `hours: "10"`, `minutes: "00"`, `contactFieldId: ""`, `contextParameter: ""` |
   | `esputnik.shape.SendEmail` | `sendInTimeRange: false`, `recipient: ""`, `contactId: ""`, `languageParam: ""`, `jsonParam: ""` |

   The Clock fields configure date-based waits, which are off for a relative
   Timer. The SendEmail fields leave its sending-hours option off and add no
   recipient, language, or message data overrides. The editor can read legacy
   settings from `userData` when a top-level field is absent. If a same-name
   legacy entry exists in the original block, accept the addition only if
   every such entry has the same value and JSON type as the default. For
   Clock, also require that `cycle` is absent from `userData` before ignoring
   added `hours` or `minutes`, and that `resolveTimeZone` is absent before
   ignoring added `useContactsTimeZone`.
   Preserve any existing field, including explicit nulls. Compare every other
   graph field, including all other `userData` entries. If anything outside
   these allowances differs, report what changed and what was verified.


- `workflow_conflict`: re-read and reconcile the intended edit. Never merely replace the hash and replay old code.
- `commitStatus: "unknown"`, lost responses, or unavailable read-back: retain the known ID and inspect live graph/configuration before any further mutation. Never recreate a known shell. If create's outcome is unknown without an ID, inspect live inventory and reconcile the same name/tags/task identity before another create; ambiguous matches require clarification.
- `workflow_editor_at_capacity`: only when explicitly classified as no execution/save, wait the returned `error.retryAfterSeconds` and retry the same arguments and original hash. Do not generalize this to arbitrary errors.
- Other editor failures: inspect diagnostics; do not claim a save. A failure of update never proves an earlier create failed.

The product saves the graph and configuration separately. A concurrent edit can still land after the hash check. Report the actual saved/draft/blocked status, workflow identity, inactive/active status, and unresolved prerequisites concisely.
