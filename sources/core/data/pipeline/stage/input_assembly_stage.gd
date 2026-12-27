## InputAssemblyStage: the picker. Fetches the vertices of the draw one by one,
## in order, and hands them to the vertex shader. It also sets the rule for
## grouping them into triangles (the topology); the grouping itself happens
## later, at the PrimitiveAssemblyStage, after the vertex shader.
##
## Pure data: variables only, no functions.
class_name InputAssemblyStage
extends StageData

## TRIANGLE_LIST: every 3 vertices make one triangle.
## TRIANGLE_STRIP: each new vertex makes a triangle with the 2 before it.
enum Topology { TRIANGLE_LIST, TRIANGLE_STRIP }

var topology: Topology = Topology.TRIANGLE_LIST
