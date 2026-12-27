## MemoryHeap: a warehouse ("Warehouse" in the factory story). Common base.
## The subclass says which kind of warehouse it is:
##   DeviceLocalMemory - shelving inside the print shop (GPU only)
##   SharedMemory      - shelving both sides can reach
##   HostMemory        - the roadside storehouse (CPU side)
##
## Pure data: variables only, no functions.
class_name MemoryHeap
extends RefCounted

## Unique id inside SimState. -1 means "not allocated yet".
var id: int = -1

## Size in game units (cells of shelf space), not real bytes.
var capacity: int = 0

## Space already taken by allocations. Rules check that used <= capacity.
var used: int = 0
