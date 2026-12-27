## Queue: one real gate at the print shop, kept by the frog gatekeeper
## ("Frog gatekeeper" in the factory story). Common base.
## A QueueFamily is a type of gate; a Queue is one gate of that type that the
## logical device has opened. The subclass matches the family:
##   GraphicsQueue <- GraphicsQueueFamily
##   TransferQueue <- TransferQueueFamily
##   PresentQueue  <- PresentQueueFamily
##
## Not pure data: it has submit(), which hands a command buffer to the gate.
## The logical device then works through what was submitted, step by step.
class_name Queue
extends RefCounted

## Unique id inside SimState. -1 means "not allocated yet".
var id: int = -1

## Id of the LogicalDevice that opened this gate.
var logical_device_id: int = -1

## Id of the QueueFamily (gate type) this gate belongs to.
var family_id: int = -1

## Which gate of its family this is: 0, 1, ... up to the family's queue_count - 1.
var index: int = 0

## Command buffers handed in and not finished yet, oldest first.
var submitted: Array[CommandBuffer] = []


## Frog stamps the ledger and lets it through the gate. The buffer must come
## from a pool made for this kind of gate.
func submit(command_buffer: CommandBuffer) -> bool:
	if command_buffer.pool.queue_family_id != family_id:
		push_error("Queue: this command buffer's pool was made for another kind of gate")
		return false
	submitted.append(command_buffer)
	return true
