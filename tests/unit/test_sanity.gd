extends GutTest
## Sanity check that GUT runs. Replace with real core tests.


func test_gut_runs() -> void:
	assert_true(true, "GUT is wired up")


func test_same_input_same_output() -> void:
	# The kind of check every core test will do: run twice, compare results.
	var a := _fake_step(41)
	var b := _fake_step(41)
	assert_eq(a, b)


func _fake_step(x: int) -> int:
	return x + 1
