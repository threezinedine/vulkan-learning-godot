## ColorOutputStage: the board writer. Writes each cell's color into the target
## texture (e.g. the 8x8 board).
##
## Pure data: variables only, no functions.
class_name ColorOutputStage
extends StageData

## Id of the GpuTexture the colors are written to.
var target_texture_id: int = -1

## Size of the target texture in cells (width, height).
var target_size: Vector2i = Vector2i.ZERO
