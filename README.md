<div align="center">

# 🦉 Vulkan Learning

### *A little town where a factory draws your frame, one stamped ticket at a time*

[![Tests](https://github.com/threezinedine/vulkan-learning-godot/actions/workflows/tests.yml/badge.svg)](https://github.com/threezinedine/vulkan-learning-godot/actions/workflows/tests.yml)
![Godot 4.8](https://img.shields.io/badge/Godot-4.8-478cbf?logo=godotengine&logoColor=white)
![Status](https://img.shields.io/badge/status-early%20days-e0a458)

<img src="assets/environment/_preview/scene_office.png" alt="Principal Owl's office: the owl in his graduation cap beside his desk, Inspector Rooster at the door" width="760">

</div>

---

## The story

Vulkan is famous for asking you to say *everything*. Which device, which
queue, which memory, which shader, in which order, and who waits for whom.
Read the spec and it feels like paperwork. Watch it happen and it starts to
feel like a town.

In this town, **Principal Owl** sits in his office writing orders for the next
picture. He cannot paint it himself. Across the street stands the **print
factory**, run by **Foreman Buffalo**, notebook always in hand. Squirrels copy
the orders into ledgers, Frog stamps them at the gate, and the work rides a
conveyor of stations Beaver has fitted together. At the end of the line,
squads of ants decide the color of every single cell, and sixty-four
ducklings on the grandstand lift their cards to show the finished frame.

You start as a rabbit with a hand printer. You end up running the factory.

> The game aims for the same **ideas** as Vulkan, not identical names or
> structures. When you finish, the real API should feel like a town you
> already know.

---

## The cast

<table>
<tr>
<td align="center" width="25%"><img src="assets/characters/_preview/chr_owl_rest.png" width="130"><br><b>Principal Owl</b><br><sub>the app on the CPU: writes the orders, waits for the telegraph</sub></td>
<td align="center" width="25%"><img src="assets/characters/_preview/chr_buffalo_rest.png" width="130"><br><b>Foreman Buffalo</b><br><sub>the logical device, and your mentor</sub></td>
<td align="center" width="25%"><img src="assets/characters/_preview/chr_rabbit_rest.png" width="130"><br><b>Rabbit</b><br><sub>you: hand printer → foreman → the one who wires it all</sub></td>
<td align="center" width="25%"><img src="assets/characters/_preview/chr_rooster_rest.png" width="130"><br><b>Inspector Rooster</b><br><sub>the validation layer: checks papers, blows the whistle</sub></td>
</tr>
<tr>
<td align="center"><img src="assets/characters/_preview/chr_squirrel_rest.png" width="130"><br><b>Squirrel Clerk</b><br><sub>records command buffers, one ledger each</sub></td>
<td align="center"><img src="assets/characters/_preview/chr_frog_rest.png" width="130"><br><b>Gatekeeper Frog</b><br><sub>a queue: takes the ticket, stamps it (submit)</sub></td>
<td align="center"><img src="assets/characters/_preview/chr_beaver_rest.png" width="130"><br><b>Beaver Fitter</b><br><sub>builds pipelines; the rolled blueprints are the pipeline cache</sub></td>
<td align="center"><img src="assets/characters/_preview/chr_parrot_rest.png" width="130"><br><b>Parrot Translator</b><br><sub>turns shaders into SPIR-V</sub></td>
</tr>
<tr>
<td align="center"><img src="assets/characters/_preview/chr_ant_rest.png" width="130"><br><b>Worker Ants</b><br><sub>shader invocations, marching in squads of 32</sub></td>
<td align="center"><img src="assets/characters/_preview/chr_duck_rest.png" width="130"><br><b>Ducklings</b><br><sub>pixels: each lifts one colored card</sub></td>
<td align="center"><img src="assets/characters/_preview/chr_stork_rest.png" width="130"><br><b>Madam Stork</b><br><sub>the presentation engine: beats the drum, shows the frame</sub></td>
<td align="center"><img src="assets/characters/_preview/chr_rove_beetle_rest.png" width="130"><br><b>Rove Beetle</b><br><sub>the imposter hiding among the ants (your bugs)</sub></td>
</tr>
<tr>
<td align="center"><img src="assets/characters/_preview/chr_horse_rest.png" width="130"><br><b>Pack Horse</b><br><sub>copies and staging: hauls the cart across the road</sub></td>
<td align="center"><img src="assets/characters/_preview/chr_sparrow_rest.png" width="130"><br><b>Bell Sparrow</b><br><sub>a semaphore: flies the bell from gate to gate</sub></td>
<td align="center"><img src="assets/characters/_preview/chr_hedgehog_rest.png" width="130"><br><b>Tray-keeper Hedgehog</b><br><sub>the descriptor pool: lends out trays</sub></td>
<td align="center"><img src="assets/characters/_preview/chr_woodpecker_rest.png" width="130"><br><b>Telegraph Woodpecker</b><br><sub>a fence: taps "done!" back to the office</sub></td>
</tr>
</table>

---

## A frame's journey

```mermaid
flowchart TB
    subgraph office["🏫 The office (CPU)"]
        direction LR
        owl["🦉 Owl<br/>writes the orders"] --> squirrel["🐿️ Squirrel<br/>records the ledger"]
        squirrel --> frog["🐸 Frog<br/>stamps the ticket"]
    end

    office --> conveyor

    subgraph conveyor["🦫 Beaver's conveyor (the graphics pipeline)"]
        direction LR
        vi["Unloading dock<br/><sub>vertex input</sub>"] --> ia["Picker<br/><sub>input assembly</sub>"]
        ia --> vs["🐜 Vertex workers<br/><sub>vertex shader</sub>"]
        vs --> pa["Pin-up table<br/><sub>primitive assembly</sub>"]
        pa --> vp["Enlarger<br/><sub>viewport</sub>"]
        vp --> sc["Stencil cutter<br/><sub>scissor</sub>"]
        sc --> ra["Grid stamper<br/><sub>rasterization</sub>"]
        ra --> fs["🐜 Ant squads<br/><sub>fragment shader</sub>"]
        fs --> co["Board writer<br/><sub>color output</sub>"]
    end

    subgraph stands["🏟️ The grandstand (the screen)"]
        direction LR
        ducks["🦆 Ducklings<br/>lift their cards"] --> stork["Stork<br/>presents the frame"]
        stork --> woodpecker["Woodpecker<br/>telegraphs the office: done!"]
    end

    conveyor --> stands
```

---

## The town

<img src="assets/environment/_preview/scene_street.png" alt="The street between the school and the factory" width="100%">
<p align="center"><sub>The road between the office and the factory, where the pack horse hauls its cart</sub></p>

<img src="assets/environment/_preview/set_factory.png" alt="Factory stations: conveyor, culling machine, paint station, storage racks" width="100%">
<p align="center"><sub>The factory floor: the conveyor, its stations, the storage racks and the print gates</sub></p>

---

## How far along

The world is being built from the ground up: first the simulation underneath,
then the scenes on top.

- [x] The computer and its GPU: queue families and memory heaps
- [x] Foreman Buffalo takes charge (logical device) and opens the gates (queues)
- [x] A board to draw on (texture): taking shelf space and giving it back
- [x] Beaver fits the conveyor: nine stations, with shaders, viewport and scissor
- [x] Squirrels and their ledgers (command pools and buffers)
- [x] Frog's stamp (submit) and counting every step: each vertex, each triangle, each cell
- [x] Running the work one step at a time, or many in a row
- [x] Framebuffers and rounds of rendering
- [x] Clearing really paints the board, cell by cell
- [ ] Drawing really paints the triangle
- [ ] The town on screen, with every character at work

---

## Peek under the hood

The whole simulation is plain, deterministic GDScript, built a piece at a time:

```gdscript
var device := SoftwareBuilder.new(hardware, gpu)       # Buffalo takes charge
var board := device.create_texture(8, 8)               # an 8×8 board
device.allocate_memory(board, shelves)                 # shelf space for it

var pipeline := (PipelineBuilder.new()                 # Beaver fits the conveyor
    .vertex_input()
    .input_assembly(InputAssemblyStage.Topology.TRIANGLE_LIST)
    .vertex_shader(StaticDataVertexShader.new())
    .rasterization(RasterStage.CullMode.BACK)
    .fragment_shader(ColorFragmentShader.new(Color.RED))
    .color_output(board)
    .build(device))
```

The technical tour is in [sources/core/README.md](sources/core/README.md), and
the full working example is in
[tests/integration/test_build_world.gd](tests/integration/test_build_world.gd).

<details>
<summary><b>Running it yourself</b></summary>

You need [Godot 4.8](https://godotengine.org/download) on your `PATH` as
`godot` (or set `GODOT=/path/to/godot`).

```bash
godot -e           # open the editor
./run_tests.sh     # run all tests headless
```

Exports for Linux, Windows and Web are set up in `export_presets.cfg` (install
the Godot 4.8 export templates first):

```bash
godot --headless --export-release "Linux" build/linux/vulkan-learning.x86_64
```

| Folder | What lives there |
|---|---|
| `sources/core/` | the simulation: data, builders, shaders |
| `sources/game/` | scenes and Nodes that show it |
| `assets/` | characters, the town and the UI ([details](assets/README.md)) |
| `tests/` | GUT tests, run on every push by GitHub Actions |
| `docs/` | design notes and the [class diagram](docs/core_class_diagram.html) |

</details>
