## StartRenderingCommand: open a round of drawing into a framebuffer. Clears
## and draws are only allowed between this and an EndRenderingCommand.
##
## Pure data: variables only, no functions.
class_name StartRenderingCommand
extends Command

## Id of the Framebuffer to draw into.
var framebuffer_id: int = -1

## What happens to the board when the round starts.
var load_op: CommandBuffer.LoadOp = CommandBuffer.LoadOp.LOAD

## What happens to the board when the round ends.
var store_op: CommandBuffer.StoreOp = CommandBuffer.StoreOp.STORE

## The color every cell gets when load_op is CLEAR.
var clear_color: Color = Color.BLACK
