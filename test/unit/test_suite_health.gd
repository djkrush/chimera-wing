extends GutTest
## Fails if any test script does not parse: GUT skips such a file without a word, so its tests would vanish.
## No minimum count.


func _test_scripts(dir: String) -> Array[String]:
	var out: Array[String] = []
	for sub: String in DirAccess.get_directories_at(dir):
		out.append_array(_test_scripts(dir.path_join(sub)))
	for file: String in DirAccess.get_files_at(dir):
		if file.begins_with("test_") and file.ends_with(".gd"):
			out.append(dir.path_join(file))
	return out


func test_every_test_script_parses() -> void:
	var found: Array[String] = _test_scripts("res://test")
	assert_gt(found.size(), 0, "found test scripts")
	for path: String in found:
		var script: Resource = load(path)
		assert_true(script is GDScript and (script as GDScript).can_instantiate(), path + " parses")
