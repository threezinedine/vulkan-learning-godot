## BindPipelineCommand: switch the conveyor to this pipeline. Every clear and
## draw recorded after it runs on that pipeline. Takes no steps of its own.
##
## Pure data: variables only, no functions.
class_name BindPipelineCommand
extends Command

## Id of the GraphicsPipeline to run on.
var pipeline_id: int = -1
