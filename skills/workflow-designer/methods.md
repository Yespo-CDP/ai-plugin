# Workflow editor SDK methods

| Method | Use |
| --- | --- |
| findShapes, findConnections | Locate blocks and edges in the inspected workflow. Preserve native IDs. |
| getShapeParams, getShapeConfigurationState | Read parameters and the editor configuration before editing a shape. |
| selectShape, addShape | Select a parent then add the requested shape. The editor connects it to the selected parent. |
| updateShape | Update the selected existing shape by ID with its shape-specific parameters. Preserve the other task settings. |
| insertBetween, insertExistingBetween | Insert a new or detached block between an existing directly connected pair. |
| removeShape, bypassShape | Remove a block or remove a pass-through block while joining its path. Inspect branches before choosing. |
| connect | Join two existing shapes at the intended ports when they have no suitable connection. |
| getModel, validate, finish | Inspect the candidate, validate it and finish the remote edit. |
| setStartConfiguration, setStopConfiguration | Apply the relevant native start or stop configuration using the editor contract. |

Determine target IDs and ports from the saved graph. Custom and CustomCondition nodes derive their meaning from taskName and taskParams. Use the existing parameter shape for a focused timer edit. A workflow with several outgoing branches needs explicit output-port selection.

## Common edits

- For one email in a new draft, ensure `sdk.findShapes()` contains only the existing Start and `sdk.findConnections()` is empty. Select Start with `sdk.selectShape(startId)`, add `sdk.addShape(ShapeType.SEND_EMAIL, {messageId: String(messageId)})` with a resolved ID, then `sdk.addShape(ShapeType.END)`. Capture the returned IDs. Terminate each new branch in End.
- For a relative delay before the email, insert `ShapeType.CLOCK` with `waitTime: true`, `waitUntilDate: false`, a string `duration` and a `durationItem` such as `Hours`. For an approved timer change, check `sdk.getShapeParams(id)` against the original before calling `sdk.updateShape(id, {duration: "2", durationItem: "Hours"})` for a two-hour wait.
- Leave a manual start alone. For an approved one-time event start without filters, pass `{trigger: "BY_EVENT", configurationEnabled: true, avoidRun: false, eventTypeTrigger: {eventTypeId, eventTypeName, uniqueType: "ONE_TIME", timeValue: 1, timeUnit: "HOURS", parameters: []}}` to `sdk.setStartConfiguration` with the actual event ID and name. Confirm the re-entry settings. For a stop change, convert the approved record with `WorkflowStopConfigurationAdapter.fromRecord` before `sdk.setStopConfiguration`. Verify both configurations separately from the graph.
- Use only the remote SDK, without imports or external requests. End every mutation with `sdk.finish()`.
