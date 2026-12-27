## LogicalDevice: the program's own connection to a GPU ("Foreman Buffalo" in
## the factory story). Unlike the PhysicalDevice, which simply exists, the
## logical device is created by the program, and everything else is made
## through it.
##
## Pure data: variables only, no functions. SoftwareBuilder creates it and
## makes things through it.
class_name LogicalDevice
extends RefCounted

## Unique id inside SimState. -1 means "not allocated yet".
var id: int = -1

## Id of the PhysicalDevice (GPU) this logical device runs on.
var physical_device_id: int = -1

## Ids of the Queue objects (gates) this logical device opened.
var queue_ids: Array[int] = []
