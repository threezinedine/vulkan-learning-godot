extends GutTest
## Shaders: the GpuShader -> VertexShader / FragmentShader tree and run().


func test_shader_tree() -> void:
	# Typed as Object so the checks run at test time instead of compile time.
	var vertex: Object = StaticDataVertexShader.new()
	var fragment: Object = ColorFragmentShader.new()
	assert_true(vertex is VertexShader)
	assert_true(vertex is GpuShader)
	assert_true(fragment is FragmentShader)
	assert_true(fragment is GpuShader)


func test_static_data_vertex_shader_looks_up_by_index() -> void:
	var shader := StaticDataVertexShader.new(
		PackedVector2Array([Vector2(0, 0), Vector2(7, 0), Vector2(0, 7)]),
		PackedColorArray([Color.RED, Color.GREEN, Color.BLUE]))
	assert_eq(shader.run(0, {}).position, Vector2(0, 0))
	assert_eq(shader.run(0, {}).values, {0: Color.RED})
	assert_eq(shader.run(2, {}).position, Vector2(0, 7))
	assert_eq(shader.run(2, {}).values, {0: Color.BLUE})


func test_static_data_vertex_shader_ignores_vertex_attributes() -> void:
	var shader := StaticDataVertexShader.new()
	var plain := shader.run(0, {})
	var with_input := shader.run(0, {0: Vector2(99, 99), 1: Color.BLACK})
	assert_eq(with_input.position, plain.position)
	assert_eq(with_input.values, plain.values)


func test_missing_colors_default_to_white() -> void:
	var shader := StaticDataVertexShader.new(PackedVector2Array([Vector2(1, 1)]))
	assert_eq(shader.run(0, {}).values[0], Color.WHITE)


func test_color_fragment_shader_paints_every_cell_the_same() -> void:
	var shader := ColorFragmentShader.new(Color.ORANGE)
	assert_eq(shader.run(Vector2i(0, 0), {}), Color.ORANGE)
	assert_eq(shader.run(Vector2i(7, 7), {0: Color.BLUE}), Color.ORANGE)


func test_base_run_must_be_overridden() -> void:
	VertexShader.new().run(0, {})
	assert_push_error("must be overridden")
	FragmentShader.new().run(Vector2i.ZERO, {})
	assert_push_error("must be overridden")
