## DrawCommand: send vertex_count vertices down the conveyor, starting at
## first_vertex. Its steps come from the bound pipeline, station by station;
## they share one DrawWork, the things riding the conveyor during this draw.
##
## What running a step does so far:
##   vertex input    - nothing (no vertex buffer to read yet)
##   input assembly  - puts the next vertex on the belt for the vertex shader:
##                     just its number, as no vertex buffer is bound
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
