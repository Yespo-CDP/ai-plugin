---
name: workflow-designer
description: Inspect, create, clone or edit Yespo/eSputnik workflows, their block connections, timers and start or stop rules.
---

# Workflow Designer

If the intended account is unclear, ask before calling any tool. Check available operations and permissions. Stop if a required operation is missing or denied. This procedure edits saved definitions. It does not activate workflows or send messages.

## Read and plan

Resolve a name to a unique exact match with `list_workflows`. For inventory searches start `query.startindex` at 1 and advance by the number returned until an empty page. Stop on repeated IDs, incomplete results or ambiguity.

Read every page of `get_workflow_export` with `view="model"`. Keep `orgId`, `workflowId`, `modelHash`, name, tags, paused state, start and stop configurations and the full graph. Pass `offset=nextOffset` and the first `modelHash` as `expected_model_hash` on subsequent pages. Restart on a revision change.

If one item exceeds the inline limit, request `view="artifacts"` without pagination arguments. Check account, ID and hash against any pages already read. Use the signed graph download without account headers and verify `bytes` and `sha256`. Do not edit from an incomplete or inconsistent read.

Resolve message, event, group and field IDs with `get_organisation_info`. For a bounded edit review the structure and parameters together once. A fully specified, authorized relative timer change needs no separate design question.

For new designs or broad changes, resolve triggers, audiences, messages, delays, branches, re-entry and stop rules before the first write unless the host explicitly requires saving an approved paused skeleton first. In that case, resolve all remaining choices and obtain final approval before the final configured save. Keep incomplete drafts paused.

Require a known boolean `paused` before editing. For `paused=false` explain the impact on live runs and require explicit authorization for that active edit. A draft request never authorizes editing its active source. After approval, refresh the export. Preserve intervening changes and seek approval again only if the scope changes. Respect required tool permissions.

## Apply the approved change

- **New draft.** Before creating a shell or recovering without an ID, check the full inventory for an earlier attempt by exact name, tags and task identity. Stop on uncertain ownership. Only for a new request with no match, call `create_workflow` once. Retain `workflowId` immediately. Check `verified=true` and `verification.verified=true` and confirm identity and `paused=true` in the export. A shell alone is unfinished. Resume only on its ID.
- **Copy.** Read the source and distinct paused destination in the same account. Only this task's unchanged Start-only shell can be overwritten without separate replacement approval. For any other destination require the user to identify it and explicitly approve replacing its entire graph and start and stop settings. Call `copy_workflow` with both IDs, `source_model_hash` and destination `expected_model_hash`. An unchanged copy needs no further update.
- **Build or edit.** Follow the [workflow SDK methods and timer checks](methods.md). Send `update_workflow` the `workflow_id`, inspected `modelHash` as `expected_model_hash` and focused JavaScript in `code`. Preserve unrelated blocks, positions, connections, references and settings.

## Verify and recover

For updates and copies require `commitStatus=committed`, `updated=true` and `verification.verified=true`. Read the full destination again. Check its ID and hash against the receipt. Compare nodes and edges by unique ID, configurations, name, tags and paused state against the intended change. A copy must match the source graph and configurations while keeping the destination's identity and paused state. Report discrepancies even after a verified save.

Report the ID, paused state, warnings and `saveOutcome` separately for each save, including shell creation. `draft_only` may mean an invalid draft, `saved_without_deployment` records a save without deployment and `deployment_triggered` acknowledges a deployment request. None proves execution. Report a missing or contradictory outcome as unknown.

- Only for `workflow_editor_at_capacity` explicitly confirming no execution or save, wait `error.retryAfterSeconds` and retry the original arguments including the hash.
- On conflict, lost response or uncertain result, inspect live state before any further mutation. If already applied, stop. For a changed workflow, reconcile against the fresh graph and rebuild the edit. Never replay old code with a new hash.
- Never recreate a known shell. After an uncertain create without an ID, reconcile inventory read-only. Even an empty result cannot rule out a late save. Do not automatically create again.
