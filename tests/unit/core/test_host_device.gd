extends GutTest
## Shows what a RefCounted data object is and how it behaves.


func test_new_host_has_defaults() -> void:
	var host := HostDevice.new()
	assert_eq(host.id, -1)
	assert_eq(host.frame_slot_ids, [] as Array[int])
	assert_eq(host.current_frame, 0)


func test_host_is_refcounted_not_node() -> void:
	# Typed as Object on purpose: with the static type HostDevice, the compiler already
	# knows it can never be a Node and refuses to even compile `is Node`.
	var host: Object = HostDevice.new()
	assert_true(host is RefCounted)
	assert_false(host is Node, "core data must never be a Node")


func test_fields_can_be_set_like_a_plain_object() -> void:
	var host := HostDevice.new()
	host.id = 1
	host.frame_slot_ids = [10, 11]
	host.current_frame = 1
	assert_eq(host.frame_slot_ids[host.current_frame], 11)


func test_freed_automatically_when_nobody_holds_it() -> void:
	var host := HostDevice.new()
	var watcher: WeakRef = weakref(host)
	assert_not_null(watcher.get_ref())
	host = null  # last reference dropped
	assert_null(watcher.get_ref(), "RefCounted frees itself, no queue_free() needed")
