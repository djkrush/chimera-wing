class_name AssetMap
extends RefCounted
## Which picture or sound an id in a data file means: one table, data/art/asset_map.json, read by the game and by
## tools/art/registry.py. A path changes there when a placeholder is replaced, and nowhere else.

const PATH: String = "res://data/art/asset_map.json"


static func read() -> Dictionary:
	return DataLoader.read(PATH)


static func _add(out: Dictionary, value: Variant) -> void:
	if value is String and value != "":
		out[value] = true
	elif value is Array:
		for item: Variant in value:
			_add(out, item)
	elif value is Dictionary:
		for key: Variant in value:
			_add(out, value[key])


## A ship's pictures in one form and mode: { "level": path, "bank_left": [..], "bank_right": [..] }.
static func ship(map: Dictionary, hull: String, form: String, mode: String) -> Dictionary:
	return (((map.get("ship", {}) as Dictionary).get(hull, {}) as Dictionary).get(form, {}) as Dictionary).get(mode, {})


## An enemy's frames in one mode.
static func enemy(map: Dictionary, type: String, mode: String) -> Array:
	return ((map.get("enemy", {}) as Dictionary).get(type, {}) as Dictionary).get(mode, [])


## An enemy's banked pictures in one mode: { "left": path, "right": path }; empty when it has none.
static func enemy_bank(map: Dictionary, type: String, mode: String) -> Dictionary:
	return ((map.get("enemy_bank", {}) as Dictionary).get(type, {}) as Dictionary).get(mode, {})


## A boss's pictures: { "hull": path, "parts": { look: { "whole": path, "wreck": path } } }; empty when it has none
## (it is then drawn as plain blocks). A part's look is its id up to the first underscore.
static func boss(map: Dictionary, id: String) -> Dictionary:
	return (map.get("boss", {}) as Dictionary).get(id, {})


## The enemies a stage's boss launches from its parts (a lift's fighters): their ids.
static func boss_launches(data: SimData) -> Array[String]:
	var out: Array[String] = []
	for part: Dictionary in ((data.boss_def().get("parts", {}) as Dictionary).values()):
		var spawn: String = (part.get("launch", {}) as Dictionary).get("spawn", "")
		if spawn != "" and not out.has(spawn):
			out.append(spawn)
	return out


## The font sheet's layout: { "image", "cell", "columns", "advance", "chars" }.
static func font(map: Dictionary) -> Dictionary:
	var layout: String = map.get("font", "")
	return DataLoader.read("res://" + layout) if layout != "" else {}


## Every file a stage loads with this hull, from the repository root, sorted: the hull's pictures in every form
## it has a gun for, each enemy in the timeline, the stage's boss, the font sheet, the hull's gun sounds, every event sound, and
## the stage's song and backdrop if it names them.
static func stage_assets(map: Dictionary, data: SimData, hull: String) -> PackedStringArray:
	var found: Dictionary = {}
	var mode: String = data.stage.get("mode", "")
	for form: String in data.forms_of(hull):
		_add(found, ship(map, hull, form, mode))
		for gun: String in (data.hulls[hull]["guns"][form] as Array):
			_add(found, (map.get("gun_sound", {}) as Dictionary).get(gun, ""))
	for entry: Dictionary in (data.stage.get("timeline", []) as Array):
		for type: String in [entry.get("spawn", ""), (entry.get("launch", {}) as Dictionary).get("spawn", "")]:
			_add(found, enemy(map, type, mode))
			_add(found, enemy_bank(map, type, mode))
	for type: String in boss_launches(data):
		_add(found, enemy(map, type, mode))
		_add(found, enemy_bank(map, type, mode))
	_add(found, boss(map, data.boss_id()))
	_add(found, map.get("effect", {}))
	_add(found, map.get("effect_" + mode, {}))
	_add(found, font(map).get("image", ""))
	_add(found, map.get("event_sound", {}))
	for kind: String in ["song", "backdrop"]:
		if data.stage.has(kind):
			_add(found, (map.get(kind, {}) as Dictionary).get(data.stage[kind], ""))
	# A backdrop's own pictures: each picture layer's file and the ground's.
	var backdrop_file: String = (map.get("backdrop", {}) as Dictionary).get(String(data.stage.get("backdrop", "")), "")
	if backdrop_file != "":
		var backdrop: Dictionary = DataLoader.read("res://" + backdrop_file)
		for layer: Dictionary in (backdrop.get("layers", []) as Array):
			_add(found, String(layer.get("file", "")))
			_add(found, layer.get("files", []))
		_add(found, String((backdrop.get("ground", {}) as Dictionary).get("file", "")))
	var out: PackedStringArray = PackedStringArray(found.keys())
	out.sort()
	return out
