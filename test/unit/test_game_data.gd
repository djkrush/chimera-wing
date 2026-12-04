extends GutTest
## The game's own data files: no faults, and every id means a real file.


func _stage_ids() -> Array[String]:
	var out: Array[String] = []
	for file: String in DirAccess.get_files_at("res://data/stages"):
		if file.ends_with(".json"):
			out.append(file.get_basename())
	return out


func test_every_stage_can_be_flown_by_the_chimera() -> void:
	var ids: Array[String] = _stage_ids()
	assert_has(ids, "fixture_min")
	for id: String in ids:
		assert_eq(DataLoader.stage_data(id).problems("chimera"), PackedStringArray(), id)


func test_the_design_starting_numbers() -> void:
	var data: SimData = DataLoader.stage_data("fixture_min")
	assert_eq(data.hulls["chimera"]["shields"], 3.0)
	assert_eq(data.roles["fighter"]["top_down"]["speed"], 2.4)
	assert_eq(data.roles["fighter"]["top_down"]["hit"], [4.0, 5.0])
	assert_eq([data.guns["twin"]["top_down"]["every"], data.guns["twin"]["top_down"]["cap"]], [9.0, 5.0])
	assert_eq(data.stage["caps"], {"player": 100.0, "enemy": 200.0, "targets": 40.0})


func test_the_fixture_stage_has_one_enemy_type_and_stays_inside_the_target_pool() -> void:
	var data: SimData = DataLoader.stage_data("fixture_min")
	var types: Dictionary = {}
	for entry: Dictionary in data.stage["timeline"]:
		types[entry["spawn"]] = true
	assert_eq(types.keys(), ["fighter"])
	assert_lte(SimStage.new(data.stage).total(), 40)


func test_a_missing_stage_is_a_fault_not_a_crash() -> void:
	assert_false(DataLoader.stage_exists("no_such_stage"))
	assert_false(DataLoader.stage_exists("../hulls"))
	assert_gt(DataLoader.stage_data("no_such_stage").problems("chimera").size(), 0)


func test_every_path_in_the_asset_map_is_a_file_in_the_registry() -> void:
	var registry: Dictionary = DataLoader.read("res://data/art/registry.json").get("assets", {})
	var map: Dictionary = AssetMap.read()
	var found: Dictionary = {}
	AssetMap._add(found, map.get("ship", {}))
	AssetMap._add(found, map.get("enemy", {}))
	AssetMap._add(found, map.get("gun_sound", {}))
	AssetMap._add(found, map.get("event_sound", {}))
	assert_gt(found.size(), 9)
	for path: String in found:
		assert_true(FileAccess.file_exists("res://" + path), path)
		assert_true(registry.has(path), path + " is registered")
