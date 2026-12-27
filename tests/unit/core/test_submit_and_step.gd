extends GutTest
## Submitting command buffers to queues and running them step by step
## through the logical device.

var _device: SoftwareBuilder
var _pipeline: GraphicsPipeline
var _framebuffer: Framebuffer
var _graphics_pool: CommandPool


func before_each() -> void:
	var hardware := HardwareBuilder.default_hardware()
	_device = SoftwareBuilder.new(hardware, hardware.find_all(PhysicalDevice)[0])
	var board := _device.create_texture(8, 8)
	_pipeline = (PipelineBuilder.new()
		.vertex_input().input_assembly()
		.vertex_shader(StaticDataVertexShader.new())
		.rasterization()
		.fragment_shader(ColorFragmentShader.new())
		.color_output(board)
		.build(_device))
	_framebuffer = _device.create_frame_buffer(8, 8)
	_framebuffer.link(board)
	_graphics_pool = _device.create_command_pool(_device.get_queue(GraphicsQueue))


## A buffer that clears the board (64 steps), then draws the triangle (38
## steps) if draw is true.
func _clearing_buffer(draw: bool = false) -> CommandBuffer:
	var buffer := _graphics_pool.allocate_command_buffer()
	buffer.start_rendering(_framebuffer)
	buffer.bind_pipeline(_pipeline)
	buffer.clear()
	if draw:
		buffer.draw_vertices(3)
	buffer.end_rendering()
	return buffer


func test_nothing_submitted_means_nothing_to_run() -> void:
	_clearing_buffer()
	assert_eq(_device.get_step_counts(), 0)
	assert_eq(_device.step().size(), 0)


func test_submit_hands_the_buffer_to_the_gate() -> void:
	var queue := _device.get_queue(GraphicsQueue)
	var buffer := _clearing_buffer()
	assert_true(queue.submit(buffer))
	assert_eq(queue.submitted, [buffer] as Array[CommandBuffer])
	assert_eq(_device.get_step_counts(), 64)


func test_submit_to_the_wrong_kind_of_gate_is_refused() -> void:
	var transfer := _device.get_queue(TransferQueue)
	assert_false(transfer.submit(_clearing_buffer()))
	assert_push_error("made for another kind of gate")
	assert_true(transfer.submitted.is_empty())


func test_step_runs_one_step_by_default() -> void:
	_device.get_queue(GraphicsQueue).submit(_clearing_buffer())
	var done := _device.step()
	assert_eq(done.size(), 1)
	assert_eq(done[0].cell, Vector2i(0, 0))
	assert_eq(_device.get_step_counts(), 63)
	assert_eq(_device.get_steps()[0].cell, Vector2i(1, 0), "the next step is the next cell")


func test_step_with_a_count_runs_that_many_in_a_row() -> void:
	_device.get_queue(GraphicsQueue).submit(_clearing_buffer())
	_device.step()
	var done := _device.step(63)
	assert_eq(done.size(), 63)
	assert_eq(done[0].cell, Vector2i(1, 0))
	assert_eq(done[-1].cell, Vector2i(7, 7))
	assert_eq(_device.get_step_counts(), 0)


func test_finished_buffer_leaves_the_gate() -> void:
	var queue := _device.get_queue(GraphicsQueue)
	queue.submit(_clearing_buffer())
	_device.step(64)
	assert_true(queue.submitted.is_empty())


func test_separate_buffers_run_one_after_another() -> void:
	var queue := _device.get_queue(GraphicsQueue)
	var first := _clearing_buffer()
	var second := _clearing_buffer(true)
	queue.submit(first)
	queue.submit(second)
	assert_eq(_device.get_step_counts(), 64 + 64 + 38)

	# A run of steps can cross from one buffer into the next.
	var done := _device.step(70)
	assert_eq(done.size(), 70)
	assert_eq(queue.submitted, [second] as Array[CommandBuffer])
	assert_eq(done[63].cell, Vector2i(7, 7), "the first buffer's last cell")
	assert_eq(done[64].cell, Vector2i(0, 0), "the second buffer starts over")
	assert_eq(_device.get_step_counts(), 64 + 38 - 6)


func test_asking_for_more_steps_than_are_left_just_finishes() -> void:
	_device.get_queue(GraphicsQueue).submit(_clearing_buffer())
	assert_eq(_device.step(1000).size(), 64)
	assert_eq(_device.step(5).size(), 0)


func test_submitting_while_running_adds_to_the_end() -> void:
	var queue := _device.get_queue(GraphicsQueue)
	queue.submit(_clearing_buffer())
	_device.step(10)
	queue.submit(_clearing_buffer())
	assert_eq(_device.get_step_counts(), 54 + 64)


func test_a_new_texture_is_blank() -> void:
	var texture := _device.create_texture(3, 2)
	assert_eq(texture.pixels.size(), 6)
	for pixel in texture.pixels:
		assert_eq(pixel, Color.TRANSPARENT)


func test_clear_steps_paint_the_board_one_cell_at_a_time() -> void:
	var board: GpuTexture = _device.build().get_object(_framebuffer.texture_id)
	_device.get_queue(GraphicsQueue).submit(_clearing_buffer())
	_device.step(9)
	# Row 0 and the first cell of row 1 are black; the rest is untouched.
	for i in 9:
		assert_eq(board.pixels[i], Color.BLACK)
	assert_eq(board.pixels[9], Color.TRANSPARENT)


func test_clear_uses_its_own_color() -> void:
	var board: GpuTexture = _device.build().get_object(_framebuffer.texture_id)
	var buffer := _graphics_pool.allocate_command_buffer()
	buffer.start_rendering(_framebuffer)
	buffer.bind_pipeline(_pipeline)
	buffer.clear(Color.WHITE)
	buffer.end_rendering()
	_device.get_queue(GraphicsQueue).submit(buffer)
	_device.step(64)
	assert_eq(board.pixels[0], Color.WHITE)
	assert_eq(board.pixels[63], Color.WHITE)


func test_counting_and_listing_steps_paint_nothing() -> void:
	var board: GpuTexture = _device.build().get_object(_framebuffer.texture_id)
	_device.get_queue(GraphicsQueue).submit(_clearing_buffer())
	_device.get_step_counts()
	_device.get_steps()
	assert_eq(board.pixels[0], Color.TRANSPARENT)


func test_every_step_knows_its_command() -> void:
	var buffer := _clearing_buffer(true)
	var steps := _device.plan_steps(buffer)
	assert_true(steps[0].command is ClearCommand)
	assert_true(steps[-1].command is DrawCommand)
	assert_same(steps[0].command, buffer.commands[2])


func test_input_assembly_puts_each_vertex_on_the_belt() -> void:
	var buffer := _clearing_buffer(true)
	_device.get_queue(GraphicsQueue).submit(buffer)
	_device.step(64)  # the clear
	var bind := _device.step()[0]
	var work := bind.work
	assert_not_null(work)
	assert_eq(work.vertices.size(), 0)
	var done := _device.step(3)
	assert_eq(done[0].description, "input assembly: vertex 0")
	assert_eq(work.vertices.size(), 3)
	for i in 3:
		assert_eq(work.vertices[i].vertex_index, i)
		assert_eq(work.vertices[i].attributes, {})


func test_planning_a_draw_puts_nothing_on_the_belt() -> void:
	var steps := _device.plan_steps(_clearing_buffer(true))
	var work: DrawWork = steps[-1].work
	assert_eq(work.vertices.size(), 0)
	assert_null(steps[0].work, "clear steps carry no draw work")


func test_each_draw_gets_its_own_work() -> void:
	var buffer := _clearing_buffer(true)
	buffer.commands.insert(buffer.commands.size() - 1, _draw(3))
	var steps := _device.plan_steps(buffer)
	assert_ne(steps[64].work, steps[-1].work)


func _draw(count: int) -> DrawCommand:
	var draw := DrawCommand.new()
	draw.vertex_count = count
	return draw


## Submits buffer and runs everything up to (not including) its first draw.
func _run_up_to_the_draw(buffer: CommandBuffer) -> DrawWork:
	_device.get_queue(GraphicsQueue).submit(buffer)
	_device.step(64)  # the clear
	return _device.step()[0].work  # vertex input


func test_vertex_shader_places_each_vertex() -> void:
	var work := _run_up_to_the_draw(_clearing_buffer(true))
	_device.step(3)  # input assembly
	_device.step(1)  # vertex shader on vertex 0
	assert_true(work.vertices[0].shaded)
	assert_false(work.vertices[1].shaded)
	# The default StaticDataVertexShader triangle, all white.
	assert_eq(work.vertices[0].position, Vector2(1, 1))
	assert_eq(work.vertices[0].outputs, {0: Color.WHITE})


func test_primitive_assembly_pins_a_triangle_list() -> void:
	var work := _run_up_to_the_draw(_clearing_buffer(true))
	_device.step(3 + 3)  # input assembly, vertex shader
	assert_eq(work.triangles.size(), 0)
	_device.step()
	assert_eq(work.triangles.size(), 1)
	assert_eq(work.triangles[0].vertices.map(func(v: VertexItem) -> int: return v.vertex_index), [0, 1, 2])


func test_primitive_assembly_pins_a_triangle_strip() -> void:
	var square := StaticDataVertexShader.new(
		PackedVector2Array([Vector2(1, 1), Vector2(1, 5), Vector2(5, 1), Vector2(5, 5)]))
	var strip := (PipelineBuilder.new()
		.vertex_input()
		.input_assembly(InputAssemblyStage.Topology.TRIANGLE_STRIP)
		.vertex_shader(square)
		.rasterization()
		.fragment_shader(ColorFragmentShader.new())
		.color_output(_device.build().get_object(_framebuffer.texture_id))
		.build(_device))
	var buffer := _graphics_pool.allocate_command_buffer()
	buffer.start_rendering(_framebuffer)
	buffer.bind_pipeline(strip)
	buffer.draw_vertices(4)
	buffer.end_rendering()
	_device.get_queue(GraphicsQueue).submit(buffer)
	var work: DrawWork = _device.step()[0].work  # vertex input
	_device.step(4 + 4 + 2)  # input assembly, vertex shader, primitive assembly
	assert_eq(work.triangles.size(), 2)
	var corners := func(t: TriangleItem) -> Array: return t.vertices.map(func(v: VertexItem) -> int: return v.vertex_index)
	assert_eq(corners.call(work.triangles[0]), [0, 1, 2])
	assert_eq(corners.call(work.triangles[1]), [1, 2, 3], "each new vertex makes a triangle with the 2 before it")
	assert_same(work.triangles[0].vertices[1], work.triangles[1].vertices[0], "shared corners are the same vertex")
