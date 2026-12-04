extends GutTest
## The simulation is plain objects: inside scripts/sim/ any use of Godot's clock, physics engine, global random
## functions, Input, files, node classes or an autoload is a fault.

const FOLDER: String = "res://scripts/sim"
## Whole words that must not appear in a simulation script's code (comments are not read).
const FORBIDDEN: Array[String] = ["Input", "InputEvent", "OS", "Time", "Engine", "FileAccess", "DirAccess",
		"ResourceLoader", "ResourceSaver", "load", "preload", "randi", "randf", "randi_range", "randf_range", "randfn",
		"randomize", "seed", "rand_from_seed", "RandomNumberGenerator", "Node", "Node2D", "Node3D", "SceneTree",
		"get_tree", "get_node", "PhysicsServer2D", "PhysicsServer3D", "Area2D", "CharacterBody2D", "RigidBody2D",
		"CollisionShape2D", "PhysicsBody2D", "Rect2", "ProjectSettings", "JSON", "Thread", "Settings", "InputSetup",
		"PlayJournal", "print", "push_error", "push_warning", "await", "signal", "Vector2", "Vector2i"]


func _scripts(dir: String) -> Array[String]:
	var out: Array[String] = []
	for sub: String in DirAccess.get_directories_at(dir):
		out.append_array(_scripts(dir.path_join(sub)))
	for file: String in DirAccess.get_files_at(dir):
		if file.ends_with(".gd"):
			out.append(dir.path_join(file))
	out.sort()
	return out


## A script's code with comments and the text inside quotes taken out.
static func code_of(source: String) -> String:
	var out: PackedStringArray = PackedStringArray()
	var quoted: RegEx = RegEx.create_from_string("\"[^\"\\n]*\"")
	for line: String in source.split("\n"):
		var bare: String = quoted.sub(line, "\"\"", true)
		var hash_at: int = bare.find("#")
		out.append(bare.substr(0, hash_at) if hash_at >= 0 else bare)
	return "\n".join(out)


static func words_found(code: String, words: Array[String]) -> Array[String]:
	var found: Array[String] = []
	for word: String in words:
		if RegEx.create_from_string("(?<![A-Za-z0-9_.])" + word + "(?![A-Za-z0-9_])").search(code) != null:
			found.append(word)
	return found


func test_the_scanner_sees_through_comments_and_quotes() -> void:
	assert_eq(words_found(code_of("var a: int = 1  # Input is fine in a comment\nvar b: String = \"OS\"\n"), FORBIDDEN), [] as Array[String])
	assert_eq(words_found(code_of("var t: int = Time.get_ticks_msec()\nvar r: int = randi()\n"), FORBIDDEN), ["Time", "randi"] as Array[String])
	assert_eq(words_found(code_of("var input_now: int = 0\nfunc reload() -> void:\n\tpass\n"), FORBIDDEN), [] as Array[String], "part of a longer word is not the word")


func test_there_are_simulation_scripts() -> void:
	assert_gt(_scripts(FOLDER).size(), 12)


func test_no_simulation_script_reaches_outside() -> void:
	for path: String in _scripts(FOLDER):
		var found: Array[String] = words_found(code_of(FileAccess.get_file_as_string(path)), FORBIDDEN)
		assert_eq(found, [] as Array[String], path)


func test_every_simulation_script_is_a_plain_object_with_static_types() -> void:
	var untyped: RegEx = RegEx.create_from_string("(?m)^\\s*(var|const)\\s+\\w+\\s*(=|$)")
	for path: String in _scripts(FOLDER):
		var source: String = FileAccess.get_file_as_string(path)
		assert_string_contains(source, "\nextends RefCounted\n", path)
		assert_string_contains(source, "class_name ", path)
		assert_null(untyped.search(code_of(source)), path + ": every var and const has a type")


func test_every_simulation_script_has_its_own_test_file() -> void:
	for path: String in _scripts(FOLDER):
		var test: String = "res://test/unit/sim/test_" + path.get_file()
		assert_true(FileAccess.file_exists(test), test)
