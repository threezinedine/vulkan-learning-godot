## VertexItem: one vertex riding the conveyor. Input assembly puts it on the
## belt for the vertex shader. With no vertex buffer bound, its number is all
## it carries (like gl_VertexIndex in a real shader).
##
## Pure data: variables only, no functions.
class_name VertexItem
extends RefCounted

## Which vertex of the draw this is (gl_VertexIndex).
var vertex_index: int = -1

## Which instance of the draw it belongs to (gl_InstanceIndex). Always 0 for
## now: there is no instanced drawing yet.
var instance_index: int = 0

## Values read from the vertex buffer, e.g. {&"position": ..., &"color": ...}.
## Empty while no vertex buffer is bound.
var attributes: Dictionary = {}
