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
	assert_has(ids, "fixture_ship")
	for id: String in ids:
		assert_eq(DataLoader.stage_data(id).problems("chimera"), PackedStringArray(), id)


func test_the_design_starting_numbers() -> void:
	var data: SimData = DataLoader.stage_data("fixture_min")
	assert_eq(data.hulls["chimera"]["shields"], 3.0)
	assert_eq(data.roles["fighter"]["top_down"]["speed"], 2.4)
	assert_eq(data.roles["fighter"]["top_down"]["hit"], [4.0, 5.0])
	assert_eq([data.guns["twin"]["top_down"]["every"], data.guns["twin"]["top_down"]["cap"]], [9.0, 5.0])
	assert_eq(data.stage["caps"], {"player": 100.0, "enemy": 200.0, "targets": 40.0})


func test_the_three_forms_starting_numbers() -> void:
	var data: SimData = DataLoader.stage_data("fixture_ship")
	var speeds: Array = []
	for form: String in SimData.FORMS:
		speeds.append(data.roles[form]["top_down"]["speed"])
	assert_eq(speeds, [2.4, 1.8, 1.3], "the Fighter is fastest and the Battloid slowest")
	assert_eq(data.loadout("chimera"), {"fighter": "twin", "guardian": "spread", "battloid": "laser"}, "the CHIMERA's own three")
	assert_eq(data.hulls["chimera"]["guns"], {"fighter": ["twin", "vulcan"], "guardian": ["spread", "helix"], "battloid": ["laser", "shotgun"]},
			"the owner's second guns, 2026-12-04")
	assert_eq(data.hulls["chimera"]["special"], {"kind": "bomb", "uses": 2.0, "damage": 24.0, "safe_ticks": 45.0, "wait_ticks": 45.0},
			"the owner's special, 2026-12-04")
	assert_eq(data.guns["shotgun"]["name"], "SHOTGUN", "his name for the canister shot")
	assert_false((data.hulls["chimera"] as Dictionary).has("armor"), "no armor: the Battloid works like the other forms (the owner, 2026-12-05)")
	var per_hit: Array = []
	for gun: String in ["spread", "twin", "laser"]:
		per_hit.append(int(data.guns[gun]["top_down"]["bullets"][0]["damage"]))
	assert_eq(per_hit, [1, 2, 24], "the Guardian much weaker per hit, the Battloid very strong")
	assert_eq(int(data.enemies["fighter"]["hp"]), 2, "one bolt of the twin cannon (the owner, 2026-12-04)")


func test_every_guardian_gun_fires_straight_from_the_nose_and_outward_from_each_arm() -> void:
	var data: SimData = DataLoader.stage_data("fixture_ship")
	for gun: String in data.guns_of("chimera", "guardian"):
		var seen: Dictionary = {}
		for bullet: Dictionary in data.guns[gun]["top_down"]["bullets"]:
			var side: int = signi(int(bullet["from"][0]))
			assert_eq(signf(float(bullet["velocity"][0])), float(side), gun + ": the nose fires straight, an arm fires outward")
			seen[side] = true
		assert_eq(seen.size(), 3, gun + ": the nose and both arms")


func test_no_top_down_stage_has_a_ground_enemy() -> void:
	for id: String in _stage_ids():
		var data: SimData = DataLoader.stage_data(id)
		if data.stage["mode"] != "top_down":
			continue
		for entry: Dictionary in data.stage["timeline"]:
			assert_eq(data.enemies[entry["spawn"]]["layer"], "air", "%s: %s" % [id, entry["spawn"]])


func test_a_side_view_stage_scrolls_and_its_ground_machines_ride_the_scroll() -> void:
	var seen: int = 0
	for id: String in _stage_ids():
		var data: SimData = DataLoader.stage_data(id)
		if data.stage["mode"] != "side_view":
			continue
		seen += 1
		assert_gt(float(data.stage.get("scroll", 0)), 0.0, id)
		for entry: Dictionary in data.stage["timeline"]:
			var ground: bool = data.enemies[entry["spawn"]]["layer"] == "ground"
			assert_eq(data.paths[entry["path"]]["curve"] == "ground", ground, "%s: %s" % [id, entry["spawn"]])
	assert_gt(seen, 0, "there is a side-view stage")


func test_every_gun_the_chimera_lists_fires_the_volley_its_data_gives() -> void:
	var data: SimData = DataLoader.stage_data("fixture_ship")
	for form: String in SimData.FORMS:
		for gun: String in data.guns_of("chimera", form):
			var sim: Simulation = Simulation.new(DataLoader.stage_data("fixture_ship"), SimRng.new(1), "chimera", -1, {form: gun})
			while sim.ship.form != form:
				sim.step(SimInput.TRANSFORM)
				sim.step(0)
			var block: Dictionary = data.guns[gun]["top_down"]
			# A gun that charges has charged by itself since the form was taken; with fire held it fires when full.
			var held: int = 0
			while sim.player_bullets.size() == 0 and held < 200:
				sim.step(SimInput.FIRE)
				held += 1
			assert_lte(held, maxi(1, int(block.get("charge", 0))), gun)
			assert_eq(sim.player_bullets.size(), (block["bullets"] as Array).size(), gun)
			assert_eq(sim.ship.wait, int(block["every"]), gun)
			for bullet: SimBullet in sim.player_bullets.items:
				assert_eq(bullet.gun, gun)
				assert_gt(bullet.y, sim.ship.y, gun + " fires forward")


func test_the_ship_proving_stage_has_a_crowd_a_line_and_a_heavy_target() -> void:
	var data: SimData = DataLoader.stage_data("fixture_ship")
	var types: Dictionary = {}
	for entry: Dictionary in data.stage["timeline"]:
		types[entry["spawn"]] = true
	assert_eq(types.keys(), ["fighter", "heavy"])
	assert_gte(int(data.enemies["heavy"]["hp"]), PolicyBot.HEAVY_HP)
	assert_lte(SimStage.new(data.stage).total(), 40)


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
