## CommandPool: the squirrel's cash-advance envelope. Made by the logical
## device for one kind of gate; command buffers are taken from it, and every
## buffer it hands out goes to that same kind of gate.
##
##     var pool := device.create_command_pool(graphics_queue)
##     var ledger := pool.allocate_command_buffer()
class_name CommandPool
extends RefCounted

## Unique id inside the Simulator. -1 means "not allocated yet".
var id: int = -1

## Id of the LogicalDevice that made this pool.
var logical_device_id: int = -1

## Id of the QueueFamily whose gates accept this pool's buffers.
var queue_family_id: int = -1


## Hands out a new, empty command buffer from this pool.
func allocate_command_buffer() -> CommandBuffer:
	return CommandBuffer.new(self)
