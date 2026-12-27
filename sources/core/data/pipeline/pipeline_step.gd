## PipelineStep: one step of running a command buffer through the pipeline:
## one station doing one piece of work (one vertex, one triangle, one cell...).
##
## Pure data: variables only, no functions.
class_name PipelineStep
extends RefCounted

## Id of the StageData (station) that works in this step. -1 for steps no
## station does, such as a framebuffer's load and store ops.
var stage_id: int = -1

## Index of the command in the command buffer this step belongs to.
var command_index: int = -1

## Which item the station works on: a vertex index, a triangle number or -1
## when the station works on the whole batch (binding, clearing).
var item_index: int = -1

## The board cell, for steps that work on one cell (fragment, color output).
var cell: Vector2i = Vector2i(-1, -1)

## Short text for the player, e.g. "vertex shader: vertex 2".
var description: String = ""
