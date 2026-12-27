## RenderState: what the logical device knows while it walks through a command
## buffer: the round of rendering that is open and the pipeline that is bound.
## Commands read it to plan their steps and update it as they are reached.
class_name RenderState
extends RefCounted

## The world, to look objects up by id.
var sim: Simulator

## The framebuffer of the open round, or null outside a round.
var framebuffer: Framebuffer = null

## The pipeline bound last, or null if none yet.
var pipeline: GraphicsPipeline = null


func _init(world: Simulator) -> void:
	sim = world
