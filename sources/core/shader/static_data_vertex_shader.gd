## StaticDataVertexShader: the vertex positions and colors are written inside
## the shader itself, so it takes no input slots and simply looks its data up
## by vertex index. The simplest way to get a first triangle: no vertex buffer
## needed.
##
## Interface:  in  (nothing)
##             out location 0: color (Color)
class_name StaticDataVertexShader
extends VertexShader

## Output slot of the vertex color.
const COLOR_LOCATION := 0

## Position (in board cells) of vertex i.
var positions: PackedVector2Array

## Color of vertex i. Shorter than positions? The rest are white.
var colors: PackedColorArray


func _init(
		vertex_positions: PackedVector2Array = PackedVector2Array([Vector2(1, 1), Vector2(3.5, 6), Vector2(6, 1)]),
		vertex_colors: PackedColorArray = PackedColorArray()) -> void:
	display_name = "Built-in triangle"
	positions = vertex_positions
	colors = vertex_colors
	outputs = [ShaderVariable.new(COLOR_LOCATION, &"color", TYPE_COLOR)]


func run(vertex_index: int, _input_values: Dictionary) -> VertexOutput:
	var color := colors[vertex_index] if vertex_index < colors.size() else Color.WHITE
	return VertexOutput.new(positions[vertex_index], {COLOR_LOCATION: color})
