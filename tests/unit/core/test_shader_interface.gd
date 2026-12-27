extends GutTest
## Shader interfaces: shaders declare the slots they take and hand over, and
## PipelineBuilder.build() refuses a pipeline whose slots do not match.


## Takes position (location 0) from the vertex buffer; hands color over at
## location 1.
class BufferVertexShader extends VertexShader:
	func _init() -> void:
		inputs = [ShaderVariable.new(0, &"position", TYPE_VECTOR2)]
		outputs = [ShaderVariable.new(1, &"color", TYPE_COLOR)]

	func run(_vertex_index: int, input_values: Dictionary) -> VertexOutput:
		return VertexOutput.new(input_values[0], {1: Color.RED})


## Paints the color it takes at location `slot`, declared with type `type`.
class TakeColorFragmentShader extends FragmentShader:
	func _init(slot: int = 0, value_type: Variant.Type = TYPE_COLOR) -> void:
		inputs = [ShaderVariable.new(slot, &"color", value_type)]

	func run(_cell: Vector2i, input_values: Dictionary) -> Color:
		return input_values[inputs[0].location]


var _device: SoftwareBuilder
var _board: GpuTexture


func before_each() -> void:
	var hardware := HardwareBuilder.default_hardware()
	_device = SoftwareBuilder.new(hardware, hardware.find_all(PhysicalDevice)[0])
	_board = _device.create_texture(8, 8)


func _build(attributes: Array[ShaderVariable], vertex: VertexShader, fragment: FragmentShader) -> GraphicsPipeline:
	return (PipelineBuilder.new()
		.vertex_input(attributes)
		.input_assembly()
		.vertex_shader(vertex)
		.rasterization()
		.fragment_shader(fragment)
		.color_output(_board)
		.build(_device))


func test_built_in_shaders_declare_their_slots() -> void:
	var vertex := StaticDataVertexShader.new()
	assert_eq(vertex.inputs.size(), 0, "no vertex buffer needed")
	assert_eq(vertex.outputs.size(), 1)
	assert_eq(vertex.outputs[0].location, 0)
	assert_eq(vertex.outputs[0].type, TYPE_COLOR)
	assert_eq(vertex.outputs[0].describe(), "color (location 0, Color)")
	assert_eq(ColorFragmentShader.new().inputs.size(), 0, "ignores what it is handed")


func test_vertex_input_carries_nothing_by_default() -> void:
	var pipeline := _build([], StaticDataVertexShader.new(), ColorFragmentShader.new())
	var input_stage: VertexInputStage = pipeline.stages[0]
	assert_eq(input_stage.attributes.size(), 0)


func test_matching_slots_build() -> void:
	var position: Array[ShaderVariable] = [ShaderVariable.new(0, &"position", TYPE_VECTOR2)]
	assert_not_null(_build(position, BufferVertexShader.new(), TakeColorFragmentShader.new(1)))
	assert_not_null(_build([], StaticDataVertexShader.new(), TakeColorFragmentShader.new(0)))


func test_extra_slots_handed_over_are_fine() -> void:
	assert_not_null(_build([], StaticDataVertexShader.new(), ColorFragmentShader.new()),
		"the vertex shader hands over color; nobody has to take it")


func test_fragment_shader_slot_the_vertex_shader_does_not_hand_over() -> void:
	assert_null(_build([], StaticDataVertexShader.new(), TakeColorFragmentShader.new(3)))
	assert_push_error("the fragment shader takes color (location 3, Color) but the vertex shader does not hand it over")


func test_slot_types_must_match() -> void:
	assert_null(_build([], StaticDataVertexShader.new(), TakeColorFragmentShader.new(0, TYPE_VECTOR2)))
	assert_push_error("location 0 is a Color in the vertex shader but a Vector2 in the fragment shader")


func test_vertex_shader_slot_the_vertex_input_does_not_carry() -> void:
	assert_null(_build([], BufferVertexShader.new(), TakeColorFragmentShader.new(1)))
	assert_push_error("the vertex shader takes position (location 0, Vector2) but the vertex input does not hand it over")


func test_values_travel_by_location() -> void:
	var out := BufferVertexShader.new().run(0, {0: Vector2(2, 3)})
	assert_eq(out.position, Vector2(2, 3))
	assert_eq(out.values, {1: Color.RED})
	assert_eq(TakeColorFragmentShader.new(1).run(Vector2i.ZERO, out.values), Color.RED)
