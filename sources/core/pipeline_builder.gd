## PipelineBuilder: sets up the stations of a graphics pipeline step by step
## (builder design pattern), then build(device) creates the pipeline through
## the logical device. Each station method can be called in any order; the
## stations always end up in conveyor order.
##
##     var pipeline := (PipelineBuilder.new()
##         .vertex_input()
##         .input_assembly(InputAssemblyStage.Topology.TRIANGLE_LIST)
##         .vertex_shader(StaticDataVertexShader.new())
##         .viewport(Rect2(0, 0, 8, 8))      # optional: whole board if left out
##         .scissor(Rect2i(0, 0, 8, 8))      # optional: whole board if left out
##         .rasterization(RasterStage.CullMode.BACK)
##         .fragment_shader(ColorFragmentShader.new(Color.RED))
##         .color_output(board)
##         .build(device))
class_name PipelineBuilder
extends RefCounted

## Stations set up so far, by station class.
var _stages: Dictionary = {}


## Unloading dock: the slots each vertex carries from the vertex buffer.
## None by default: there is no vertex buffer yet.
func vertex_input(attributes: Array[ShaderVariable] = []) -> PipelineBuilder:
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


## Vertex workers: the shader run on every vertex.
func vertex_shader(shader: VertexShader) -> PipelineBuilder:
	var stage := VertexShaderStage.new()
	stage.shader = shader
	_stages[VertexShaderStage] = stage
	return self


## Enlarger: the rectangle of the board the picture is mapped onto, in cells.
## Optional: left out, it covers the whole target texture.
func viewport(rect: Rect2) -> PipelineBuilder:
	var stage := ViewportStage.new()
	stage.rect = rect
	_stages[ViewportStage] = stage
	return self


## Stencil cutter: only cells inside rect can be colored.
## Optional: left out, it covers the whole target texture.
func scissor(rect: Rect2i) -> PipelineBuilder:
	var stage := ScissorStage.new()
	stage.rect = rect
	_stages[ScissorStage] = stage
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


## Ant squads: the shader run on every covered cell.
func fragment_shader(shader: FragmentShader) -> PipelineBuilder:
	var stage := FragmentShaderStage.new()
	stage.shader = shader
	_stages[FragmentShaderStage] = stage
	return self


## Board writer: the texture the colors are written to.
func color_output(target: GpuTexture) -> PipelineBuilder:
	var stage := ColorOutputStage.new()
	stage.target_texture_id = target.id
	stage.target_size = Vector2i(target.width, target.height)
	_stages[ColorOutputStage] = stage
	return self


## Conveyor order. Every station listed here must be set up before build().
static func stage_order() -> Array[GDScript]:
	return [VertexInputStage, InputAssemblyStage, VertexShaderStage, PrimitiveAssemblyStage, ViewportStage, ScissorStage, RasterStage, FragmentShaderStage, ColorOutputStage]


## Creates the pipeline through device. Returns null if a station is missing.
func build(device: SoftwareBuilder) -> GraphicsPipeline:
	_fill_in_whole_board_defaults()
	var ordered: Array[StageData] = []
	for stage_type in stage_order():
		if not _stages.has(stage_type):
			push_error("PipelineBuilder: a station is not set up: %s" % stage_type.get_global_name())
			return null
		ordered.append(_stages[stage_type])
	if not _interfaces_match():
		return null
	return device.create_graphics_pipeline(ordered)


## Every slot a shader takes must be handed over by the station before it,
## at the same location and with the same type (the validation layer's
## interface check). Extra slots handed over but not taken are fine.
func _interfaces_match() -> bool:
	var vertex_input_stage: VertexInputStage = _stages[VertexInputStage]
	var vertex: VertexShader = _stages[VertexShaderStage].shader
	var fragment: FragmentShader = _stages[FragmentShaderStage].shader
	return (_slots_match(vertex.inputs, vertex_input_stage.attributes, "the vertex shader", "the vertex input")
		and _slots_match(fragment.inputs, vertex.outputs, "the fragment shader", "the vertex shader"))


func _slots_match(taken: Array[ShaderVariable], given: Array[ShaderVariable], taker: String, giver: String) -> bool:
	for slot in taken:
		var found: ShaderVariable = null
		for other in given:
			if other.location == slot.location:
				found = other
		if found == null:
			push_error("PipelineBuilder: %s takes %s but %s does not hand it over" % [taker, slot.describe(), giver])
			return false
		if found.type != slot.type:
			push_error("PipelineBuilder: location %d is a %s in %s but a %s in %s"
				% [slot.location, type_string(found.type), giver, type_string(slot.type), taker])
			return false
	return true


## The pin-up table has no settings, so it is always there. Viewport and
## scissor left out cover the whole target texture.
func _fill_in_whole_board_defaults() -> void:
	_stages[PrimitiveAssemblyStage] = PrimitiveAssemblyStage.new()
	if not _stages.has(ColorOutputStage):
		return
	var size: Vector2i = _stages[ColorOutputStage].target_size
	if not _stages.has(ViewportStage):
		viewport(Rect2(Vector2.ZERO, Vector2(size)))
	if not _stages.has(ScissorStage):
		scissor(Rect2i(Vector2i.ZERO, size))
