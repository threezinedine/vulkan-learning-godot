extends GutTest
## HardwareBuilder: chaining, where pieces attach, and build().


func test_empty_builder_gives_empty_simulator() -> void:
	var sim := HardwareBuilder.new().build()
	assert_eq(sim.objects.size(), 0)


func test_with_methods_return_the_builder_for_chaining() -> void:
	var builder := HardwareBuilder.new()
	assert_same(builder.with_host(), builder)
	assert_same(builder.with_gpu("Shop"), builder)
	assert_same(builder.with_graphics_queue(), builder)
	assert_same(builder.with_host_memory(8), builder)


func test_queues_and_memory_attach_to_the_last_gpu() -> void:
	var sim := (HardwareBuilder.new()
		.with_gpu("Big print shop", PhysicalDevice.Kind.DISCRETE)
			.with_graphics_queue(2)
			.with_device_local_memory(64)
		.with_gpu("Small workshop", PhysicalDevice.Kind.INTEGRATED)
			.with_graphics_queue()
			.with_transfer_queue()
			.with_shared_memory(32)
		.build())

	var gpus := sim.find_all(PhysicalDevice)
	assert_eq(gpus.size(), 2)
	var big: PhysicalDevice = gpus[0]
	var small: PhysicalDevice = gpus[1]

	assert_eq(big.queue_family_ids.size(), 1)
	var big_gate: QueueFamily = sim.get_object(big.queue_family_ids[0])
	assert_true(big_gate is GraphicsQueueFamily)
	assert_eq(big_gate.queue_count, 2)

	assert_eq(small.kind, PhysicalDevice.Kind.INTEGRATED)
	assert_eq(small.queue_family_ids.size(), 2)
	var small_heap: MemoryHeap = sim.get_object(small.memory_heap_ids[0])
	assert_true(small_heap is SharedMemory)
	assert_eq(small_heap.capacity, 32)


func test_build_hands_out_a_fresh_simulator_each_time() -> void:
	var builder := HardwareBuilder.new().with_host()
	var first := builder.build()
	var second := builder.with_host().with_host().build()
	assert_eq(first.find_all(HostDevice).size(), 1)
	assert_eq(second.find_all(HostDevice).size(), 2)
	assert_ne(first, second)


func test_default_hardware_shape() -> void:
	var sim := HardwareBuilder.default_hardware()
	assert_eq(sim.find_all(HostDevice).size(), 1)
	assert_eq(sim.find_all(PhysicalDevice).size(), 1)
	assert_eq(sim.find_all(QueueFamily).size(), 3)
	assert_eq(sim.find_all(MemoryHeap).size(), 2)
