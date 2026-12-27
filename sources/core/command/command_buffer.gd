## CommandBuffer: a squirrel's ledger, taken from a CommandPool with
## pool.allocate_command_buffer(). Recording a command only writes a line in
## it; nothing happens on the GPU until the ledger is run.
class_name CommandBuffer
extends RefCounted

## The pool this ledger was taken from.
var pool: CommandPool

## The recorded commands, in order.
var commands: Array[Command] = []


func _init(command_pool: CommandPool) -> void:
	pool = command_pool


## Records: open a round of drawing into framebuffer. Clears and draws go
## straight into its linked texture.
func start_rendering(framebuffer: Framebuffer) -> void:
	var command := StartRenderingCommand.new()
	command.framebuffer_id = framebuffer.id
	commands.append(command)


## Records: close the round of drawing.
func end_rendering() -> void:
	commands.append(EndRenderingCommand.new())


## Records: run the next commands on this pipeline.
func bind_pipeline(pipeline: GraphicsPipeline) -> void:
	var command := BindPipelineCommand.new()
	command.pipeline_id = pipeline.id
	commands.append(command)


## Records: wipe the bound pipeline's board to one color.
func clear(color: Color = Color.BLACK) -> void:
	var command := ClearCommand.new()
	command.color = color
	commands.append(command)


## Records: send vertex_count vertices down the conveyor, from first_vertex on.
func draw_vertices(vertex_count: int, first_vertex: int = 0) -> void:
	var command := DrawCommand.new()
	command.vertex_count = vertex_count
	command.first_vertex = first_vertex
	commands.append(command)


## Rubs the ledger clean so it can be recorded again.
func reset() -> void:
	commands.clear()
