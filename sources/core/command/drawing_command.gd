## DrawingCommand: common base of the commands that put color on the board
## (ClearCommand, DrawCommand). They need an open round and a bound pipeline.
class_name DrawingCommand
extends Command


func enter(state: RenderState) -> bool:
	if state.framebuffer == null:
		push_error("%s: clear and draw only between start_rendering and end_rendering"
			% get_script().get_global_name())
		return false
	if state.pipeline == null:
		push_error("%s: bind a pipeline before clearing or drawing" % get_script().get_global_name())
		return false
	return true
