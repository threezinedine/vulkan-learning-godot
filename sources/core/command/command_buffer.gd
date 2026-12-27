## CommandBuffer: a squirrel's ledger, taken from a CommandPool with
## pool.allocate_command_buffer(). Recording a command only writes a line in
## it; nothing happens on the GPU until the ledger is run.
class_name CommandBuffer
extends RefCounted

## What happens to the board when a round of drawing starts:
##   LOAD      - keep what is already on it (1 step per cell to fetch it)
##   CLEAR     - wipe it to one color (1 step per cell)
##   DONT_CARE - leave whatever happens to be there; costs nothing
enum LoadOp { LOAD, CLEAR, DONT_CARE }

## What happens to the board when the round ends:
##   STORE     - keep the finished picture (1 step per cell to write it out)
##   DONT_CARE - throw it away; costs nothing
enum StoreOp { STORE, DONT_CARE }

## The pool this ledger was taken from.
var pool: CommandPool

## The recorded commands, in order.
var commands: Array[Command] = []


func _init(command_pool: CommandPool) -> void:
	pool = command_pool


## Records: open a round of drawing into framebuffer.
func start_rendering(
		framebuffer: Framebuffer,
		load_op: LoadOp = LoadOp.LOAD,
		store_op: StoreOp = StoreOp.STORE,
		clear_color: Color = Color.BLACK) -> void:
	var command := StartRenderingCommand.new()
	command.framebuffer_id = framebuffer.id
	command.load_op = load_op
	command.store_op = store_op
	command.clear_color = clear_color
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
