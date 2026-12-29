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

Determine target IDs and ports from the saved graph. Custom and CustomCondition nodes derive their meaning from taskName and taskParams. A workflow with several outgoing branches needs explicit output-port selection.

Use the remote SDK without imports, DOM, filesystem or network access. End mutations with `sdk.finish()`.

## New drafts

For a single email, verify that `sdk.findShapes()` contains only Start and `sdk.findConnections()` is empty. Select Start with `sdk.selectShape(startId)`. Add `sdk.addShape(ShapeType.SEND_EMAIL, {messageId: String(messageId)})` with a resolved ID, then `sdk.addShape(ShapeType.END)`. Retain the returned IDs. Terminate each new branch in End.

Leave manual starts alone unless asked. For an approved one-time event start without filters, resolve the event and confirm re-entry before passing `{trigger: "BY_EVENT", configurationEnabled: true, avoidRun: false, eventTypeTrigger: {eventTypeId, eventTypeName, uniqueType: "ONE_TIME", timeValue: 1, timeUnit: "HOURS", parameters: []}}` to `sdk.setStartConfiguration`. Convert an approved stop record with `WorkflowStopConfigurationAdapter.fromRecord` before `sdk.setStopConfiguration`. Verify both settings separately from the graph.

## Relative timer edits

Identify one timer by its live ID and branch. In SDK code check `sdk.findShapes(ShapeType.CLOCK)` and the edge `id` returned by `sdk.findConnections({sourceId, targetId})`. Check ports by `sourcePort.name` or `targetPort.name` when needed. Node IDs are filters. Returned edges omit those properties.

Require `waitTime === true`, `waitUntilDate === false` and the expected old duration and unit in `sdk.getShapeParams(id)`. Stop on mismatch. Use `sdk.updateShape(id, patch)` only for the requested fields. `duration` is a positive integer string and `durationItem` is `Minutes`, `Hours`, `Days` or `Months`. Verify the saved value and unit in both the timer properties and the corresponding serialized `userData` entry. Report the verified change with units.

In the full graph comparison, allow only these extra top-level defaults on unchanged block types, and only where the field was absent. Preserve existing fields, including explicit nulls. Compare JSON types as well as values.

| Block | Allowed additions |
| --- | --- |
| `ShapeType.CLOCK` with both relative-wait flags unchanged as above in both exports | `useContactsTimeZone: false`, `waitUntilType: "SPECIFIC_TIME"`, `hours: "10"`, `minutes: "00"`, `contactFieldId: ""`, `contextParameter: ""` |
| `ShapeType.SEND_EMAIL` | `sendInTimeRange: false`, `recipient: ""`, `contactId: ""`, `languageParam: ""`, `jsonParam: ""` |

Every same-name entry in the original `userData` must also match the default and its type. For a timer, allow added `hours` or `minutes` only if `cycle` was absent from `userData`, and added `useContactsTimeZone` only if `resolveTimeZone` was absent. Compare all remaining graph fields and `userData` entries. Report any other change before considering another write.
