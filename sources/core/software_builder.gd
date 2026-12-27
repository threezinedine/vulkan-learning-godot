## SoftwareBuilder: the program's hand on one GPU. Creating it creates the
## logical device and opens its gates (queues); later its create_* methods make
## things through that device (command pools, buffers, ...), each returning the
## object it made.
##
##     var hardware := HardwareBuilder.default_hardware()
##     var gpu: PhysicalDevice = hardware.find_all(PhysicalDevice)[0]
##     var device := SoftwareBuilder.new(hardware, gpu, [GraphicsQueue])
##     var main_gate: GraphicsQueue = device.get_queue(GraphicsQueue)
##     # later: var pool := device.create_command_pool(...)
##     var sim := device.build()
##
## The LogicalDevice and Queue data objects stay pure data; the functions live here.
class_name SoftwareBuilder
extends RefCounted

## The logical device this builder created and works through.
var logical_device: LogicalDevice

## The simulator being filled in, with its hardware already in place.
var _sim: Simulator

## Steps of the command buffer being run right now (the oldest one submitted),
## worked out when the device first reaches it.
var _current_steps: Array[PipelineStep] = []

## How many of _current_steps have run already.
var _current_done: int = 0


## Creates the logical device on physical_device, which must belong to hardware,
## and opens every gate of the requested kinds (e.g. [GraphicsQueue]).
## An empty queue_types opens every gate the GPU has.
func _init(hardware: Simulator, physical_device: PhysicalDevice, queue_types: Array = []) -> void:
	_sim = hardware
	if hardware.get_object(physical_device.id) != physical_device:
		push_error("SoftwareBuilder: physical_device is not part of this hardware")
	logical_device = LogicalDevice.new()
	logical_device.physical_device_id = physical_device.id
	_sim.add(logical_device)
	_open_queues(physical_device, queue_types)


## The index-th gate of the given kind (e.g. GraphicsQueue), or null if the
## device did not open such a gate.
func get_queue(queue_type: Object, index: int = 0) -> Queue:
	var queues := get_queues(queue_type)
	if index < 0 or index >= queues.size():
		return null
	return queues[index]


## Every gate of the given kind that the device opened, in order. Pass Queue to
## get all of them.
func get_queues(queue_type: Object) -> Array[Queue]:
	var found: Array[Queue] = []
	for queue_id in logical_device.queue_ids:
		var queue: Queue = _sim.get_object(queue_id)
		if is_instance_of(queue, queue_type):
			found.append(queue)
	return found


## Creates a width x height texture. It has no memory yet: call allocate_memory.
func create_texture(width: int, height: int) -> GpuTexture:
	var texture := GpuTexture.new()
	texture.logical_device_id = logical_device.id
	texture.width = width
	texture.height = height
	_sim.add(texture)
	return texture


## Gives texture width * height cells of space on heap, which must belong to
## this device's GPU. Returns false (and changes nothing) if it does not fit.
func allocate_memory(texture: GpuTexture, heap: MemoryHeap) -> bool:
	var gpu: PhysicalDevice = _sim.get_object(logical_device.physical_device_id)
	if not gpu.memory_heap_ids.has(heap.id):
		push_error("SoftwareBuilder: heap is not part of this device's GPU")
		return false
	if texture.heap_id != -1:
		push_error("SoftwareBuilder: texture already has memory")
		return false
	var size: int = texture.width * texture.height
	if heap.used + size > heap.capacity:
		return false
	heap.used += size
	texture.heap_id = heap.id
	return true


## Gives the texture's cells back to its heap. Returns false if it had no memory.
func free_memory(texture: GpuTexture) -> bool:
	if texture.heap_id == -1:
		push_error("SoftwareBuilder: texture has no memory to free")
		return false
	var heap: MemoryHeap = _sim.get_object(texture.heap_id)
	heap.used -= texture.width * texture.height
	texture.heap_id = -1
	return true


## Removes the texture from the world. Its memory must be freed first, so no
## shelf space is lost. Returns false (and keeps it) if it still has memory.
func destroy_texture(texture: GpuTexture) -> bool:
	if texture.heap_id != -1:
		push_error("SoftwareBuilder: free the texture's memory before destroying it")
		return false
	return _sim.remove(texture.id)


## Creates a graphics pipeline from its stations, given in conveyor order.
## Usually called by PipelineBuilder.build().
func create_graphics_pipeline(stages: Array[StageData]) -> GraphicsPipeline:
	var pipeline := GraphicsPipeline.new()
	pipeline.logical_device_id = logical_device.id
	_sim.add(pipeline)
	for stage in stages:
		stage.pipeline_id = pipeline.id
		pipeline.stage_ids.append(_sim.add(stage))
		pipeline.stages.append(stage)
	return pipeline


## Makes an empty framebuffer of width x height cells; link a texture into it.
func create_frame_buffer(width: int, height: int) -> Framebuffer:
	var framebuffer := Framebuffer.new()
	framebuffer.logical_device_id = logical_device.id
	framebuffer.width = width
	framebuffer.height = height
	_sim.add(framebuffer)
	return framebuffer


## Makes a command pool whose buffers go to the same kind of gate as queue.
func create_command_pool(queue: Queue) -> CommandPool:
	var pool := CommandPool.new()
	pool.logical_device_id = logical_device.id
	pool.queue_family_id = queue.family_id
	_sim.add(pool)
	return pool


## Every step command_buffer takes, in order. Clears and draws must sit
## between start_rendering and end_rendering, and run on the pipeline bound
## before them; they draw into the framebuffer's linked texture.
func plan_steps(command_buffer: CommandBuffer) -> Array[PipelineStep]:
	var steps: Array[PipelineStep] = []
	var pipeline: GraphicsPipeline = null
	var framebuffer: Framebuffer = null
	var store_op := CommandBuffer.StoreOp.DONT_CARE
	for command_index in command_buffer.commands.size():
		var command := command_buffer.commands[command_index]
		if command is StartRenderingCommand:
			if framebuffer != null:
				push_error("SoftwareBuilder: end_rendering before starting again")
				return []
			framebuffer = _sim.get_object(command.framebuffer_id)
			if framebuffer.texture_id == -1:
				push_error("SoftwareBuilder: link a texture into the framebuffer before rendering")
				return []
			store_op = command.store_op
			match command.load_op:
				CommandBuffer.LoadOp.LOAD:
					steps.append_array(_every_cell(framebuffer, command_index, "load op: fetch cell %s"))
				CommandBuffer.LoadOp.CLEAR:
					steps.append_array(_every_cell(framebuffer, command_index, "load op: clear cell %s"))
		elif command is EndRenderingCommand:
			if framebuffer == null:
				push_error("SoftwareBuilder: end_rendering without start_rendering")
				return []
			if store_op == CommandBuffer.StoreOp.STORE:
				steps.append_array(_every_cell(framebuffer, command_index, "store op: write out cell %s"))
			framebuffer = null
		elif command is BindPipelineCommand:
			pipeline = _sim.get_object(command.pipeline_id)
		elif framebuffer == null:
			push_error("SoftwareBuilder: clear and draw only between start_rendering and end_rendering")
			return []
		elif pipeline == null:
			push_error("SoftwareBuilder: bind a pipeline before clearing or drawing")
			return []
		elif command is ClearCommand:
			steps.append_array(pipeline.plan_clear(command_index, Vector2i(framebuffer.width, framebuffer.height)))
		elif command is DrawCommand:
			steps.append_array(pipeline.plan_draw(command, command_index))
		else:
			push_error("SoftwareBuilder: no steps for %s" % command.get_script().get_global_name())
	if framebuffer != null:
		push_error("SoftwareBuilder: the command buffer never calls end_rendering")
	return steps


## The steps still to run for everything submitted to this device's queues:
## queue by queue, oldest command buffer first.
func get_steps() -> Array[PipelineStep]:
	var steps: Array[PipelineStep] = []
	var first := true
	for queue in _queues():
		for command_buffer in queue.submitted:
			if first:
				steps.append_array(_current_plan(command_buffer).slice(_current_done))
				first = false
			else:
				steps.append_array(plan_steps(command_buffer))
	return steps


## How many steps are still to run for everything submitted.
func get_step_counts() -> int:
	return get_steps().size()


## Runs the next count steps (just 1 by default) and returns them. Stops early
## when everything submitted is finished; a finished command buffer leaves its
## queue.
func step(count: int = 1) -> Array[PipelineStep]:
	var done: Array[PipelineStep] = []
	while done.size() < count:
		var queue := _first_busy_queue()
		if queue == null:
			break
		var steps := _current_plan(queue.submitted[0])
		if _current_done < steps.size():
			done.append(steps[_current_done])
			_current_done += 1
		if _current_done >= steps.size():
			queue.submitted.pop_front()
			_current_steps = []
			_current_done = 0
	return done


## Hands out the finished simulator.
func build() -> Simulator:
	return _sim


func _open_queues(physical_device: PhysicalDevice, queue_types: Array) -> void:
	var opened_types: Array = []
	for family_id in physical_device.queue_family_ids:
		var family: QueueFamily = _sim.get_object(family_id)
		var queue_type := _queue_type_for(family)
		if not queue_types.is_empty() and not queue_types.has(queue_type):
			continue
		opened_types.append(queue_type)
		for i in family.queue_count:
			var queue: Queue = queue_type.new()
			queue.logical_device_id = logical_device.id
			queue.family_id = family.id
			queue.index = i
			logical_device.queue_ids.append(_sim.add(queue))
	for queue_type in queue_types:
		if not opened_types.has(queue_type):
			push_error("SoftwareBuilder: the GPU has no gate family for the requested queue type")


## Which Queue subclass a gate of this family is.
func _queue_type_for(family: QueueFamily) -> GDScript:
	if family is GraphicsQueueFamily:
		return GraphicsQueue
	if family is TransferQueueFamily:
		return TransferQueue
	if family is PresentQueueFamily:
		return PresentQueue
	return Queue


## This device's queues, in the order they were opened.
func _queues() -> Array[Queue]:
	var queues: Array[Queue] = []
	for queue_id in logical_device.queue_ids:
		queues.append(_sim.get_object(queue_id))
	return queues


func _first_busy_queue() -> Queue:
	for queue in _queues():
		if not queue.submitted.is_empty():
			return queue
	return null


## Steps of the command buffer being run now, worked out the first time.
func _current_plan(command_buffer: CommandBuffer) -> Array[PipelineStep]:
	if _current_steps.is_empty() and _current_done == 0:
		_current_steps = plan_steps(command_buffer)
	return _current_steps


## One step per cell of framebuffer, row by row, done by no station.
func _every_cell(framebuffer: Framebuffer, command_index: int, description: String) -> Array[PipelineStep]:
	var steps: Array[PipelineStep] = []
	for y in framebuffer.height:
		for x in framebuffer.width:
			var cell_step := PipelineStep.new()
			cell_step.command_index = command_index
			cell_step.cell = Vector2i(x, y)
			cell_step.description = description % cell_step.cell
			steps.append(cell_step)
	return steps
