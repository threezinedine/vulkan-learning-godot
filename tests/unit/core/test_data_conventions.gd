extends GutTest
## Guards the rule "sources/core/data holds variables only": every script there must
## extend RefCounted and declare no functions except _init.

const DATA_DIR := "res://sources/core/data"


func _collect_scripts(dir_path: String, out: Array[String]) -> void:
	var dir := DirAccess.open(dir_path)
	if dir == null:
		return
	for sub in dir.get_directories():
		_collect_scripts(dir_path.path_join(sub), out)
	for file in dir.get_files():
		if file.ends_with(".gd"):
			out.append(dir_path.path_join(file))


func test_data_scripts_have_no_functions() -> void:
	var paths: Array[String] = []
	_collect_scripts(DATA_DIR, paths)
	assert_gt(paths.size(), 0, "expected some data scripts")
	for path in paths:
		var script: GDScript = load(path)
		for method in script.get_script_method_list():
			assert_true(method.name == "_init" or method.name.begins_with("@"),
				"%s declares function %s(); move it to sources/core/process" % [path, method.name])


func test_data_scripts_are_refcounted() -> void:
	var paths: Array[String] = []
	_collect_scripts(DATA_DIR, paths)
	for path in paths:
		var instance: Object = load(path).new()
		assert_true(instance is RefCounted, "%s must extend RefCounted" % path)
		assert_false(instance is Node, "%s must not be a Node" % path)
