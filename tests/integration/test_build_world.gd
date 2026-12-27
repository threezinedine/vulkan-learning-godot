extends GutTest
## The full build chain: hardware first, then the software created on top of it.


func test_hardware_then_software() -> void:
	# 1. Hardware: what exists before the program does anything.
	var hardware := (HardwareBuilder.new()
		.with_host()
		.with_gpu("Big print shop", PhysicalDevice.Kind.DISCRETE)
			.with_graphics_queue(2)
			.with_transfer_queue()
			.with_present_queue()
			.with_device_local_memory(64)
			.with_host_memory(16)
		.build())
	var hardware_count := hardware.objects.size()

	# 2. Software: what the program creates. Creating the builder on a GPU
	#    creates the logical device; later things are made through it.
	var gpu: PhysicalDevice = hardware.find_all(PhysicalDevice)[0]
	var device := SoftwareBuilder.new(hardware, gpu)
	var sim := device.build()
	var transfer_queue := device.get_queue(TransferQueue)
	var graphic_queue := device.get_queue(GraphicsQueue)
	var present_queue := device.get_queue(PresentQueue)

	var texture := device.create_texture(8, 8)
	var shelves: DeviceLocalMemory = sim.find_all(DeviceLocalMemory)[0]
	var allocated := device.allocate_memory(texture, shelves)

	var pipeline := (PipelineBuilder.new()
		.vertex_input()
		.input_assembly(InputAssemblyStage.Topology.TRIANGLE_LIST)
		.rasterization(RasterStage.CullMode.BACK)
		.color_output(texture)
		.build(device))

	# The hardware is all still there, plus the logical device, the gates it
	# opened (2 graphics + 1 transfer + 1 present), the texture, and the
	# pipeline with its 4 stations.
	assert_eq(sim.objects.size(), hardware_count + 1 + 4 + 1 + 1 + 4)
	assert_eq(sim.find_all(PhysicalDevice).size(), 1)
	assert_eq(sim.find_all(QueueFamily).size(), 3)
	assert_eq(sim.find_all(MemoryHeap).size(), 2)

	var devices := sim.find_all(LogicalDevice)
	assert_eq(devices.size(), 1)
	assert_same(devices[0], device.logical_device)
	assert_eq(device.logical_device.physical_device_id, gpu.id)
	# The logical device is created after the hardware, so its id comes last.
	assert_eq(devices[0].id, hardware_count + 1)

	# Gates are retrieved by type through the device.
	assert_eq(device.logical_device.queue_ids.size(), 4)
	assert_true(transfer_queue is TransferQueue)
	assert_true(graphic_queue is GraphicsQueue)
	assert_true(present_queue is PresentQueue)
	assert_true(sim.get_object(transfer_queue.family_id) is TransferQueueFamily)
	assert_true(sim.get_object(graphic_queue.family_id) is GraphicsQueueFamily)
	assert_true(sim.get_object(present_queue.family_id) is PresentQueueFamily)

	# The 8x8 texture took 64 cells of the 64-cell shelving.
	assert_true(allocated)
	assert_eq(texture.heap_id, shelves.id)
	assert_eq(shelves.used, 64)

	# The pipeline has its 4 stations in conveyor order, set up as asked.
	assert_not_null(pipeline)
	assert_eq(pipeline.stage_ids.size(), 4)
	assert_true(sim.get_object(pipeline.stage_ids[0]) is VertexInputStage)
	assert_true(sim.get_object(pipeline.stage_ids[1]) is InputAssemblyStage)
	assert_true(sim.get_object(pipeline.stage_ids[2]) is RasterStage)
	assert_true(sim.get_object(pipeline.stage_ids[3]) is ColorOutputStage)
	var raster: RasterStage = sim.get_object(pipeline.stage_ids[2])
	assert_eq(raster.cull_mode, RasterStage.CullMode.BACK)
	var output: ColorOutputStage = sim.get_object(pipeline.stage_ids[3])
	assert_eq(output.target_texture_id, texture.id)

	# 3. Clean up in order: free the memory, then destroy the texture.
	var texture_id := texture.id
	assert_true(device.free_memory(texture))
	assert_eq(shelves.used, 0, "the shelving is empty again")
	assert_eq(texture.heap_id, -1)

	assert_true(device.destroy_texture(texture))
	assert_null(sim.get_object(texture_id), "the texture is gone")
	assert_eq(sim.find_all(GpuTexture).size(), 0)
	assert_eq(sim.objects.size(), hardware_count + 1 + 4 + 1 + 4, "device, gates and pipeline remain")
