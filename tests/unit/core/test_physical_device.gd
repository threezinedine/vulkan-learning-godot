extends GutTest
## PhysicalDevice, its queue families and memory heaps: the kind of each object
## is its class (subclass), not an enum field.


func test_physical_device_defaults() -> void:
	var gpu := PhysicalDevice.new()
	assert_eq(gpu.id, -1)
	assert_eq(gpu.queue_family_ids, [] as Array[int])
	assert_eq(gpu.memory_heap_ids, [] as Array[int])


func test_memory_heap_subclasses_share_the_base_fields() -> void:
	for heap: MemoryHeap in [DeviceLocalMemory.new(), SharedMemory.new(), HostMemory.new()]:
		assert_true(heap is MemoryHeap)
		assert_eq(heap.capacity, 0)
		assert_eq(heap.used, 0)


func test_memory_heap_kind_is_told_by_its_class() -> void:
	var heap: MemoryHeap = HostMemory.new()
	assert_true(heap is HostMemory)
	assert_false(heap is DeviceLocalMemory)
	assert_false(heap is SharedMemory)


func test_queue_family_subclasses_share_the_base_fields() -> void:
	for family: QueueFamily in [GraphicsQueueFamily.new(), TransferQueueFamily.new(), PresentQueueFamily.new()]:
		assert_true(family is QueueFamily)
		assert_eq(family.queue_count, 1)


func test_gpu_links_families_and_heaps_by_id() -> void:
	# A tiny "big print shop": a main gate, a copy gate, a present gate,
	# fast shelving inside and a roadside storehouse.
	var objects := {}
	var next_id := 1
	var families: Array[QueueFamily] = [GraphicsQueueFamily.new(), TransferQueueFamily.new(), PresentQueueFamily.new()]
	var heaps: Array[MemoryHeap] = [DeviceLocalMemory.new(), HostMemory.new()]

	var gpu := PhysicalDevice.new()
	gpu.display_name = "Big print shop"
	for family in families:
		family.id = next_id
		next_id += 1
		objects[family.id] = family
		gpu.queue_family_ids.append(family.id)
	families[0].queue_count = 2
	for heap in heaps:
		heap.id = next_id
		next_id += 1
		objects[heap.id] = heap
		gpu.memory_heap_ids.append(heap.id)

	# Follow the ids back to the objects, the way systems will.
	var graphics_gates := 0
	for family_id in gpu.queue_family_ids:
		var family: QueueFamily = objects[family_id]
		if family is GraphicsQueueFamily:
			graphics_gates += family.queue_count
	assert_eq(graphics_gates, 2)

	var cpu_reachable := gpu.memory_heap_ids.filter(
		func(heap_id: int) -> bool: return objects[heap_id] is HostMemory or objects[heap_id] is SharedMemory)
	assert_eq(cpu_reachable.size(), 1)
