## VertexInputStage: the unloading dock. Knows what each vertex carries
## (e.g. position and color); the actual vertices arrive with the draw.
##
## Pure data: variables only, no functions.
class_name VertexInputStage
extends StageData

## Names of the values each vertex carries, in order.
var attributes: Array[StringName] = [&"position", &"color"]
