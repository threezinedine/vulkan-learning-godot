## ViewportStage: the enlarger. Takes the triangle as the vertex shader placed
## it on a full-size board and maps it onto the viewport rectangle (in cells),
## stretching or shrinking it to fit.
##
## Pure data: variables only, no functions.
class_name ViewportStage
extends StageData

## Where the picture goes on the board, in cells.
var rect: Rect2 = Rect2(0, 0, 8, 8)
