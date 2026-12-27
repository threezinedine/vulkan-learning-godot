## PipelineBuilder: sets up the stations of a graphics pipeline step by step
## (builder design pattern), then build(device) creates the pipeline through
## the logical device. Each station method can be called in any order; the
## stations always end up in conveyor order.
##
##     var pipeline := (PipelineBuilder.new()
##         .vertex_input()
##         .input_assembly(InputAssemblyStage.Topology.TRIANGLE_LIST)
##         .rasterization(RasterStage.CullMode.BACK)
##         .color_output(board)
##         .build(device))
class_name PipelineBuilder
extends RefCounted

## Stations set up so far, by station class.
var _stages: Dictionary = {}


## Unloading dock: what each vertex carries.
func vertex_input(attributes: Array[StringName] = [&"position", &"color"]) -> PipelineBuilder:
	var stage := VertexInputStage.new()
	stage.attributes = attributes
	_stages[VertexInputStage] = stage
	return self


## Pin-up table: how vertices are grouped into triangles.
func input_assembly(topology: InputAssemblyStage.Topology = InputAssemblyStage.Topology.TRIANGLE_LIST) -> PipelineBuilder:
	var stage := InputAssemblyStage.new()
	stage.topology = topology
	_stages[InputAssemblyStage] = stage
	return self


## Culling machine and grid stamper: which triangles to throw away.
func rasterization(
		cull_mode: RasterStage.CullMode = RasterStage.CullMode.NONE,
		front_face: RasterStage.FrontFace = RasterStage.FrontFace.COUNTER_CLOCKWISE) -> PipelineBuilder:
	var stage := RasterStage.new()
	stage.cull_mode = cull_mode
	stage.front_face = front_face
	_stages[RasterStage] = stage
	return self


## Board writer: the texture the colors are written to.
func color_output(target: GpuTexture) -> PipelineBuilder:
	var stage := ColorOutputStage.new()
	stage.target_texture_id = target.id
	_stages[ColorOutputStage] = stage
	return self


## Conveyor order. Every station listed here must be set up before build().
static func stage_order() -> Array[GDScript]:
	return [VertexInputStage, InputAssemblyStage, RasterStage, ColorOutputStage]


## Creates the pipeline through device. Returns null if a station is missing.
func build(device: SoftwareBuilder) -> GraphicsPipeline:
	var ordered: Array[StageData] = []
	for stage_type in stage_order():
		if not _stages.has(stage_type):
			push_error("PipelineBuilder: a station is not set up: %s" % stage_type.get_global_name())
			return null
		ordered.append(_stages[stage_type])
	return device.create_graphics_pipeline(ordered)
