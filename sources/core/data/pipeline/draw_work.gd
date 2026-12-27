## DrawWork: everything riding the conveyor during one draw. Each station's
## steps take items from it and put their results back for the next station.
## A fresh one is made every time a draw is planned.
##
## Pure data: variables only, no functions.
class_name DrawWork
extends RefCounted

## Vertices input assembly has put on the belt, in the order they arrived.
var vertices: Array[VertexItem] = []

## Triangles primitive assembly has pinned together, in order.
var triangles: Array[TriangleItem] = []
