## StartRenderingCommand: open a round of drawing into a framebuffer. Clears
## and draws are only allowed between this and an EndRenderingCommand. Takes
## no steps of its own.
class_name StartRenderingCommand
extends Command

## Id of the Framebuffer to draw into.
var framebuffer_id: int = -1


func enter(state: RenderState) -> bool:
	if state.framebuffer != null:
		push_error("StartRenderingCommand: end_rendering before starting again")
		return false
	var framebuffer: Framebuffer = state.sim.get_object(framebuffer_id)
	if framebuffer.texture_id == -1:
		push_error("StartRenderingCommand: link a texture into the framebuffer before rendering")
		return false
	state.framebuffer = framebuffer
	return true
