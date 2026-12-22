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

The Start block already exists. Capture new shape IDs from SDK return values; locate existing ones from the actual graph or `sdk.findShapes`. Terminate each new path in End. Use `ShapeType` enum members. No imports, DOM, filesystem, timers, or network calls in SDK code. Use the editor’s supported start configuration schema. Ask for the missing trigger details if the schema cannot be established from the available tools or a matching workflow. Convert stop records through `WorkflowStopConfigurationAdapter.fromRecord` before `sdk.setStopConfiguration`. Do not clear configurations unless requested. End every mutating script with `sdk.finish()`.
