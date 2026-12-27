## ScissorStage: the stencil cutter. Only cells inside the scissor rectangle
## can be colored; everything outside it is cut away.
##
## Pure data: variables only, no functions.
class_name ScissorStage
extends StageData

## The cells that may be colored.
var rect: Rect2i = Rect2i(0, 0, 8, 8)
