## RasterStage: the culling machine and grid stamper. Throws away triangles
## facing the wrong way, then turns each triangle into the cells it covers.
##
## Pure data: variables only, no functions.
class_name RasterStage
extends StageData

enum CullMode { NONE, FRONT, BACK }
enum FrontFace { COUNTER_CLOCKWISE, CLOCKWISE }

var cull_mode: CullMode = CullMode.NONE

## Which winding order counts as "facing the camera".
var front_face: FrontFace = FrontFace.COUNTER_CLOCKWISE
