## PipelineStep: one step of running a command buffer through the pipeline:
## one station doing one piece of work (one vertex, one triangle, one cell...).
##
## Pure data: variables only, no functions.
class_name PipelineStep
extends RefCounted

## Id of the StageData (station) that works in this step.
var stage_id: int = -1

## Index of the command in the command buffer this step belongs to.
var command_index: int = -1

## Which item the station works on: a vertex index, a triangle number or -1
## when the station works on the whole batch (binding, clearing).
var item_index: int = -1

## The board cell, for steps that work on one cell (fragment, color output).
var cell: Vector2i = Vector2i(-1, -1)

## Id of the GpuTexture this step draws on (the open round's framebuffer).
var texture_id: int = -1

## The command this step belongs to; it does the step's work.
var command: Command

## For a draw's steps: what is riding the conveyor during that draw. Every
## step of the same draw shares it. null for other steps.
var work: DrawWork = null

## Short text for the player, e.g. "vertex shader: vertex 2".
var description: String = ""
