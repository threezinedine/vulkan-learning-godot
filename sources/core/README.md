# sources/core/ — Vulkan simulation core

Pure GDScript, no Nodes, no scenes. Deterministic and step-based.

| Folder | Contains | Rule |
|---|---|---|
| `data/` | State objects (HostDevice, Queue, StageData, WorkItem, Action…) | Variables only. No functions besides `_init`. Extends `RefCounted`. Objects refer to each other by `id`. |
| `process/` | Systems, action handlers, stage processors, selectors, rules | Functions only. No member variables, no `randi()`, no `Time`. |
| `util/` | Shared helpers: deep copy / encode, id allocator, deterministic RNG | Generic, works on any data object. |

Other layers:
- `res://sources/game/` — the bridge Node (`SimulationRunner`, the controller) and the view Nodes. Only this layer touches the scene tree.
- `res://tests/unit/core/` — GUT tests for the core.

Design diagram: `res://docs/core_class_diagram.html`.
