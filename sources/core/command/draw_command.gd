## DrawCommand: send vertex_count vertices down the conveyor, starting at
## first_vertex. Its steps come from the bound pipeline, station by station;
## they share one DrawWork, the things riding the conveyor during this draw.
##
## What running a step does so far:
##   vertex input    - nothing (no vertex buffer to read yet)
##   input assembly  - puts the next vertex on the belt for the vertex shader:
##                     just its number, as no vertex buffer is bound
##   vertex shader   - runs the shader on that vertex: fills in its position
##                     and its output values, by slot location
##   primitive assembly - pins the next three shaded vertices into a triangle,
##                     following the topology
##   other stations  - nothing yet
class_name DrawCommand
extends DrawingCommand

var vertex_count: int = 0
var first_vertex: int = 0


func plan_steps(state: RenderState, command_index: int) -> Array[PipelineStep]:
	var steps := state.pipeline.plan_draw(self, command_index)
	var work := DrawWork.new()
	for step in steps:
		step.texture_id = state.framebuffer.texture_id
		step.work = work
	return steps


func run_step(step: PipelineStep, sim: Simulator) -> void:
	var stage: StageData = sim.get_object(step.stage_id)
	if stage is InputAssemblyStage:
		var vertex := VertexItem.new()
		vertex.vertex_index = step.item_index
		step.work.vertices.append(vertex)
	elif stage is VertexShaderStage:
		_shade(step.work, step.item_index, stage.shader)
	elif stage is PrimitiveAssemblyStage:
		_pin_triangle(step.work, step.item_index, sim.get_object(stage.pipeline_id))


## Runs shader on the vertex numbered vertex_index waiting on the belt.
func _shade(work: DrawWork, vertex_index: int, shader: VertexShader) -> void:
	var vertex := _vertex_on_belt(work, vertex_index)
	var out := shader.run(vertex.vertex_index, vertex.attributes)
	vertex.position = out.position
	vertex.outputs = out.values
	vertex.shaded = true


## Pins the corners of triangle number triangle_index into a TriangleItem.
func _pin_triangle(work: DrawWork, triangle_index: int, pipeline: GraphicsPipeline) -> void:
	var assembly: InputAssemblyStage = null
	for stage in pipeline.stages:
		if stage is InputAssemblyStage:
			assembly = stage
	var corners := GraphicsPipeline.assemble_triangles(assembly.topology, first_vertex, vertex_count)[triangle_index]
	var triangle := TriangleItem.new()
	triangle.triangle_index = triangle_index
	for vertex_index in corners:
		triangle.vertices.append(_vertex_on_belt(work, vertex_index))
	work.triangles.append(triangle)


func _vertex_on_belt(work: DrawWork, vertex_index: int) -> VertexItem:
	for vertex in work.vertices:
		if vertex.vertex_index == vertex_index:
			return vertex
	push_error("DrawCommand: vertex %d is not on the belt" % vertex_index)
	return null
