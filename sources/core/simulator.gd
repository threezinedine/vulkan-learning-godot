## Simulator: the single entry point of the core. Everything outside the core
## (the controller Node, tests) talks to this class only.
##
## For now it only keeps the world's objects and hands out ids. Steps, the
## action queue, the timeline and the processes will be added here one by one.
class_name Simulator
extends RefCounted

## Every data object in the world, by id. Objects refer to each other by these ids.
var objects: Dictionary[int, RefCounted] = {}

## Next id to hand out. Ids start at 1 and only grow, so they stay deterministic.
var next_id: int = 1


## Gives obj a fresh id, stores it and returns the id.
func add(obj: RefCounted) -> int:
	var new_id := next_id
	next_id += 1
	obj.id = new_id
	objects[new_id] = obj
	return new_id


## The object with this id, or null if there is none.
func get_object(object_id: int) -> RefCounted:
	return objects.get(object_id)


## Every object that is an instance of type (a class, e.g. QueueFamily),
## in id order. Subclasses count too: QueueFamily finds all three gate types.
func find_all(type: Object) -> Array[RefCounted]:
	var found: Array[RefCounted] = []
	var ids := objects.keys()
	ids.sort()
	for object_id in ids:
		if is_instance_of(objects[object_id], type):
			found.append(objects[object_id])
	return found


## Builds the starting world used while we develop: the CPU (HostDevice) and
## one discrete GPU with three gate types and two warehouses.
func load_default_world() -> void:
	add(HostDevice.new())

	var gpu := PhysicalDevice.new()
	gpu.display_name = "Big print shop"
	gpu.kind = PhysicalDevice.Kind.DISCRETE

	var main_gate := GraphicsQueueFamily.new()
	main_gate.queue_count = 2
	gpu.queue_family_ids.append(add(main_gate))
	gpu.queue_family_ids.append(add(TransferQueueFamily.new()))
	gpu.queue_family_ids.append(add(PresentQueueFamily.new()))

	var shelves := DeviceLocalMemory.new()
	shelves.capacity = 64
	gpu.memory_heap_ids.append(add(shelves))
	var storehouse := HostMemory.new()
	storehouse.capacity = 16
	gpu.memory_heap_ids.append(add(storehouse))

	add(gpu)
