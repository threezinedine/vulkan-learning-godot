## ColorFragmentShader: paints every cell the same color.
class_name ColorFragmentShader
extends FragmentShader

## The color every cell gets.
var color: Color


func _init(fill_color: Color = Color.RED) -> void:
	display_name = "Solid color"
	color = fill_color


func run(_cell: Vector2i, _varyings: Dictionary) -> Color:
	return color
