extends GutTest
## Simulator: ids, lookup and the default world.


func test_add_hands_out_growing_ids() -> void:
	var sim := Simulator.new()
	var a := sim.add(HostDevice.new())
	var b := sim.add(PhysicalDevice.new())
	assert_eq(a, 1)
	assert_eq(b, 2)
	assert_eq(sim.get_object(b).id, 2)


func test_get_object_unknown_id_is_null() -> void:
	var sim := Simulator.new()
	assert_null(sim.get_object(99))


func test_find_all_includes_subclasses() -> void:
	var sim := Simulator.new()
	sim.add(GraphicsQueueFamily.new())
	sim.add(HostMemory.new())
	sim.add(TransferQueueFamily.new())
	assert_eq(sim.find_all(QueueFamily).size(), 2)
	assert_eq(sim.find_all(TransferQueueFamily).size(), 1)
	assert_eq(sim.find_all(MemoryHeap).size(), 1)


func test_default_world() -> void:
	var sim := Simulator.new()
	sim.load_default_world()
	assert_eq(sim.find_all(HostDevice).size(), 1)

	var gpus := sim.find_all(PhysicalDevice)
	assert_eq(gpus.size(), 1)
	var gpu: PhysicalDevice = gpus[0]
	assert_eq(gpu.queue_family_ids.size(), 3)
	assert_eq(gpu.memory_heap_ids.size(), 2)

	# Every id the GPU points to resolves to the right kind of object.
	for family_id in gpu.queue_family_ids:
		assert_true(sim.get_object(family_id) is QueueFamily)
	for heap_id in gpu.memory_heap_ids:
		assert_true(sim.get_object(heap_id) is MemoryHeap)


func test_two_default_worlds_are_identical() -> void:
	var first := Simulator.new()
	var second := Simulator.new()
	first.load_default_world()
	second.load_default_world()
	assert_eq(first.objects.keys(), second.objects.keys())
	for object_id in first.objects:
		assert_eq(first.objects[object_id].get_script(), second.objects[object_id].get_script())
