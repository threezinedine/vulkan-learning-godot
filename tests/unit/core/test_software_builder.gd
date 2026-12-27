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
