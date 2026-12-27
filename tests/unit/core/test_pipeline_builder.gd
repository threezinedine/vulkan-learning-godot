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
	assert_same(builder.rasterization(), builder)


func test_stations_end_up_in_conveyor_order_whatever_the_call_order() -> void:
	var device := _device()
	var board := device.create_texture(8, 8)
	var pipeline := (PipelineBuilder.new()
		.color_output(board)
		.rasterization()
		.vertex_input()
		.input_assembly()
		.build(device))
	var stages := _stages_of(device, pipeline)
	assert_true(stages[0] is VertexInputStage)
	assert_true(stages[1] is InputAssemblyStage)
	assert_true(stages[2] is RasterStage)
	assert_true(stages[3] is ColorOutputStage)


func test_settings_are_stored_on_the_stations() -> void:
	var device := _device()
	var board := device.create_texture(8, 8)
	var pipeline := (PipelineBuilder.new()
		.vertex_input([&"position"])
		.input_assembly(InputAssemblyStage.Topology.TRIANGLE_STRIP)
		.rasterization(RasterStage.CullMode.FRONT, RasterStage.FrontFace.CLOCKWISE)
		.color_output(board)
		.build(device))
	var stages := _stages_of(device, pipeline)
	assert_eq(stages[0].attributes, [&"position"] as Array[StringName])
	assert_eq(stages[1].topology, InputAssemblyStage.Topology.TRIANGLE_STRIP)
	assert_eq(stages[2].cull_mode, RasterStage.CullMode.FRONT)
	assert_eq(stages[2].front_face, RasterStage.FrontFace.CLOCKWISE)
	assert_eq(stages[3].target_texture_id, board.id)


func test_pipeline_and_stations_belong_together() -> void:
	var device := _device()
	var pipeline := (PipelineBuilder.new()
		.vertex_input().input_assembly().rasterization()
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
