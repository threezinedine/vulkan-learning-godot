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

	# The hardware is all still there, plus exactly one new object.
	assert_eq(sim.objects.size(), hardware_count + 1)
	assert_eq(sim.find_all(PhysicalDevice).size(), 1)
	assert_eq(sim.find_all(QueueFamily).size(), 3)
	assert_eq(sim.find_all(MemoryHeap).size(), 2)

	var devices := sim.find_all(LogicalDevice)
	assert_eq(devices.size(), 1)
	assert_same(devices[0], device.logical_device)
	assert_eq(device.logical_device.physical_device_id, gpu.id)
	# The logical device is created after the hardware, so its id comes last.
	assert_eq(devices[0].id, hardware_count + 1)
