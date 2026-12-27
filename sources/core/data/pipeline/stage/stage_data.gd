## StageData: one station on the conveyor ("One station" in the factory story).
## Common base. The subclass says which station it is and holds its settings:
##   VertexInputStage    - unloading dock: reads the vertices
##   InputAssemblyStage  - picker: fetches each vertex, sets the topology
##   VertexShaderStage   - vertex workers: run the vertex shader on each vertex
##   PrimitiveAssemblyStage - pin-up table: groups shaded vertices into triangles
##   ViewportStage       - enlarger: maps the picture onto the viewport rectangle
##   ScissorStage        - stencil cutter: only cells inside it can be colored
##   RasterStage         - culling machine and grid stamper: triangle -> cells
##   FragmentShaderStage - ant squads: run the fragment shader on each cell
##   ColorOutputStage    - board writer: writes cell colors to the texture
##
## Pure data: variables only, no functions.
class_name StageData
extends RefCounted

## Unique id inside SimState. -1 means "not allocated yet".
var id: int = -1

## Id of the GraphicsPipeline this station belongs to.
var pipeline_id: int = -1

## A switched-off station lets items pass straight through.
var enabled: bool = true
