## PrimitiveAssemblyStage: the pin-up table. Takes the vertices after the
## vertex shader has placed them and pins them together into triangles,
## following the topology chosen at input assembly. Fixed: it has no settings
## of its own, so PipelineBuilder always adds it.
##
## Pure data: variables only, no functions.
class_name PrimitiveAssemblyStage
extends StageData
