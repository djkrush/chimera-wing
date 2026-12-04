extends GutTest
## The data a simulation is built from, and its faults by name.


func _faults(change: Callable) -> PackedStringArray:
	var d: SimData = SimFixture.data()
	change.call(d)
	return d.problems("chimera")


func test_the_fixture_has_no_faults() -> void:
	assert_eq(SimFixture.data().problems("chimera"), PackedStringArray())


func test_forms_and_guns_of_a_hull() -> void:
	var d: SimData = SimFixture.data()
	assert_eq(d.forms_of("chimera"), ["fighter"] as Array[String])
	assert_eq(d.gun_of("chimera", "fighter"), "twin")
	assert_eq(d.gun_of("chimera", "guardian"), "")
	d.hulls["chimera"]["guns"] = {"battloid": ["x"], "fighter": ["twin"], "guardian": []}
	assert_eq(d.forms_of("chimera"), ["fighter", "battloid"] as Array[String], "in changing order; a form with no gun is not a form")


func test_an_unknown_hull() -> void:
	assert_eq(SimFixture.data().problems("griffin"), PackedStringArray(["no hull griffin"]))


func test_every_id_in_the_timeline_must_exist() -> void:
	var out: PackedStringArray = _faults(func(d: SimData) -> void:
		d.stage["timeline"] = [{"t": 1, "spawn": "ghost", "count": 1, "gap": 0, "at": [0, 0], "step": [0, 0], "path": "nowhere", "pattern": "none"}])
	assert_eq(out, PackedStringArray(["stage unit, t 1: no enemy ghost", "stage unit, t 1: no path nowhere", "stage unit, t 1: no pattern none"]))


func test_stage_faults() -> void:
	assert_eq(_faults(func(d: SimData) -> void: d.stage["mode"] = "ring").size(), 3, "the mode, and the role and the gun block the form lacks in it")
	assert_eq(_faults(func(d: SimData) -> void: d.stage["caps"] = {"player": 100}).size(), 2)
	assert_eq(_faults(func(d: SimData) -> void: d.stage["ends"] = "whenever").size(), 1)
	assert_eq(_faults(func(d: SimData) -> void: d.stage["timeline"] = []).size(), 1)
	assert_eq(_faults(func(d: SimData) -> void: d.stage["timeline"][0]["count"] = 0).size(), 1)
	assert_eq(_faults(func(d: SimData) -> void: d.stage["timeline"][0]["at"] = [1]).size(), 1)


func test_enemy_faults() -> void:
	assert_eq(_faults(func(d: SimData) -> void: d.enemies["fighter"]["hp"] = 0).size(), 1)
	assert_eq(_faults(func(d: SimData) -> void: d.enemies["fighter"]["layer"] = "sea").size(), 1)


func test_ship_faults() -> void:
	assert_eq(_faults(func(d: SimData) -> void: d.hulls["chimera"]["guns"] = {}).size(), 1, "nothing in the stage could be hurt")
	assert_eq(_faults(func(d: SimData) -> void: d.hulls["chimera"]["guns"] = {"fighter": ["laser"]}), PackedStringArray(["hull chimera: no gun laser"]))
	assert_eq(_faults(func(d: SimData) -> void: d.hulls["chimera"]["guns"] = {"fighter": ["spread"]}), PackedStringArray(["gun spread: belongs to guardian, not fighter"]))
	assert_eq(_faults(func(d: SimData) -> void: d.hulls["chimera"]["guns"]["jet"] = ["twin"]).size(), 1)
	assert_eq(_faults(func(d: SimData) -> void: d.hulls["chimera"]["shields"] = -1).size(), 1)
	assert_eq(_faults(func(d: SimData) -> void: d.roles["fighter"]["top_down"]["speed"] = 0).size(), 1)
	assert_eq(_faults(func(d: SimData) -> void: d.guns["twin"]["top_down"]["every"] = 0).size(), 1)
	assert_eq(_faults(func(d: SimData) -> void: d.guns["twin"]["top_down"]["bullets"][0]["damage"] = 0).size(), 1)


func test_path_and_pattern_faults_are_included() -> void:
	assert_eq(_faults(func(d: SimData) -> void: d.paths["down"]["curve"] = "loop").size(), 1)
	assert_eq(_faults(func(d: SimData) -> void: d.patterns["kinds"]["aim"]["flight"] = "curly").size(), 1)
