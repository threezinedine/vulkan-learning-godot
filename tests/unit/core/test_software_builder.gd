extends GutTest
## SoftwareBuilder: creating it creates the logical device on a chosen GPU.


func _first_gpu(sim: Simulator) -> PhysicalDevice:
	return sim.find_all(PhysicalDevice)[0]


func test_creating_the_builder_creates_one_logical_device() -> void:
	var hardware := HardwareBuilder.default_hardware()
	var device := SoftwareBuilder.new(hardware, _first_gpu(hardware))
	assert_eq(hardware.find_all(LogicalDevice).size(), 1)
	assert_same(hardware.find_all(LogicalDevice)[0], device.logical_device)


func test_logical_device_points_to_the_chosen_gpu() -> void:
	var hardware := (HardwareBuilder.new()
		.with_gpu("Big print shop")
		.with_gpu("Small workshop", PhysicalDevice.Kind.INTEGRATED)
		.build())
	var small: PhysicalDevice = hardware.find_all(PhysicalDevice)[1]
	var device := SoftwareBuilder.new(hardware, small)
	assert_eq(device.logical_device.physical_device_id, small.id)


func test_build_returns_the_same_simulator() -> void:
	var hardware := HardwareBuilder.default_hardware()
	var sim := SoftwareBuilder.new(hardware, _first_gpu(hardware)).build()
	assert_same(sim, hardware)


func test_no_queue_types_opens_every_gate_of_the_gpu() -> void:
	# default hardware: graphics x2, transfer x1, present x1
	var hardware := HardwareBuilder.default_hardware()
	var device := SoftwareBuilder.new(hardware, _first_gpu(hardware))
	assert_eq(device.logical_device.queue_ids.size(), 4)
	assert_eq(device.get_queues(Queue).size(), 4)
	assert_eq(hardware.find_all(Queue).size(), 4)


func test_only_requested_gate_types_are_opened() -> void:
	var hardware := HardwareBuilder.default_hardware()
	var device := SoftwareBuilder.new(hardware, _first_gpu(hardware), [GraphicsQueue])
	assert_eq(device.get_queues(GraphicsQueue).size(), 2)
	assert_eq(device.get_queues(TransferQueue).size(), 0)
	assert_null(device.get_queue(PresentQueue))


func test_get_queue_by_type_and_index() -> void:
	var hardware := HardwareBuilder.default_hardware()
	var device := SoftwareBuilder.new(hardware, _first_gpu(hardware))
	var second_main_gate := device.get_queue(GraphicsQueue, 1)
	assert_not_null(second_main_gate)
	assert_eq(second_main_gate.index, 1)
	assert_true(hardware.get_object(second_main_gate.family_id) is GraphicsQueueFamily)
	assert_eq(second_main_gate.logical_device_id, device.logical_device.id)
	assert_null(device.get_queue(GraphicsQueue, 2), "only 2 main gates exist")


func test_queues_know_their_family_and_index() -> void:
	var hardware := HardwareBuilder.default_hardware()
	var device := SoftwareBuilder.new(hardware, _first_gpu(hardware), [TransferQueue, PresentQueue])
	var copy_gate := device.get_queue(TransferQueue)
	var present_gate := device.get_queue(PresentQueue)
	assert_eq(copy_gate.index, 0)
	assert_true(hardware.get_object(copy_gate.family_id) is TransferQueueFamily)
	assert_true(hardware.get_object(present_gate.family_id) is PresentQueueFamily)


func test_each_gate_is_the_queue_subclass_of_its_family() -> void:
	var hardware := HardwareBuilder.default_hardware()
	var device := SoftwareBuilder.new(hardware, _first_gpu(hardware))
	assert_true(device.get_queue(GraphicsQueue) is GraphicsQueue)
	assert_true(device.get_queue(TransferQueue) is TransferQueue)
	assert_true(device.get_queue(PresentQueue) is PresentQueue)
	for queue in device.get_queues(Queue):
		assert_true(queue is Queue, "every gate shares the Queue base")


func test_create_texture_has_no_memory_yet() -> void:
	var hardware := HardwareBuilder.default_hardware()
	var device := SoftwareBuilder.new(hardware, _first_gpu(hardware))
	var texture := device.create_texture(8, 8)
	assert_eq(texture.width, 8)
	assert_eq(texture.height, 8)
	assert_eq(texture.heap_id, -1)
	assert_eq(texture.logical_device_id, device.logical_device.id)


func test_allocate_memory_fails_when_the_heap_is_full() -> void:
	var hardware := HardwareBuilder.default_hardware()
	var device := SoftwareBuilder.new(hardware, _first_gpu(hardware))
	var storehouse: HostMemory = hardware.find_all(HostMemory)[0]  # 16 cells
	assert_true(device.allocate_memory(device.create_texture(4, 4), storehouse))
	var too_big := device.create_texture(2, 2)
	assert_false(device.allocate_memory(too_big, storehouse))
	assert_eq(too_big.heap_id, -1)
	assert_eq(storehouse.used, 16)


func test_free_memory_gives_the_cells_back() -> void:
	var hardware := HardwareBuilder.default_hardware()
	var device := SoftwareBuilder.new(hardware, _first_gpu(hardware))
	var shelves: DeviceLocalMemory = hardware.find_all(DeviceLocalMemory)[0]
	var texture := device.create_texture(8, 8)
	device.allocate_memory(texture, shelves)
	assert_eq(shelves.used, 64)
	assert_true(device.free_memory(texture))
	assert_eq(shelves.used, 0)
	assert_eq(texture.heap_id, -1)


func test_free_memory_twice_is_refused() -> void:
	var hardware := HardwareBuilder.default_hardware()
	var device := SoftwareBuilder.new(hardware, _first_gpu(hardware))
	var texture := device.create_texture(2, 2)
	assert_false(device.free_memory(texture))
	assert_push_error("no memory to free")


func test_destroy_texture_removes_it() -> void:
	var hardware := HardwareBuilder.default_hardware()
	var device := SoftwareBuilder.new(hardware, _first_gpu(hardware))
	var texture := device.create_texture(2, 2)
	var texture_id := texture.id
	assert_true(device.destroy_texture(texture))
	assert_null(hardware.get_object(texture_id))
	assert_eq(hardware.find_all(GpuTexture).size(), 0)


func test_destroy_texture_with_memory_is_refused() -> void:
	var hardware := HardwareBuilder.default_hardware()
	var device := SoftwareBuilder.new(hardware, _first_gpu(hardware))
	var shelves: DeviceLocalMemory = hardware.find_all(DeviceLocalMemory)[0]
	var texture := device.create_texture(2, 2)
	device.allocate_memory(texture, shelves)
	assert_false(device.destroy_texture(texture))
	assert_push_error("free the texture's memory before destroying it")
	assert_not_null(hardware.get_object(texture.id), "still there")
	assert_eq(shelves.used, 4, "its cells are still taken")
