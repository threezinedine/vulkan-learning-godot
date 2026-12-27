## VertexShader: runs once per vertex. Takes the vertex's index and the values
## it carries (from the vertex input station) and returns where the vertex
## lands on the board plus the values passed on to the fragments.
## Subclasses override run().
class_name VertexShader
extends GpuShader


## vertex_index: which vertex of the draw this is (0, 1, 2, ...).
## attributes: values the vertex carries, e.g. {&"position": Vector2, &"color": Color}.
## Returns {&"position": Vector2 (in board cells), &"color": Color}.
func run(_vertex_index: int, _attributes: Dictionary) -> Dictionary:
	push_error("VertexShader.run() must be overridden by %s" % get_script().get_global_name())
	return {}
