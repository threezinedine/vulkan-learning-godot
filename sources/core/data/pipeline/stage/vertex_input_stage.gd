## VertexInputStage: the unloading dock. Knows which slots each vertex
## carries from the vertex buffer (e.g. position at location 0); the actual
## vertices arrive with the draw. Empty while there is no vertex buffer.
##
## Pure data: variables only, no functions.
class_name VertexInputStage
extends StageData

## Slots each vertex carries, filled from the vertex buffer.
var attributes: Array[ShaderVariable] = []
