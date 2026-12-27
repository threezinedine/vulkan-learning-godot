## DeviceLocalMemory: the shelving inside the print shop.
## Fastest for the GPU; the CPU cannot reach it, so data has to be carried in
## by the horse (a copy from a staging buffer).
##
## Pure data: variables only, no functions.
class_name DeviceLocalMemory
extends MemoryHeap
