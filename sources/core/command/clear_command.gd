## ClearCommand: wipe every cell of the framebuffer's texture to one color,
## one cell per step, row by row.
class_name ClearCommand
extends DrawingCommand

var color: Color = Color.BLACK


func plan_steps(state: RenderState, command_index: int) -> Array[PipelineStep]:
	var framebuffer := state.framebuffer
	var steps := state.pipeline.plan_clear(command_index, Vector2i(framebuffer.width, framebuffer.height))
	for step in steps:
		step.texture_id = framebuffer.texture_id
	return steps


## Paints the step's cell with the clear color.
func run_step(step: PipelineStep, sim: Simulator) -> void:
	var texture: GpuTexture = sim.get_object(step.texture_id)
	texture.pixels[step.cell.y * texture.width + step.cell.x] = color
