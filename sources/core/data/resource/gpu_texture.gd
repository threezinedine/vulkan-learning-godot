## GpuTexture: a grid sheet the print shop draws on or reads from ("Grid sheet"
## in the factory story), e.g. the 8x8 board. Creating it only describes the
## sheet; it needs shelf space (allocate_memory) before it can be used.
##
## Named GpuTexture because Godot already has a built-in Texture class.
##
## Pure data: variables only, no functions.
class_name GpuTexture
extends RefCounted

## Unique id inside SimState. -1 means "not allocated yet".
var id: int = -1

## Id of the LogicalDevice that created this texture.
var logical_device_id: int = -1

## Size in cells.
var width: int = 0
var height: int = 0

## Id of the MemoryHeap holding it, or -1 while it has no memory yet.
var heap_id: int = -1

## The color of every cell, row by row: cell (x, y) is pixels[y * width + x].
## A new texture is transparent: nothing has been drawn on it yet.
var pixels: PackedColorArray = PackedColorArray()
