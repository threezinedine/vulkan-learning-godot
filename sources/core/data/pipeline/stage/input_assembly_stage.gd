## InputAssemblyStage: the pin-up table. Groups vertices into triangles.
##
## Pure data: variables only, no functions.
class_name InputAssemblyStage
extends StageData

## TRIANGLE_LIST: every 3 vertices make one triangle.
## TRIANGLE_STRIP: each new vertex makes a triangle with the 2 before it.
enum Topology { TRIANGLE_LIST, TRIANGLE_STRIP }

var topology: Topology = Topology.TRIANGLE_LIST
