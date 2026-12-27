## VertexShaderStage: the vertex workers. Runs the station's VertexShader on
## every vertex to decide where it lands on the board.
##
## Pure data: variables only, no functions. (The shader is a fixed preset that
## never changes, so sharing it between snapshots is safe.)
class_name VertexShaderStage
extends StageData

var shader: VertexShader
