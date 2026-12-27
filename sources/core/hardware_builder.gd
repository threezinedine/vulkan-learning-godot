## HardwareBuilder: builds the hardware of a Simulator step by step (builder
## design pattern): the CPU (HostDevice), GPUs, their queue families and memory
## heaps, i.e. what exists before the program creates anything. A separate
## software builder will later create the logical device, pick queues, etc.
##
## Every with_* method adds one piece and returns the builder itself, so calls
## can be chained. Queue and memory methods attach to the GPU added last.
## Wrap a multi-line chain in parentheses:
##
##     var sim := (HardwareBuilder.new()
##         .with_host()
##         .with_gpu("Big print shop", PhysicalDevice.Kind.DISCRETE)
##             .with_graphics_queue(2)
##             .with_device_local_memory(64)
##         .build())
class_name HardwareBuilder
extends RefCounted

## The simulator being filled in. Handed out by build().
var _sim := Simulator.new()

## The GPU that queue and memory methods attach to (the last one added).
var _current_gpu: PhysicalDevice = null


## Adds the CPU side (HostDevice).
func with_host() -> HardwareBuilder:
	_sim.add(HostDevice.new())
	return self


## Adds a GPU. Following queue and memory calls attach to it.
func with_gpu(display_name: String, kind: PhysicalDevice.Kind = PhysicalDevice.Kind.DISCRETE) -> HardwareBuilder:
	var gpu := PhysicalDevice.new()
	gpu.display_name = display_name
	gpu.kind = kind
	_sim.add(gpu)
	_current_gpu = gpu
	return self


## Adds a gate type that accepts drawing work, with queue_count gates.
func with_graphics_queue(queue_count: int = 1) -> HardwareBuilder:
	return _add_queue_family(GraphicsQueueFamily.new(), queue_count)


## Adds a gate type for copy work only.
func with_transfer_queue(queue_count: int = 1) -> HardwareBuilder:
	return _add_queue_family(TransferQueueFamily.new(), queue_count)


## Adds a gate type that hands finished boards to the exit gate.
func with_present_queue(queue_count: int = 1) -> HardwareBuilder:
	return _add_queue_family(PresentQueueFamily.new(), queue_count)


## Adds shelving inside the print shop (GPU only).
func with_device_local_memory(capacity: int) -> HardwareBuilder:
	return _add_memory_heap(DeviceLocalMemory.new(), capacity)


## Adds shelving that both the CPU and the GPU reach.
func with_shared_memory(capacity: int) -> HardwareBuilder:
	return _add_memory_heap(SharedMemory.new(), capacity)


## Adds the roadside storehouse on the CPU side.
func with_host_memory(capacity: int) -> HardwareBuilder:
	return _add_memory_heap(HostMemory.new(), capacity)


## Hands out the finished simulator. Use a new builder for the next one.
func build() -> Simulator:
	var result := _sim
	_sim = Simulator.new()
	_current_gpu = null
	return result


## The starting hardware used while we develop: the CPU and one discrete GPU with
## three gate types, fast shelving and a roadside storehouse.
static func default_hardware() -> Simulator:
	return (HardwareBuilder.new()
		.with_host()
		.with_gpu("Big print shop", PhysicalDevice.Kind.DISCRETE)
			.with_graphics_queue(2)
			.with_transfer_queue()
			.with_present_queue()
			.with_device_local_memory(64)
			.with_host_memory(16)
		.build())


func _add_queue_family(family: QueueFamily, queue_count: int) -> HardwareBuilder:
	if _current_gpu == null:
		push_error("HardwareBuilder: call with_gpu() before adding a queue")
		return self
	family.queue_count = queue_count
	_current_gpu.queue_family_ids.append(_sim.add(family))
	return self


func _add_memory_heap(heap: MemoryHeap, capacity: int) -> HardwareBuilder:
	if _current_gpu == null:
		push_error("HardwareBuilder: call with_gpu() before adding memory")
		return self
	heap.capacity = capacity
	_current_gpu.memory_heap_ids.append(_sim.add(heap))
	return self
