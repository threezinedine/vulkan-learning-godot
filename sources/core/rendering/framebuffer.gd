## Framebuffer: the frame the board is clipped into before drawing. Made by
## the logical device at a fixed size; a texture of that same size is linked
## into it as the board the colors go to.
##
##     var framebuffer := device.create_frame_buffer(8, 8)
##     framebuffer.link(board)
class_name Framebuffer
extends RefCounted

## Unique id inside the Simulator. -1 means "not allocated yet".
var id: int = -1

## Id of the LogicalDevice that made this framebuffer.
var logical_device_id: int = -1

## Size in cells.
var width: int = 0
var height: int = 0

## Id of the linked GpuTexture (the color board). -1 means nothing linked yet.
var texture_id: int = -1


## Links texture in as the color board. It must be the framebuffer's size.
func link(texture: GpuTexture) -> bool:
	if texture.width != width or texture.height != height:
		push_error("Framebuffer: the texture is %dx%d but the framebuffer is %dx%d"
			% [texture.width, texture.height, width, height])
		return false
	texture_id = texture.id
	return true
