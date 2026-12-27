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

	var vertex_shader := StaticDataVertexShader.new(
		PackedVector2Array([Vector2(1, 1), Vector2(3.5, 6), Vector2(6, 1)]),
		PackedColorArray([Color.RED, Color.GREEN, Color.BLUE]))
	var fragment_shader := ColorFragmentShader.new(Color.RED)

	var pipeline := (PipelineBuilder.new()
		.vertex_input()
		.input_assembly(InputAssemblyStage.Topology.TRIANGLE_LIST)
		.vertex_shader(vertex_shader)
		.rasterization(RasterStage.CullMode.BACK)
		.fragment_shader(fragment_shader)
		.color_output(texture)
		.build(device))

	var framebuffer := device.create_frame_buffer(8, 8)
	assert_true(framebuffer.link(texture))

	var command_pool := device.create_command_pool(graphic_queue)
	var command_buffer := command_pool.allocate_command_buffer()

	var vertices_count := 3
	var vertex_offset := 0
	command_buffer.start_rendering(framebuffer)
	command_buffer.bind_pipeline(pipeline)
	command_buffer.clear()
	command_buffer.draw_vertices(vertices_count, vertex_offset)
	command_buffer.end_rendering()

	# Recording only writes lines in the ledger: start, bind, clear, draw, end.
	assert_eq(command_buffer.commands.size(), 5)
	assert_true(command_buffer.commands[0] is StartRenderingCommand)
	assert_true(command_buffer.commands[1] is BindPipelineCommand)
	assert_true(command_buffer.commands[2] is ClearCommand)
	assert_true(command_buffer.commands[3] is DrawCommand)
	assert_true(command_buffer.commands[4] is EndRenderingCommand)
	assert_eq(command_buffer.commands[3].vertex_count, 3)
	assert_eq(command_buffer.commands[0].framebuffer_id, framebuffer.id)
	assert_eq(command_pool.queue_family_id, graphic_queue.family_id)

	# Nothing is submitted yet, so the device has nothing to run.
	assert_eq(device.get_step_counts(), 0)

	graphic_queue.submit(command_buffer)

	# check how many steps are needed ?
	var step_count := device.get_step_counts()
	# The triangle turns counter-clockwise on the board, so BACK culling keeps
	# it, and it covers 13 cells:
	#   ........
	#   .#####..
	#   ..###...
	#   ..###...
	#   ...#....
	#   ...#....
	assert_eq(step_count,
		64       # clear: 1 per cell of the 8x8 board
		+ 1      # vertex input: bind the vertices
		+ 3      # input assembly: 1 per vertex (hand it to the shader)
		+ 3      # vertex shader: 1 per vertex
		+ 1      # primitive assembly: 3 shaded vertices -> 1 triangle
		+ 1 + 1  # viewport, scissor: 1 per triangle
		+ 1 + 1  # culling, rasterization: 1 per triangle
		+ 13     # fragment shader: 1 per covered cell
		+ 13)    # color output: 1 per covered cell
	var steps := device.get_steps()
	assert_eq(steps[0].description, "board writer: clear cell (0, 0)")
	assert_eq(steps[65].description, "input assembly: vertex 0")
	assert_eq(steps[68].description, "vertex shader: vertex 0")
	assert_eq(steps[71].description, "primitive assembly: triangle 0")
	assert_eq(steps[-1].cell, Vector2i(3, 5), "the last cell colored is the bottom tip")

	# Nothing has run yet: the board is still blank (transparent).
	assert_eq(texture.pixels.size(), 64)
	assert_eq(texture.pixels[0], Color.TRANSPARENT)

	# Run 1 step, then 63 in a row: the whole board is cleared.
	var first := device.step()
	assert_eq(first.size(), 1)
	assert_eq(first[0].description, "board writer: clear cell (0, 0)")

	# assert first pixel of the texture be cleared
	assert_eq(texture.pixels[0], Color.BLACK, "cell (0, 0) is cleared")
	assert_eq(texture.pixels[1], Color.TRANSPARENT, "cell (1, 0) is not yet")

	var rest_of_clear := device.step(63)
	assert_eq(rest_of_clear.size(), 63)
	assert_eq(rest_of_clear[-1].description, "board writer: clear cell (7, 7)")
	assert_eq(device.get_step_counts(), step_count - 64)

	# assert all pixels are cleared
	for i in texture.pixels.size():
		assert_eq(texture.pixels[i], Color.BLACK, "cell %d is cleared" % i)

	var bind_step := device.step()[0] # vertex input does nothing
	assert_eq(bind_step.description, "vertex input: bind 3 vertices")
	assert_eq(bind_step.work.vertices.size(), 0, "nothing on the belt yet")

	var assembly_step := device.step()[0] # input assembly ->
	# assert the state of some after that input assembly bro
	# Input assembly put vertex 0 on the belt for the vertex shader. With no
	# vertex buffer bound, its number is all it carries.
	assert_eq(assembly_step.description, "input assembly: vertex 0")
	var work := assembly_step.work
	assert_same(work, bind_step.work, "steps of one draw share their work")
	assert_eq(work.vertices.size(), 1)
	assert_eq(work.vertices[0].vertex_index, 0)
	assert_eq(work.vertices[0].instance_index, 0)
	assert_eq(work.vertices[0].attributes, {}, "no vertex buffer, no attributes")

	device.step(2)
	assert_eq(work.vertices.size(), 3, "all 3 vertices wait for the vertex shader")
	assert_eq(work.vertices[2].vertex_index, 2)
	assert_false(work.vertices[0].shaded)

	# Vertex shader: 1 step per vertex places it and gives it its color.
	var shaded := device.step(3)
	assert_eq(shaded[0].description, "vertex shader: vertex 0")
	assert_true(work.vertices[0].shaded)
	assert_eq(work.vertices[0].position, Vector2(1, 1))
	assert_eq(work.vertices[1].position, Vector2(3.5, 6))
	assert_eq(work.vertices[2].position, Vector2(6, 1))
	# Outputs travel by slot location: the shader hands color over at location 0.
	assert_eq(work.vertices[0].outputs, {0: Color.RED})
	assert_eq(work.vertices[1].outputs, {0: Color.GREEN})
	assert_eq(work.vertices[2].outputs, {0: Color.BLUE})
	assert_eq(work.triangles.size(), 0, "not pinned into a triangle yet")

	# Primitive assembly: the 3 shaded vertices become triangle 0.
	var pinned := device.step()[0]
	assert_eq(pinned.description, "primitive assembly: triangle 0")
	assert_eq(work.triangles.size(), 1)
	var triangle := work.triangles[0]
	assert_eq(triangle.triangle_index, 0)
	assert_eq(triangle.vertices.size(), 3)
	assert_same(triangle.vertices[0], work.vertices[0])
	assert_same(triangle.vertices[1], work.vertices[1])
	assert_same(triangle.vertices[2], work.vertices[2])

	device.step()
	# assert the next stage

	# Run the rest: asking for more than is left just finishes, and the
	# finished command buffer leaves the gate.
	var rest := device.step(1000)
	assert_eq(rest.size(), step_count - 64 - 9)
	assert_eq(device.get_step_counts(), 0)
	assert_true(graphic_queue.submitted.is_empty())
	assert_eq(device.step().size(), 0, "nothing left to run")

	# The hardware is all still there, plus the logical device, the gates it
	# opened (2 graphics + 1 transfer + 1 present), the texture, and the
	# pipeline with its 9 stations, the framebuffer and the command pool.
	assert_eq(sim.objects.size(), hardware_count + 1 + 4 + 1 + 1 + 9 + 1 + 1)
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

	# The pipeline has its 9 stations in conveyor order, set up as asked.
	# Viewport and scissor were left out, so they cover the whole board.
	assert_not_null(pipeline)
	assert_eq(pipeline.stage_ids.size(), 9)
	assert_true(sim.get_object(pipeline.stage_ids[0]) is VertexInputStage)
	assert_true(sim.get_object(pipeline.stage_ids[1]) is InputAssemblyStage)
	assert_true(sim.get_object(pipeline.stage_ids[2]) is VertexShaderStage)
	assert_true(sim.get_object(pipeline.stage_ids[3]) is PrimitiveAssemblyStage)
	assert_true(sim.get_object(pipeline.stage_ids[4]) is ViewportStage)
	assert_true(sim.get_object(pipeline.stage_ids[5]) is ScissorStage)
	assert_true(sim.get_object(pipeline.stage_ids[6]) is RasterStage)
	assert_true(sim.get_object(pipeline.stage_ids[7]) is FragmentShaderStage)
	assert_true(sim.get_object(pipeline.stage_ids[8]) is ColorOutputStage)
	assert_eq(sim.get_object(pipeline.stage_ids[4]).rect, Rect2(0, 0, 8, 8))
	assert_eq(sim.get_object(pipeline.stage_ids[5]).rect, Rect2i(0, 0, 8, 8))
	var raster: RasterStage = sim.get_object(pipeline.stage_ids[6])
	assert_eq(raster.cull_mode, RasterStage.CullMode.BACK)
	var output: ColorOutputStage = sim.get_object(pipeline.stage_ids[8])
	assert_eq(output.target_texture_id, texture.id)
	var vertex_station: VertexShaderStage = sim.get_object(pipeline.stage_ids[2])
	var fragment_station: FragmentShaderStage = sim.get_object(pipeline.stage_ids[7])
	assert_same(vertex_station.shader, vertex_shader)
	assert_same(fragment_station.shader, fragment_shader)

	# The shaders are ready-made programs: same input, same output.
	assert_eq(vertex_shader.run(1, {}).position, Vector2(3.5, 6))
	assert_eq(vertex_shader.run(1, {}).values, {0: Color.GREEN})
	assert_eq(fragment_shader.run(Vector2i(3, 3), {}), Color.RED)

	# 3. Clean up in order: free the memory, then destroy the texture.
	var texture_id := texture.id
	assert_true(device.free_memory(texture))
	assert_eq(shelves.used, 0, "the shelving is empty again")
	assert_eq(texture.heap_id, -1)

	assert_true(device.destroy_texture(texture))
	assert_null(sim.get_object(texture_id), "the texture is gone")
	assert_eq(sim.find_all(GpuTexture).size(), 0)
	assert_eq(sim.objects.size(), hardware_count + 1 + 4 + 1 + 9 + 1 + 1, "device, gates, pipeline, framebuffer and pool remain")
