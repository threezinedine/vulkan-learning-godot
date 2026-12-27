## GraphicsPipeline: the conveyor ("Conveyor" in the factory story), a fixed
## chain of stations that turns vertices into colored cells. Its settings are
## baked in when it is created; changing one means building another pipeline.
##
## Pure data: variables only, no functions.
class_name GraphicsPipeline
extends RefCounted

## Unique id inside SimState. -1 means "not allocated yet".
var id: int = -1

## Id of the LogicalDevice that created this pipeline.
var logical_device_id: int = -1

## Ids of the StageData objects (stations), in conveyor order.
var stage_ids: Array[int] = []
