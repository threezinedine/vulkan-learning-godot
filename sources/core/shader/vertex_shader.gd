## VertexShader: runs once per vertex. Takes the vertex's index and the values
## it carries (its input slots, filled from the vertex input station) and
## returns where the vertex lands on the board plus the values of its output
## slots, passed on to the fragments.
## Subclasses declare inputs and outputs and override run().
class_name VertexShader
extends GpuShader


## vertex_index: which vertex of the draw this is (gl_VertexIndex).
## input_values: the vertex's input values by location, e.g. {0: Vector2(1, 1)}.
func run(_vertex_index: int, _input_values: Dictionary) -> VertexOutput:
	push_error("VertexShader.run() must be overridden by %s" % get_script().get_global_name())
	return VertexOutput.new()
