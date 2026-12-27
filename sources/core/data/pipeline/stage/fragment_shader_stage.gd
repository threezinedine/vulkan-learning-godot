## FragmentShaderStage: the ant squads. Runs the station's FragmentShader on
## every covered cell to decide its color.
##
## Pure data: variables only, no functions. (The shader is a fixed preset that
## never changes, so sharing it between snapshots is safe.)
class_name FragmentShaderStage
extends StageData

var shader: FragmentShader
