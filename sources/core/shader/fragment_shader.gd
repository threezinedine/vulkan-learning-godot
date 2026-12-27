## FragmentShader: runs once per covered cell (one worker ant per cell). Takes
## the cell and the values blended from the triangle's vertices, and returns
## the cell's color.
## Subclasses override run().
class_name FragmentShader
extends GpuShader


## cell: the board cell being colored.
## varyings: values blended from the triangle's vertices, e.g. {&"color": Color}.
## Returns the cell's color.
func run(_cell: Vector2i, _varyings: Dictionary) -> Color:
	push_error("FragmentShader.run() must be overridden by %s" % get_script().get_global_name())
	return Color.BLACK
