## StaticDataVertexShader: the vertex positions and colors are written inside
## the shader itself, so it ignores what the vertex carries and simply looks
## its data up by vertex index. The simplest way to get a first triangle.
class_name StaticDataVertexShader
extends VertexShader

## Position (in board cells) of vertex i.
var positions: PackedVector2Array

## Color of vertex i. Shorter than positions? The rest are white.
var colors: PackedColorArray


func _init(
		vertex_positions: PackedVector2Array = PackedVector2Array([Vector2(1, 1), Vector2(6, 1), Vector2(3.5, 6)]),
		vertex_colors: PackedColorArray = PackedColorArray()) -> void:
	display_name = "Built-in triangle"
	positions = vertex_positions
	colors = vertex_colors


func run(vertex_index: int, _attributes: Dictionary) -> Dictionary:
	var color := colors[vertex_index] if vertex_index < colors.size() else Color.WHITE
	return {&"position": positions[vertex_index], &"color": color}
