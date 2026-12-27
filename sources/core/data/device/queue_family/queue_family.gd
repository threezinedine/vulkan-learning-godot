## QueueFamily: a type of gate at the print shop ("Gate type" in the factory story).
## Common base. The subclass says what kind of work the gate accepts:
##   GraphicsQueueFamily - drawing work (and copies, as in Vulkan)
##   TransferQueueFamily - copy work only
##   PresentQueueFamily  - hands finished boards to the exit gate (OutputPort)
##
## Pure data: variables only, no functions.
class_name QueueFamily
extends RefCounted

## Unique id inside SimState. -1 means "not allocated yet".
var id: int = -1

## How many gates (queues) of this family the shop has.
var queue_count: int = 1
