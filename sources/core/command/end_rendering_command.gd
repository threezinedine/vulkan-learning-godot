## EndRenderingCommand: close the round of drawing opened by the last
## StartRenderingCommand. Takes no steps of its own.
class_name EndRenderingCommand
extends Command


func enter(state: RenderState) -> bool:
	if state.framebuffer == null:
		push_error("EndRenderingCommand: end_rendering without start_rendering")
		return false
	state.framebuffer = null
	return true
