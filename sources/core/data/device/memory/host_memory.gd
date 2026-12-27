## HostMemory: the roadside storehouse on the CPU side.
## The CPU can put things here directly; the GPU has to send the horse down the
## road (PCIe) to fetch them, which is slow.
##
## Pure data: variables only, no functions.
class_name HostMemory
extends MemoryHeap
