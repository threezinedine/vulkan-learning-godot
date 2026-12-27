extends GutTest
## Smoke test for the clear-steps sample scene: one 8x8 texture shown as 64
## panels; Step paints one pixel, Step End finishes the clear.

const SCENE := preload("res://sources/sample_scenes/clear_steps/clear_steps.tscn")

var _scene: Node3D


func before_each() -> void:
	_scene = SCENE.instantiate()
	add_child_autofree(_scene)


func _press(button_name: String, times: int = 1) -> void:
	var button: Button = _scene.get_node("UI/Panel/VBox/Buttons/%s" % button_name)
	for i in times:
		button.pressed.emit()


func _status() -> String:
	return (_scene.get_node("UI/Panel/VBox/Status") as Label).text


func _is_cleared(cell: Vector2i) -> bool:
	return _scene.panel_color(cell).is_equal_approx(_scene.CLEAR_COLOR)


func _is_blank(cell: Vector2i) -> bool:
	return _scene.panel_color(cell).is_equal_approx(_scene.BLANK_COLOR)


func test_one_panel_per_pixel_with_gaps() -> void:
	assert_eq(_scene.get_node("Board").get_child_count(), 64)
	var first: MeshInstance3D = _scene.panels[0]
	var second: MeshInstance3D = _scene.panels[1]
	var mesh: QuadMesh = first.mesh
	assert_gt(second.position.x - first.position.x, mesh.size.x, "a gap between neighbours")
	assert_gt(first.position.y, _scene.panels[8].position.y, "row 0 is on top")


func test_everything_starts_blank_with_64_steps_to_go() -> void:
	assert_true(_is_blank(Vector2i(0, 0)))
	assert_true(_is_blank(Vector2i(7, 7)))
	assert_string_starts_with(_status(), "Step 0 / 64")


func test_step_paints_one_pixel() -> void:
	_press("StepButton")
	assert_true(_is_cleared(Vector2i(0, 0)))
	assert_true(_is_blank(Vector2i(1, 0)))
	assert_string_contains(_status(), "Step 1 / 64")
	assert_string_contains(_status(), "board writer: clear cell (0, 0)")


func test_steps_go_row_by_row() -> void:
	_press("StepButton", 9)
	assert_true(_is_cleared(Vector2i(7, 0)))
	assert_true(_is_cleared(Vector2i(0, 1)))
	assert_true(_is_blank(Vector2i(1, 1)))


func test_step_end_finishes_the_clear() -> void:
	_press("StepButton", 10)
	_press("StepEndButton")
	assert_true(_is_cleared(Vector2i(7, 7)))
	assert_string_contains(_status(), "Step 64 / 64")
	assert_string_contains(_status(), "clear cell (7, 7)")
	assert_string_contains(_status(), "The texture is cleared.")
	assert_true(_scene.get_node("UI/Panel/VBox/Buttons/StepButton").disabled)
	assert_true(_scene.get_node("UI/Panel/VBox/Buttons/StepEndButton").disabled)
