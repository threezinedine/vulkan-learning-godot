## HostDevice: the application side, i.e. the CPU ("Principal Owl" in the factory story).
## It owns the frames in flight and knows which one it is currently preparing.
##
## Pure data: variables only, no functions. Systems in sources/core/process read and write it.
class_name HostDevice
extends RefCounted

## Unique id inside SimState. -1 means "not allocated yet".
var id: int = -1

## Ids of the FrameSlot objects this host cycles through (2 or 3 frames in flight).
var frame_slot_ids: Array[int] = []

## Index into frame_slot_ids of the frame being prepared right now.
var current_frame: int = 0
