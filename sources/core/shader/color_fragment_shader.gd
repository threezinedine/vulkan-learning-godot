## ColorFragmentShader: paints every cell the same color.
##
## Interface:  in  (nothing: it ignores what the vertices hand over)
class_name ColorFragmentShader
extends FragmentShader

## The color every cell gets.
var color: Color


func _init(fill_color: Color = Color.RED) -> void:
	display_name = "Solid color"
	color = fill_color


func run(_cell: Vector2i, _input_values: Dictionary) -> Color:
	return color
