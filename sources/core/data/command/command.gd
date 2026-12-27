## Command: one line in a squirrel's ledger (a recorded GPU command).
## Common base; the subclass says which command it is and holds its arguments.
##   StartRenderingCommand - open a round of drawing into a framebuffer
##   EndRenderingCommand - close it
##   BindPipelineCommand - choose the pipeline the next commands run on
##   ClearCommand - wipe the board to one color
##   DrawCommand  - send vertices down the conveyor
##
## Pure data: variables only, no functions.
class_name Command
extends RefCounted
