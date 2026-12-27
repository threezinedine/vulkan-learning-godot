extends GutTest
## Framebuffers and rounds of rendering: start_rendering / end_rendering with
## their load and store ops.

var _device: SoftwareBuilder
var _board: GpuTexture
var _framebuffer: Framebuffer
var _pipeline: GraphicsPipeline
var _buffer: CommandBuffer


func before_each() -> void:
	var hardware := HardwareBuilder.default_hardware()
	_device = SoftwareBuilder.new(hardware, hardware.find_all(PhysicalDevice)[0])
	_board = _device.create_texture(8, 8)
	_framebuffer = _device.create_frame_buffer(8, 8)
	_pipeline = (PipelineBuilder.new()
		.vertex_input().input_assembly()
		.vertex_shader(StaticDataVertexShader.new())
		.rasterization()
		.fragment_shader(ColorFragmentShader.new())
		.color_output(_board)
		.build(_device))
	_buffer = _device.create_command_pool(_device.get_queue(GraphicsQueue)).allocate_command_buffer()


func _round(load_op: CommandBuffer.LoadOp, store_op: CommandBuffer.StoreOp) -> int:
	_framebuffer.link(_board)
	_buffer.start_rendering(_framebuffer, load_op, store_op)
	_buffer.end_rendering()
	return _device.plan_steps(_buffer).size()


func test_device_makes_the_framebuffer() -> void:
	assert_eq(_framebuffer.width, 8)
	assert_eq(_framebuffer.height, 8)
	assert_eq(_framebuffer.logical_device_id, _device.logical_device.id)
	assert_eq(_framebuffer.texture_id, -1, "nothing linked yet")
	assert_same(_device.build().get_object(_framebuffer.id), _framebuffer)


func test_link_takes_a_texture_of_the_same_size() -> void:
	assert_true(_framebuffer.link(_board))
	assert_eq(_framebuffer.texture_id, _board.id)


func test_link_refuses_a_texture_of_another_size() -> void:
	assert_false(_framebuffer.link(_device.create_texture(4, 4)))
	assert_push_error("the texture is 4x4 but the framebuffer is 8x8")
	assert_eq(_framebuffer.texture_id, -1)


func test_start_rendering_records_its_settings() -> void:
	_buffer.start_rendering(_framebuffer, CommandBuffer.LoadOp.CLEAR, CommandBuffer.StoreOp.DONT_CARE, Color.BLUE)
	var start: StartRenderingCommand = _buffer.commands[0]
	assert_eq(start.framebuffer_id, _framebuffer.id)
	assert_eq(start.load_op, CommandBuffer.LoadOp.CLEAR)
	assert_eq(start.store_op, CommandBuffer.StoreOp.DONT_CARE)
	assert_eq(start.clear_color, Color.BLUE)


func test_dont_care_ops_cost_nothing() -> void:
	assert_eq(_round(CommandBuffer.LoadOp.DONT_CARE, CommandBuffer.StoreOp.DONT_CARE), 0)


func test_load_and_clear_take_one_step_per_cell() -> void:
	assert_eq(_round(CommandBuffer.LoadOp.LOAD, CommandBuffer.StoreOp.DONT_CARE), 64)
	_buffer.reset()
	assert_eq(_round(CommandBuffer.LoadOp.CLEAR, CommandBuffer.StoreOp.DONT_CARE), 64)


func test_store_takes_one_step_per_cell_at_the_end() -> void:
	_framebuffer.link(_board)
	_buffer.start_rendering(_framebuffer, CommandBuffer.LoadOp.CLEAR, CommandBuffer.StoreOp.STORE)
	_buffer.end_rendering()
	var steps := _device.plan_steps(_buffer)
	assert_eq(steps.size(), 64 + 64)
	assert_eq(steps[0].description, "load op: clear cell (0, 0)")
	assert_eq(steps[64].description, "store op: write out cell (0, 0)")
	assert_eq(steps[64].stage_id, -1, "no station does load and store")


func test_clear_outside_a_round_is_refused() -> void:
	_buffer.bind_pipeline(_pipeline)
	_buffer.clear()
	assert_eq(_device.plan_steps(_buffer).size(), 0)
	assert_push_error("only between start_rendering and end_rendering")


func test_rendering_into_an_unlinked_framebuffer_is_refused() -> void:
	_buffer.start_rendering(_framebuffer)
	_buffer.end_rendering()
	assert_eq(_device.plan_steps(_buffer).size(), 0)
	assert_push_error("link a texture into the framebuffer")


func test_missing_end_rendering_is_reported() -> void:
	_framebuffer.link(_board)
	_buffer.start_rendering(_framebuffer, CommandBuffer.LoadOp.DONT_CARE, CommandBuffer.StoreOp.DONT_CARE)
	_device.plan_steps(_buffer)
	assert_push_error("never calls end_rendering")


func test_end_without_start_is_refused() -> void:
	_buffer.end_rendering()
	assert_eq(_device.plan_steps(_buffer).size(), 0)
	assert_push_error("end_rendering without start_rendering")
