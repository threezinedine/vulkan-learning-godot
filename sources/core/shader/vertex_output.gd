## VertexOutput: what a vertex shader hands over for one vertex: where it
## lands (like gl_Position) and the values of its output slots, by location.
class_name VertexOutput
extends RefCounted

## Where the vertex lands on the board, in cells.
var position: Vector2 = Vector2.ZERO

## Output values by location, e.g. {0: Color.RED}.
var values: Dictionary = {}


func _init(vertex_position: Vector2 = Vector2.ZERO, output_values: Dictionary = {}) -> void:
	position = vertex_position
	values = output_values
