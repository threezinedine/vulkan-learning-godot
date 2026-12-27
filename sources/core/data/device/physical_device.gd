## PhysicalDevice: one GPU you could pick ("Sign print shop" in the factory story).
## A discrete GPU is the big print shop down the road; an integrated GPU is the
## small workshop inside the school. It says what kinds of gates (queue families)
## and warehouses (memory heaps) it has.
##
## Pure data: variables only, no functions.
## Validation (the rooster) is always on in this game, so there is no Instance object.
class_name PhysicalDevice
extends RefCounted

enum Kind { DISCRETE, INTEGRATED }

## Unique id inside SimState. -1 means "not allocated yet".
var id: int = -1

## Name shown to the player, e.g. "Big print shop".
var display_name: String = ""

var kind: Kind = Kind.DISCRETE

## Ids of the QueueFamily objects this GPU offers.
var queue_family_ids: Array[int] = []

## Ids of the MemoryHeap objects this GPU offers.
var memory_heap_ids: Array[int] = []
