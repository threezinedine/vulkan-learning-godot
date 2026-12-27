## Sample: clearing one 8x8 texture, one step at a time.
##
## Builds a small world in code (hardware, logical device, one texture linked
## into a framebuffer, one command buffer that clears it), submits it, and
## shows the texture in the scene: every pixel is its own small panel, with a
## little gap between panels.
##   Step     - runs one step (paints one pixel)
##   Step End - runs to the end of the current command (finishes the clear)
##
## A temporary controller for trying things out; not the real game code.
extends Node3D

## The color the texture is cleared to.
const CLEAR_COLOR := Color("e8a33d")

## How a pixel nothing has painted yet looks on screen.
const BLANK_COLOR := Color8(46, 46, 51)

const BOARD_SIZE := 8
const PANEL_SIZE := 0.5
const PANEL_GAP := 0.08

var _device: SoftwareBuilder
var _texture: GpuTexture
var _total_steps := 0

## One panel per pixel, row by row: pixel (x, y) is panels[y * 8 + x].
var panels: Array[MeshInstance3D] = []

@onready var _board: Node3D = $Board
@onready var _step_button: Button = $UI/Panel/VBox/Buttons/StepButton
@onready var _step_end_button: Button = $UI/Panel/VBox/Buttons/StepEndButton
@onready var _status: Label = $UI/Panel/VBox/Status


func _ready() -> void:
	_build_world()
	_make_panels()
	_step_button.pressed.connect(_on_step_pressed)
	_step_end_button.pressed.connect(_on_step_end_pressed)
	_refresh(null)


## The color the panel of pixel cell shows right now.
func panel_color(cell: Vector2i) -> Color:
	var material: StandardMaterial3D = panels[cell.y * BOARD_SIZE + cell.x].material_override
	return material.albedo_color


## Runs one step and shows the result.
func _on_step_pressed() -> void:
	var done := _device.step()
	_refresh(done[0] if not done.is_empty() else null)


## Runs every step left in the current command and shows the result.
func _on_step_end_pressed() -> void:
	var done := _device.step(_steps_left_in_current_command())
	_refresh(done[-1] if not done.is_empty() else null)


## How many of the next steps belong to the same command as the very next one.
func _steps_left_in_current_command() -> int:
	var steps := _device.get_steps()
	if steps.is_empty():
		return 0
	var count := 0
	for next in steps:
		if next.command != steps[0].command:
			break
		count += 1
	return count


func _build_world() -> void:
	var hardware := HardwareBuilder.default_hardware()
	_device = SoftwareBuilder.new(hardware, hardware.find_all(PhysicalDevice)[0])
	var queue := _device.get_queue(GraphicsQueue)
	var buffer := _device.create_command_pool(queue).allocate_command_buffer()

	_texture = _device.create_texture(BOARD_SIZE, BOARD_SIZE)
	var framebuffer := _device.create_frame_buffer(BOARD_SIZE, BOARD_SIZE)
	framebuffer.link(_texture)

	# Clearing uses no station but the board writer; the pipeline only needs
	# to be bound.
	var pipeline := (PipelineBuilder.new()
		.vertex_input().input_assembly()
		.vertex_shader(StaticDataVertexShader.new())
		.rasterization()
		.fragment_shader(ColorFragmentShader.new())
		.color_output(_texture)
		.build(_device))

	buffer.start_rendering(framebuffer)
	buffer.bind_pipeline(pipeline)
	buffer.clear(CLEAR_COLOR)
	buffer.end_rendering()

	queue.submit(buffer)
	_total_steps = _device.get_step_counts()


## One small panel per pixel, centered, with a gap between panels.
func _make_panels() -> void:
	var pitch := PANEL_SIZE + PANEL_GAP
	var half := (BOARD_SIZE - 1) / 2.0
	var mesh := QuadMesh.new()
	mesh.size = Vector2(PANEL_SIZE, PANEL_SIZE)
	for y in BOARD_SIZE:
		for x in BOARD_SIZE:
			var material := StandardMaterial3D.new()
			material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			var panel := MeshInstance3D.new()
			panel.name = "Pixel_%d_%d" % [x, y]
			panel.mesh = mesh
			panel.material_override = material
			panel.position = Vector3((x - half) * pitch, (half - y) * pitch, 0)
			_board.add_child(panel)
			panels.append(panel)


## Copies every pixel's color to its panel and updates the status line.
func _refresh(last_step: PipelineStep) -> void:
	for i in panels.size():
		var pixel := _texture.pixels[i]
		var material: StandardMaterial3D = panels[i].material_override
		material.albedo_color = BLANK_COLOR if pixel.a == 0.0 else pixel

	var done := _total_steps - _device.get_step_counts()
	var text := "Step %d / %d" % [done, _total_steps]
	if last_step != null:
		text += "\n%s" % last_step.description
	if done == _total_steps:
		text += "\nThe texture is cleared."
	_status.text = text
	_step_button.disabled = done == _total_steps
	_step_end_button.disabled = done == _total_steps
