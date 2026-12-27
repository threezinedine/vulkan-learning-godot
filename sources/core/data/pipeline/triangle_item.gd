## TriangleItem: three shaded vertices pinned together by primitive assembly,
## riding on to the viewport, scissor and rasterization.
##
## Pure data: variables only, no functions.
class_name TriangleItem
extends RefCounted

## Which triangle of the draw this is: 0, 1, ...
var triangle_index: int = -1

## Its three corners, in the order the topology gives them.
var vertices: Array[VertexItem] = []
