extends GutTest
## PipelineBuilder: station setup, conveyor order and build through the device.


func _device() -> SoftwareBuilder:
	var hardware := HardwareBuilder.default_hardware()
	return SoftwareBuilder.new(hardware, hardware.find_all(PhysicalDevice)[0])


func _stages_of(device: SoftwareBuilder, pipeline: GraphicsPipeline) -> Array:
	var sim := device.build()
	return pipeline.stage_ids.map(func(stage_id: int) -> RefCounted: return sim.get_object(stage_id))


func test_station_methods_return_the_builder_for_chaining() -> void:
	var builder := PipelineBuilder.new()
	assert_same(builder.vertex_input(), builder)
	assert_same(builder.input_assembly(), builder)
	assert_same(builder.vertex_shader(StaticDataVertexShader.new()), builder)
	assert_same(builder.rasterization(), builder)
	assert_same(builder.fragment_shader(ColorFragmentShader.new()), builder)


func test_stations_end_up_in_conveyor_order_whatever_the_call_order() -> void:
	var device := _device()
	var board := device.create_texture(8, 8)
	var pipeline := (PipelineBuilder.new()
		.color_output(board)
		.fragment_shader(ColorFragmentShader.new())
		.rasterization()
		.vertex_shader(StaticDataVertexShader.new())
		.vertex_input()
		.input_assembly()
		.build(device))
	var stages := _stages_of(device, pipeline)
	assert_true(stages[0] is VertexInputStage)
	assert_true(stages[1] is InputAssemblyStage)
	assert_true(stages[2] is VertexShaderStage)
	assert_true(stages[3] is PrimitiveAssemblyStage, "added by the builder")
	assert_true(stages[4] is ViewportStage)
	assert_true(stages[5] is ScissorStage)
	assert_true(stages[6] is RasterStage)
	assert_true(stages[7] is FragmentShaderStage)
	assert_true(stages[8] is ColorOutputStage)


func test_settings_are_stored_on_the_stations() -> void:
	var device := _device()
	var board := device.create_texture(8, 8)
	var vertex_shader := StaticDataVertexShader.new()
	var fragment_shader := ColorFragmentShader.new(Color.BLUE)
	var pipeline := (PipelineBuilder.new()
		.vertex_input([ShaderVariable.new(0, &"position", TYPE_VECTOR2)])
		.input_assembly(InputAssemblyStage.Topology.TRIANGLE_STRIP)
		.vertex_shader(vertex_shader)
		.viewport(Rect2(2, 2, 4, 4))
		.scissor(Rect2i(0, 0, 4, 8))
		.rasterization(RasterStage.CullMode.FRONT, RasterStage.FrontFace.CLOCKWISE)
		.fragment_shader(fragment_shader)
		.color_output(board)
		.build(device))
	var stages := _stages_of(device, pipeline)
	assert_eq(stages[0].attributes.size(), 1)
	assert_eq(stages[0].attributes[0].name, &"position")
	assert_eq(stages[1].topology, InputAssemblyStage.Topology.TRIANGLE_STRIP)
	assert_same(stages[2].shader, vertex_shader)
	assert_eq(stages[4].rect, Rect2(2, 2, 4, 4))
	assert_eq(stages[5].rect, Rect2i(0, 0, 4, 8))
	assert_eq(stages[6].cull_mode, RasterStage.CullMode.FRONT)
	assert_eq(stages[6].front_face, RasterStage.FrontFace.CLOCKWISE)
	assert_same(stages[7].shader, fragment_shader)
	assert_eq(stages[8].target_texture_id, board.id)
	assert_eq(stages[8].target_size, Vector2i(8, 8))


func test_pipeline_and_stations_belong_together() -> void:
	var device := _device()
	var pipeline := (PipelineBuilder.new()
		.vertex_input().input_assembly()
		.vertex_shader(StaticDataVertexShader.new())
		.rasterization()
		.fragment_shader(ColorFragmentShader.new())
		.color_output(device.create_texture(8, 8))
		.build(device))
	assert_eq(pipeline.logical_device_id, device.logical_device.id)
	for stage in _stages_of(device, pipeline):
		assert_eq(stage.pipeline_id, pipeline.id)
		assert_true(stage.enabled)


func test_missing_station_is_refused() -> void:
	var device := _device()
	var pipeline := PipelineBuilder.new().vertex_input().input_assembly().build(device)
	assert_null(pipeline)
	assert_push_error("a station is not set up")
	assert_eq(device.build().find_all(GraphicsPipeline).size(), 0)
