## VertexItem: one vertex riding the conveyor. Input assembly puts it on the
## belt for the vertex shader. With no vertex buffer bound, its number is all
## it carries (like gl_VertexIndex in a real shader). The vertex shader then
## fills in where it lands and the values it passes on.
##
## Pure data: variables only, no functions.
class_name VertexItem
extends RefCounted

## Which vertex of the draw this is (gl_VertexIndex).
var vertex_index: int = -1

## Which instance of the draw it belongs to (gl_InstanceIndex). Always 0 for
## now: there is no instanced drawing yet.
var instance_index: int = 0

## Values read from the vertex buffer, by location, e.g. {0: Vector2(1, 1)}.
## Empty while no vertex buffer is bound.
var attributes: Dictionary = {}

## True once the vertex shader has run on it.
var shaded: bool = false

## Where the vertex shader placed it on the board, in cells (gl_Position).
var position: Vector2 = Vector2.ZERO

## Values of the vertex shader's output slots, by location, e.g. {0: Color.RED}.
var outputs: Dictionary = {}
