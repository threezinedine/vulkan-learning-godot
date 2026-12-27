## FragmentShader: runs once per covered cell (one worker ant per cell). Takes
## the cell and its input slots (values blended from the triangle's vertices)
## and returns the cell's color.
## Subclasses declare inputs and override run().
class_name FragmentShader
extends GpuShader


## cell: the board cell being colored.
## input_values: input values by location, blended from the triangle's
## vertices, e.g. {0: Color.RED}.
func run(_cell: Vector2i, _input_values: Dictionary) -> Color:
	push_error("FragmentShader.run() must be overridden by %s" % get_script().get_global_name())
	return Color.BLACK
