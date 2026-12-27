## GpuShader: a ready-made program a station runs on each item ("Station preset"
## in the factory story). The player never sees its code; they watch it run.
## Common base of VertexShader and FragmentShader, which each define run().
##
## Named GpuShader because Godot already has a built-in Shader class.
##
## A shader is set up once in its constructor and never changes afterwards, so
## running it twice on the same input always gives the same output.
##
## Every shader declares its interface: the slots it takes and the slots it
## hands over. Values travel by slot location, never by a fixed name.
class_name GpuShader
extends RefCounted

## Name shown to the player.
var display_name: String = ""

## Slots this shader takes, e.g. [color at location 0].
var inputs: Array[ShaderVariable] = []

## Slots this shader hands over to the next shader.
var outputs: Array[ShaderVariable] = []
