## Queue: one real gate at the print shop, kept by the frog gatekeeper
## ("Frog gatekeeper" in the factory story). Common base.
## A QueueFamily is a type of gate; a Queue is one gate of that type that the
## logical device has opened. The subclass matches the family:
##   GraphicsQueue <- GraphicsQueueFamily
##   TransferQueue <- TransferQueueFamily
##   PresentQueue  <- PresentQueueFamily
##
## Pure data: variables only, no functions.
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
