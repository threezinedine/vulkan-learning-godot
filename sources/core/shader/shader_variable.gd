## ShaderVariable: one slot of a shader's interface, like
## `layout(location = 0) in vec3 color;` in a real shader. Shaders list the
## slots they take (inputs) and hand over (outputs); the vertex input station
## lists the slots each vertex carries. Values travel by location, and
## PipelineBuilder.build() checks that each side's slots match.
class_name ShaderVariable
extends RefCounted

## The slot number; values are matched by it.
var location: int

## A name for people to read; not used for matching.
var name: StringName

## The value's type, e.g. TYPE_COLOR or TYPE_VECTOR2.
var type: Variant.Type


func _init(slot: int, slot_name: StringName, value_type: Variant.Type) -> void:
	location = slot
	name = slot_name
	type = value_type


## "color (location 0, Color)"
func describe() -> String:
	return "%s (location %d, %s)" % [name, location, type_string(type)]
