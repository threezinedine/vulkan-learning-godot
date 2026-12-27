## DrawCommand: send vertex_count vertices down the conveyor, starting at
## first_vertex. Its steps come from the bound pipeline, station by station.
class_name DrawCommand
extends DrawingCommand

var vertex_count: int = 0
var first_vertex: int = 0


func plan_steps(state: RenderState, command_index: int) -> Array[PipelineStep]:
	var steps := state.pipeline.plan_draw(self, command_index)
	for step in steps:
		step.texture_id = state.framebuffer.texture_id
	return steps
