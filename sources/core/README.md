# sources/core/ — Vulkan simulation core

Pure GDScript, no Nodes, no scenes. Deterministic and step-based.

## Building a world

| File | Role |
|---|---|
| `simulator.gd` | `Simulator`: holds every object by `id` (`add`, `remove`, `get_object`, `find_all`). Removed ids are never reused. |
| `hardware_builder.gd` | `HardwareBuilder`: a `with_*` chain that builds the host and GPUs (queue families, memory heaps). `default_hardware()` gives a ready-made one. |
| `software_builder.gd` | `SoftwareBuilder.new(hardware, gpu)`: creates the logical device and opens its queues. Then `get_queue`, `create_texture`, `allocate_memory`, `free_memory`, `destroy_texture`, `create_graphics_pipeline`, `create_command_pool`. |
| `pipeline_builder.gd` | `PipelineBuilder`: sets up each pipeline station in a chain; `build(device)` creates the pipeline. Stations end up in conveyor order whatever the call order. |

## Folders

| Folder | Contains | Rule |
|---|---|---|
| `data/` | State objects: `device/` (HostDevice, PhysicalDevice, LogicalDevice, `memory/`, `queue_family/`, `queue/`), `resource/` (GpuTexture), `pipeline/stage/` (the stations), `command/` (Command → ClearCommand, DrawCommand) | Variables only. No functions besides `_init`. Extends `RefCounted`. Objects refer to each other by `id`. |
| `pipeline/` | GraphicsPipeline, with `step(command_buffer)` (empty for now) | Objects with behavior, so they live outside `data/`. |
| `command/` | CommandPool (made by the device, hands out buffers) and CommandBuffer (`clear`, `draw_vertices`, `reset`) | Objects with behavior, so they live outside `data/`. |
| `shader/` | GpuShader → VertexShader / FragmentShader, and ready-made presets | Set up once in the constructor and never changed; `run()` gives the same output for the same input. |
| `process/` | Systems, action handlers, stage processors (empty for now) | Functions only. No member variables, no `randi()`, no `Time`. |
| `util/` | Shared helpers (empty for now) | Generic, works on any data object. |

## Conventions

- **Variants are subclasses, not enum fields**, e.g. `GraphicsQueue extends Queue`. Each inheritance family has its own folder. Settings inside one object (topology, cull mode) stay enums.
- **Names that clash with Godot built-ins get a `Gpu` prefix**: `GpuTexture`, `GpuShader`.
- `tests/unit/core/test_data_conventions.gd` checks the `data/` rules automatically.

## Other layers

- `res://sources/game/`: the bridge Node (the controller, later) and view Nodes. Only this layer touches the scene tree.
- `res://tests/`: GUT tests for the core.

Design diagram: `res://docs/core_class_diagram.html`.
