## GraphicsPipeline: the conveyor ("Conveyor" in the factory story), a fixed
## chain of stations that turns vertices into colored cells. Its settings are
## baked in when it is created; changing one means building another pipeline.
##
## Not pure data: it has functions that work out and run the steps.
## Its stations (StageData) stay pure data in data/pipeline/stage/.
##
## A step is one station doing one piece of work. The logical device asks the
## bound pipeline for the steps of each command it runs:
##   ClearCommand                 1 per cell of the framebuffer (board writer)
##   DrawCommand, station by station:
##     vertex input               1 step (binds the vertices)
##     input assembly             1 per vertex (hands it to the shader)
##     vertex shader              1 per vertex
##     primitive assembly         1 per triangle (pins shaded vertices together)
##     viewport                   1 per triangle
##     scissor                    1 per triangle
##     rasterization              1 per triangle to cull, then 1 per triangle
##                                that survives to stamp its cells
##     fragment shader            1 per covered cell
##     color output               1 per covered cell
## Switched-off stations take no steps.
##
## Board coordinates: x to the right, y down, in cells. A triangle "turns
## counter-clockwise" when its vertices go counter-clockwise as you look at
## the board.
class_name GraphicsPipeline
extends RefCounted

## Unique id inside SimState. -1 means "not allocated yet".
var id: int = -1

## Id of the LogicalDevice that created this pipeline.
var logical_device_id: int = -1

## Ids of the StageData objects (stations), in conveyor order.
var stage_ids: Array[int] = []

## The stations themselves, in conveyor order (same order as stage_ids).
var stages: Array[StageData] = []


## The steps of a clear: the board writer wipes every cell of a board of
## size cells, row by row.
func plan_clear(command_index: int, size: Vector2i) -> Array[PipelineStep]:
	var steps: Array[PipelineStep] = []
	var output: ColorOutputStage = _stage(ColorOutputStage)
	for y in size.y:
		for x in size.x:
			var cell := Vector2i(x, y)
			_add_cell(steps, output, command_index, cell, "board writer: clear cell %s" % cell)
	return steps


## The steps of a draw, station by station. Works them out by a dry run: the
## vertex shader really runs, triangles are really culled and their cells
## really found, but nothing is written.
func plan_draw(draw: DrawCommand, command_index: int) -> Array[PipelineStep]:
	var steps: Array[PipelineStep] = []
	_plan_draw(steps, draw, command_index)
	return steps


func _plan_draw(steps: Array[PipelineStep], draw: DrawCommand, command_index: int) -> void:
	var input_stage: VertexInputStage = _stage(VertexInputStage)
	var assembly: InputAssemblyStage = _stage(InputAssemblyStage)
	var vertex_stage: VertexShaderStage = _stage(VertexShaderStage)
	var primitives: PrimitiveAssemblyStage = _stage(PrimitiveAssemblyStage)
	var viewport: ViewportStage = _stage(ViewportStage)
	var scissor: ScissorStage = _stage(ScissorStage)
	var raster: RasterStage = _stage(RasterStage)
	var fragment_stage: FragmentShaderStage = _stage(FragmentShaderStage)
	var output: ColorOutputStage = _stage(ColorOutputStage)

	# Vertex input: bind the vertices once for the whole draw.
	_add(steps, input_stage, command_index, -1, "vertex input: bind %d vertices" % draw.vertex_count)

	# Input assembly: fetch each vertex in order and hand its index to the
	# vertex shader. (With no vertex buffer, the index is all there is.)
	for i in draw.vertex_count:
		var vertex_index := draw.first_vertex + i
		_add(steps, assembly, command_index, vertex_index, "input assembly: vertex %d" % vertex_index)

	# Vertex shader: place each vertex on the board.
	var positions := {}
	for i in draw.vertex_count:
		var vertex_index := draw.first_vertex + i
		positions[vertex_index] = vertex_stage.shader.run(vertex_index, {}).position
		_add(steps, vertex_stage, command_index, vertex_index, "vertex shader: vertex %d" % vertex_index)

	# Primitive assembly: pin the shaded vertices together into triangles,
	# following the topology chosen at input assembly.
	var triangles := assemble_triangles(assembly.topology, draw.first_vertex, draw.vertex_count)
	for t in triangles.size():
		_add(steps, primitives, command_index, t, "primitive assembly: triangle %d" % t)

	# Viewport: map each triangle onto the viewport rectangle.
	var board := Vector2(output.target_size)
	var placed: Array[PackedVector2Array] = []
	for t in triangles.size():
		var corners := PackedVector2Array()
		for vertex_index in triangles[t]:
			var p: Vector2 = positions[vertex_index]
			corners.append(viewport.rect.position + p * viewport.rect.size / board if viewport.enabled else p)
		placed.append(corners)
		_add(steps, viewport, command_index, t, "viewport: triangle %d" % t)

	# Scissor: mark the cells each triangle may color.
	var allowed := Rect2i(Vector2i.ZERO, output.target_size)
	if scissor.enabled:
		allowed = allowed.intersection(scissor.rect)
	for t in triangles.size():
		_add(steps, scissor, command_index, t, "scissor: triangle %d" % t)

	# Rasterization: cull each triangle, then stamp the cells of the survivors.
	var survivors: Array[int] = []
	for t in triangles.size():
		_add(steps, raster, command_index, t, "culling: triangle %d" % t)
		if not raster.enabled or not _is_culled(placed[t], raster):
			survivors.append(t)
	var fragments: Array[Vector2i] = []
	if raster.enabled:
		for t in survivors:
			_add(steps, raster, command_index, t, "rasterization: triangle %d" % t)
			fragments.append_array(_covered_cells(placed[t], allowed))

	# Fragment shader, then color output: one step per covered cell each.
	for cell in fragments:
		_add_cell(steps, fragment_stage, command_index, cell, "fragment shader: cell %s" % cell)
	for cell in fragments:
		_add_cell(steps, output, command_index, cell, "color output: cell %s" % cell)


## Vertex indices of each triangle the topology makes from vertex_count
## vertices starting at first_vertex.
static func assemble_triangles(topology: InputAssemblyStage.Topology, first: int, count: int) -> Array[PackedInt32Array]:
	var triangles: Array[PackedInt32Array] = []
	match topology:
		InputAssemblyStage.Topology.TRIANGLE_LIST:
			for t in count / 3:
				var a := first + t * 3
				triangles.append(PackedInt32Array([a, a + 1, a + 2]))
		InputAssemblyStage.Topology.TRIANGLE_STRIP:
			for t in maxi(count - 2, 0):
				var a := first + t
				triangles.append(PackedInt32Array([a, a + 1, a + 2]))
	return triangles


## Twice the triangle's area, signed: negative when its corners go
## counter-clockwise as you look at the board (y points down).
func _signed_area(c: PackedVector2Array) -> float:
	return (c[1] - c[0]).cross(c[2] - c[0])


func _is_culled(corners: PackedVector2Array, raster: RasterStage) -> bool:
	var area := _signed_area(corners)
	if is_zero_approx(area):
		return true  # a flat triangle covers nothing
	var counter_clockwise := area < 0.0
	var faces_front := counter_clockwise == (raster.front_face == RasterStage.FrontFace.COUNTER_CLOCKWISE)
	match raster.cull_mode:
		RasterStage.CullMode.FRONT:
			return faces_front
		RasterStage.CullMode.BACK:
			return not faces_front
	return false


## Cells inside allowed whose center lies inside the triangle (edges count),
## row by row.
func _covered_cells(c: PackedVector2Array, allowed: Rect2i) -> Array[Vector2i]:
	var cells: Array[Vector2i] = []
	var area := _signed_area(c)
	for y in range(allowed.position.y, allowed.end.y):
		for x in range(allowed.position.x, allowed.end.x):
			var p := Vector2(x + 0.5, y + 0.5)
			var w0 := (c[1] - c[0]).cross(p - c[0])
			var w1 := (c[2] - c[1]).cross(p - c[1])
			var w2 := (c[0] - c[2]).cross(p - c[2])
			var inside := (w0 >= 0 and w1 >= 0 and w2 >= 0) if area > 0 else (w0 <= 0 and w1 <= 0 and w2 <= 0)
			if inside:
				cells.append(Vector2i(x, y))
	return cells


func _stage(type: GDScript) -> StageData:
	for stage in stages:
		if is_instance_of(stage, type):
			return stage
	return null


func _add(steps: Array[PipelineStep], stage: StageData, command_index: int, item_index: int, description: String) -> void:
	if not stage.enabled:
		return
	var step := PipelineStep.new()
	step.stage_id = stage.id
	step.command_index = command_index
	step.item_index = item_index
	step.description = description
	steps.append(step)


func _add_cell(steps: Array[PipelineStep], stage: StageData, command_index: int, cell: Vector2i, description: String) -> void:
	_add(steps, stage, command_index, -1, description)
	if stage.enabled:
		steps[-1].cell = cell
