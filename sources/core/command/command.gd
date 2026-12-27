## Command: one line in a squirrel's ledger (a recorded GPU command).
## Common base; the subclass says which command it is, holds its arguments
## and knows its own steps:
##   StartRenderingCommand - open a round of drawing into a framebuffer
##   EndRenderingCommand   - close it
##   BindPipelineCommand   - choose the pipeline the next commands run on
##   ClearCommand          - wipe the board to one color, one cell per step
##   DrawCommand           - send vertices down the conveyor
##
## The logical device runs a command buffer by asking each command, in order:
##   enter(state)             - may it run here? updates the state (round, pipeline)
##   plan_steps(state, index) - the steps it takes
##   run_step(step)           - do the work of one of those steps
class_name Command
extends RefCounted


## Checks the command can run with this state and updates the state. On a
## problem it reports an error and returns false.
func enter(_state: RenderState) -> bool:
	return true


## The steps this command takes, in order. Most setup commands take none.
func plan_steps(_state: RenderState, _command_index: int) -> Array[PipelineStep]:
	return []


## Does the work of one of this command's steps. Most steps change nothing yet.
func run_step(_step: PipelineStep, _sim: Simulator) -> void:
	pass
