extends GutTest
## CommandPool and CommandBuffer: made by the device, taken from the pool,
## recording commands in order.


func _device() -> SoftwareBuilder:
	var hardware := HardwareBuilder.default_hardware()
	return SoftwareBuilder.new(hardware, hardware.find_all(PhysicalDevice)[0])


func test_device_makes_the_pool_for_a_queue() -> void:
	var device := _device()
	var queue := device.get_queue(GraphicsQueue)
	var pool := device.create_command_pool(queue)
	assert_eq(pool.logical_device_id, device.logical_device.id)
	assert_eq(pool.queue_family_id, queue.family_id)
	assert_same(device.build().get_object(pool.id), pool)


func test_pool_hands_out_new_empty_buffers() -> void:
	var device := _device()
	var pool := device.create_command_pool(device.get_queue(GraphicsQueue))
	var first := pool.allocate_command_buffer()
	var second := pool.allocate_command_buffer()
	assert_ne(first, second)
	assert_same(first.pool, pool)
	assert_eq(first.commands.size(), 0)


func test_recording_keeps_the_order_and_arguments() -> void:
	var device := _device()
	var buffer := device.create_command_pool(device.get_queue(GraphicsQueue)).allocate_command_buffer()
	buffer.clear(Color.WHITE)
	buffer.draw_vertices(6, 3)
	assert_eq(buffer.commands.size(), 2)
	var clear: ClearCommand = buffer.commands[0]
	var draw: DrawCommand = buffer.commands[1]
	assert_eq(clear.color, Color.WHITE)
	assert_eq(draw.vertex_count, 6)
	assert_eq(draw.first_vertex, 3)


func test_reset_rubs_the_ledger_clean() -> void:
	var device := _device()
	var buffer := device.create_command_pool(device.get_queue(GraphicsQueue)).allocate_command_buffer()
	buffer.clear()
	buffer.reset()
	assert_eq(buffer.commands.size(), 0)
