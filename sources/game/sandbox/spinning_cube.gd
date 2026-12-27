## Spins the cube slowly so a running build visibly does something.
## Temporary: part of the sandbox scene used to try out exports.
extends MeshInstance3D

## Turns per second around the Y and X axes.
@export var spin_speed := Vector2(0.8, 0.35)


func _process(delta: float) -> void:
	rotate_y(spin_speed.x * delta)
	rotate_x(spin_speed.y * delta)
