extends GutTest
## Every sound the owner chose (data/audio/chosen.json, installed by tools/audio/install.py) is in the registry
## as approved, loads in Godot, and a looping song loops.

const REGISTRY: String = "res://data/art/registry.json"
const CHOSEN: String = "res://data/audio/chosen.json"
const SONGS: String = "res://data/audio/songs/%s.json"
const LEGACY: String = "res://data/audio/legacy/%s.json"


func _json(path: String) -> Dictionary:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed if parsed is Dictionary else {}


func _sounds() -> Dictionary:
	var out: Dictionary = {}
	var assets: Dictionary = _json(REGISTRY).get("assets", {})
	for path: String in assets:
		if path.begins_with("assets/audio/"):
			out[path] = assets[path]
	return out


func test_every_registered_sound_is_approved_and_loads() -> void:
	var sounds: Dictionary = _sounds()
	assert_gt(sounds.size(), 0, "the registry lists sounds")
	for path: String in sounds:
		assert_eq(sounds[path].get("status"), "approved", path)
		var stream: AudioStream = load("res://" + path) as AudioStream
		assert_not_null(stream, path)
		if stream != null:
			assert_gt(stream.get_length(), 0.05, path)


func test_every_chosen_song_is_installed_and_a_looping_song_loops() -> void:
	var sounds: Dictionary = _sounds()
	var music: Array = _json(CHOSEN).get("music", [])
	assert_gt(music.size(), 1, "songs are chosen")
	for entry: Dictionary in music:
		var id: String = entry["song"]
		var path: String = "assets/audio/music/%s.ogg" % id
		assert_true(sounds.has(path), path + " is in the registry")
		var stream: AudioStreamOggVorbis = load("res://" + path) as AudioStreamOggVorbis
		assert_not_null(stream, path)
		if stream != null:
			var loops: bool = bool(_json((LEGACY if entry.get("legacy", false) else SONGS) % id).get("loop", false))
			assert_eq(stream.loop, loops, path + ": loop")
			if loops:        # the file is a first pass from silence, then the loop
				assert_almost_eq(stream.loop_offset, stream.get_length() / 2.0, 0.01, path + ": loop offset")


func test_every_chosen_effect_is_installed() -> void:
	var sounds: Dictionary = _sounds()
	for entry: Dictionary in _json(CHOSEN).get("sfx", []):
		var name: String = entry["sfx"]
		var found: bool = sounds.has("assets/audio/sfx/%s.wav" % name) or sounds.has("assets/audio/sfx/%s_1.wav" % name)
		assert_true(found, name + " is in the registry")
