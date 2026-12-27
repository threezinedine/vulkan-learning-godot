extends GutTest
## device.plan_steps: every step a command buffer takes, station by station.
##
## The default StaticDataVertexShader triangle (1,1) (3.5,6) (6,1) turns
## counter-clockwise on the 8x8 board and covers 13 cells, so one draw of it is
##   1 bind + 3 input assembly + 3 vertex shader + 1 primitive assembly
##   + 1 viewport + 1 scissor + 1 cull + 1 raster
##   + 13 fragment + 13 color output = 38 steps (12 before the cells).

var _device: SoftwareBuilder
var _board: GpuTexture
var _framebuffer: Framebuffer
var _buffer: CommandBuffer


func before_each() -> void:
	var hardware := HardwareBuilder.default_hardware()
	_device = SoftwareBuilder.new(hardware, hardware.find_all(PhysicalDevice)[0])
	_board = _device.create_texture(8, 8)
	_framebuffer = _device.create_frame_buffer(8, 8)
	_framebuffer.link(_board)
	_buffer = _device.create_command_pool(_device.get_queue(GraphicsQueue)).allocate_command_buffer()


func _builder(shader: VertexShader = StaticDataVertexShader.new()) -> PipelineBuilder:
	return (PipelineBuilder.new()
		.vertex_input().input_assembly()
		.vertex_shader(shader)
		.rasterization()
		.fragment_shader(ColorFragmentShader.new())
		.color_output(_board))


## Wraps the recorded commands in a round of rendering into the 8x8
## framebuffer with pipeline bound first, then counts.
func _count(pipeline: GraphicsPipeline) -> int:
	return _plan(pipeline).size()


func _plan(pipeline: GraphicsPipeline) -> Array[PipelineStep]:
	var start := StartRenderingCommand.new()
	start.framebuffer_id = _framebuffer.id
	_buffer.commands.push_front(_bind(pipeline))
	_buffer.commands.push_front(start)
	_buffer.end_rendering()
	return _device.plan_steps(_buffer)


func _bind(pipeline: GraphicsPipeline) -> BindPipelineCommand:
	var bind := BindPipelineCommand.new()
	bind.pipeline_id = pipeline.id
	return bind


func test_empty_buffer_takes_no_steps() -> void:
	assert_eq(_device.plan_steps(_buffer).size(), 0)


func test_bind_takes_no_steps() -> void:
	assert_eq(_count(_builder().build(_device)), 0)


func test_clear_takes_one_step_per_cell() -> void:
	_buffer.clear()
	var steps := _plan(_builder().build(_device))
	assert_eq(steps.size(), 64)
	assert_eq(steps[0].cell, Vector2i(0, 0))
	assert_eq(steps[8].cell, Vector2i(0, 1), "row by row")
	assert_eq(steps[63].cell, Vector2i(7, 7))


func test_clear_or_draw_without_a_bound_pipeline_is_refused() -> void:
	_buffer.start_rendering(_framebuffer)
	_buffer.clear()
	_buffer.end_rendering()
	assert_eq(_device.plan_steps(_buffer).size(), 0)
	assert_push_error("bind a pipeline before clearing or drawing")


func test_one_triangle_counts_every_vertex_triangle_and_cell() -> void:
	_buffer.draw_vertices(3)
	assert_eq(_count(_builder().build(_device)), 38)


func test_steps_follow_conveyor_order() -> void:
	_buffer.draw_vertices(3)
	var descriptions := _plan(_builder().build(_device)).map(
		func(step: PipelineStep) -> String: return step.description)
	assert_eq(descriptions.slice(0, 12), [
		"vertex input: bind 3 vertices",
		"input assembly: vertex 0",
		"input assembly: vertex 1",
		"input assembly: vertex 2",
		"vertex shader: vertex 0",
		"vertex shader: vertex 1",
		"vertex shader: vertex 2",
		"primitive assembly: triangle 0",
		"viewport: triangle 0",
		"scissor: triangle 0",
		"culling: triangle 0",
		"rasterization: triangle 0",
	])
	assert_eq(descriptions[12], "fragment shader: cell (1, 1)")
	assert_eq(descriptions[25], "color output: cell (1, 1)")


func test_each_step_names_its_station() -> void:
	_buffer.draw_vertices(3)
	var steps := _plan(_builder().build(_device))
	var sim := _device.build()
	assert_true(sim.get_object(steps[0].stage_id) is VertexInputStage)
	assert_true(sim.get_object(steps[1].stage_id) is InputAssemblyStage)
	assert_eq(steps[1].item_index, 0)
	assert_true(sim.get_object(steps[4].stage_id) is VertexShaderStage)
	assert_eq(steps[4].item_index, 0)
	assert_true(sim.get_object(steps[7].stage_id) is PrimitiveAssemblyStage)
	assert_eq(steps[7].item_index, 0, "triangle 0")
	assert_true(sim.get_object(steps[-1].stage_id) is ColorOutputStage)
	assert_eq(steps[-1].cell, Vector2i(3, 5))


func test_steps_add_up_over_commands() -> void:
	_buffer.clear()
	_buffer.draw_vertices(3)
	_buffer.draw_vertices(3)
	var steps := _plan(_builder().build(_device))
	assert_eq(steps.size(), 64 + 38 + 38)
	# Commands 0 and 1 are start rendering and the bind: no steps.
	assert_eq(steps[0].command_index, 2)
	assert_eq(steps[64].command_index, 3)
	assert_eq(steps[-1].command_index, 4)


func test_culled_triangle_stops_before_rasterization() -> void:
	_buffer.draw_vertices(3)
	# The triangle turns counter-clockwise, so with clockwise as the front
	# it faces away and BACK culling throws it out.
	var pipeline := (_builder()
		.rasterization(RasterStage.CullMode.BACK, RasterStage.FrontFace.CLOCKWISE)
		.build(_device))
	assert_eq(_count(pipeline), 1 + 3 + 3 + 1 + 1 + 1 + 1)


func test_front_facing_triangle_survives_back_culling() -> void:
	_buffer.draw_vertices(3)
	var pipeline := _builder().rasterization(RasterStage.CullMode.BACK).build(_device)
	assert_eq(_count(pipeline), 38)


func test_scissor_cuts_cells_away() -> void:
	_buffer.draw_vertices(3)
	# Only rows 0-2 are left: 5 cells in row 1 and 3 in row 2.
	var pipeline := _builder().scissor(Rect2i(0, 0, 8, 3)).build(_device)
	assert_eq(_count(pipeline), 12 + 8 + 8)


func test_half_size_viewport_shrinks_the_triangle() -> void:
	_buffer.draw_vertices(3)
	# Mapped onto the top-left 4x4 cells, the triangle covers 6 cells.
	var pipeline := _builder().viewport(Rect2(0, 0, 4, 4)).build(_device)
	assert_eq(_count(pipeline), 12 + 6 + 6)


func test_triangle_strip_makes_a_triangle_per_extra_vertex() -> void:
	_buffer.draw_vertices(4)
	var square := StaticDataVertexShader.new(
		PackedVector2Array([Vector2(1, 1), Vector2(1, 5), Vector2(5, 1), Vector2(5, 5)]))
	var pipeline := (_builder(square)
		.input_assembly(InputAssemblyStage.Topology.TRIANGLE_STRIP)
		.build(_device))
	# 2 triangles, 10 cells each (the cells on the shared edge count twice).
	assert_eq(_count(pipeline),
		1 + 4 + 4 + 2 + 2 + 2 + 2 + 2 + 20 + 20)


func test_switched_off_station_takes_no_steps() -> void:
	_buffer.draw_vertices(3)
	var pipeline := _builder().build(_device)
	var viewport: ViewportStage = pipeline.stages[4]
	viewport.enabled = false
	assert_eq(_count(pipeline), 37)


func test_stages_match_stage_ids() -> void:
	var pipeline := _builder().build(_device)
	var sim := _device.build()
	assert_eq(pipeline.stages.size(), pipeline.stage_ids.size())
	for i in pipeline.stages.size():
		assert_same(pipeline.stages[i], sim.get_object(pipeline.stage_ids[i]))
