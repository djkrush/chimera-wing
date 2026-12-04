extends GutTest
## The stage formats Phase F added (docs/designs/phase-f.md sections 2 and 14): the `legs` curve, a mirrored path,
## a pattern's fan, curtain, burst and volleys, a plane that launches planes, a group's bonus. The item a bonus
## drops is in test_sim_pickup.gd.

const LEGS: Dictionary = {"curve": "legs", "legs": [[10, 0, -2], [5, 0, 0], [999, 1, 1]]}


func _sim(timeline: Array, change: Callable = Callable()) -> Simulation:
	var d: SimData = SimFixture.data()
	d.paths["legs"] = LEGS
	d.patterns["patterns"]["fan"] = {"first": [3, 3], "every": 0, "bullets": [
			{"kind": "straight", "speed": 2.0, "turn": -0.5}, {"kind": "straight", "speed": 2.0, "side": 10}]}
	d.patterns["patterns"]["burst"] = {"first": [2, 2], "every": 20, "burst": [3, 4], "bullets": [{"kind": "straight", "speed": 1.0}]}
	d.patterns["patterns"]["turns"] = {"first": [2, 2], "every": 5, "volleys": [
			[{"kind": "straight", "speed": 1.0}], [{"kind": "aim", "speed": 1.0}, {"kind": "aim", "speed": 1.0}]]}
	d.enemies["fighter"]["ammo"] = 20
	d.stage["timeline"] = timeline
	if change.is_valid():
		change.call(d)
	assert_eq(Array(d.problems("chimera")), [])
	return Simulation.new(d, SimRng.new(1))


func test_legs_are_flown_in_turn_and_the_last_is_kept() -> void:
	assert_eq([SimPath.across(LEGS, 4), SimPath.forward(LEGS, 4)], [0.0, -8.0])
	assert_eq(SimPath.forward(LEGS, 10), -20.0)
	assert_eq(SimPath.forward(LEGS, 15), -20.0, "a leg of no speed is a hold")
	assert_eq([SimPath.across(LEGS, 18), SimPath.forward(LEGS, 18)], [3.0, -17.0])
	assert_eq(SimPath.across(LEGS, 2000), 1985.0, "after the last leg its velocity is kept")


func test_a_legs_path_must_have_legs_and_must_end_moving() -> void:
	assert_eq(SimPath.problems("p", LEGS).size(), 0)
	assert_eq(SimPath.problems("p", {"curve": "legs", "legs": []}).size(), 1)
	assert_eq(SimPath.problems("p", {"curve": "legs", "legs": [[10, 1, 1], [5, 0, 0]]}).size(), 1)
	assert_eq(SimPath.problems("p", {"curve": "legs", "legs": [[0, 1, 1]]}).size(), 1)


func test_a_mirrored_entry_flies_its_path_flipped_across() -> void:
	var plain: Dictionary = SimFixture.entry(1, [100, 150], "legs")
	var mirrored: Dictionary = SimFixture.entry(1, [100, 150], "legs")
	mirrored["mirror"] = true
	var s: Simulation = _sim([plain, mirrored])
	SimFixture.steps(s, 19)
	assert_eq([s.targets.items[0].x, s.targets.items[1].x], [104.0, 96.0])
	assert_eq(s.targets.items[0].y, s.targets.items[1].y)


func test_a_patterns_bullet_can_be_turned_and_start_to_one_side() -> void:
	var s: Simulation = _sim([SimFixture.entry(1, [100, 150], "still", "fan")])
	SimFixture.steps(s, 4)
	assert_eq(s.enemy_bullets.size(), 2)
	var turned: SimBullet = s.enemy_bullets.items[0]
	assert_almost_eq(turned.vx, -2.0 * sin(0.5), 0.0001)
	assert_almost_eq(turned.vy, -2.0 * cos(0.5), 0.0001)
	var beside: SimBullet = s.enemy_bullets.items[1]
	assert_eq([beside.x, beside.vx, beside.vy], [110.0, 0.0, -2.0])


func test_a_burst_is_several_volleys_a_gap_apart_at_each_firing() -> void:
	var p: Dictionary = {"first": [2, 2], "every": 20, "burst": [3, 4]}
	var fired: Array[int] = []
	for age: int in 45:
		if SimPattern.due(p, 2, age):
			fired.append(age)
	assert_eq(fired, [2, 6, 10, 22, 26, 30, 42] as Array[int])
	assert_true(SimPattern.due({"every": 0, "burst": [2, 3]}, 5, 8), "a pattern that fires once still bursts")
	assert_false(SimPattern.due({"every": 0, "burst": [2, 3]}, 5, 11))


func test_volleys_take_turns_one_each_firing() -> void:
	var s: Simulation = _sim([SimFixture.entry(1, [100, 150], "still", "turns")])
	SimFixture.steps(s, 3)
	assert_eq(s.enemy_bullets.size(), 1, "the first volley")
	SimFixture.steps(s, 5)
	assert_eq(s.enemy_bullets.size(), 3, "then the second, of two")
	SimFixture.steps(s, 5)
	assert_eq(s.enemy_bullets.size(), 4, "and round to the first")


func test_a_pattern_has_bullets_or_volleys_and_a_burst_that_fits() -> void:
	var kinds: Dictionary = {"straight": {"hit": [2, 2], "flight": "straight"}}
	var shot: Dictionary = {"kind": "straight", "speed": 1.0}
	var bad: Dictionary = {"kinds": kinds, "patterns": {
			"both": {"first": [1, 1], "every": 9, "bullets": [shot], "volleys": [[shot]]},
			"long": {"first": [1, 1], "every": 9, "burst": [3, 4], "bullets": [shot]},
			"fine": {"first": [1, 1], "every": 12, "burst": [3, 4], "volleys": [[shot], [shot]]}}}
	assert_eq(SimPattern.problems(bad).size(), 2)


func test_a_plane_launches_planes_from_where_it_is_until_its_limit() -> void:
	var carrier: Dictionary = SimFixture.entry(1, [100, 150])
	carrier["launch"] = {"spawn": "fighter", "count": 2, "first": 5, "every": 10, "limit": 3, "path": "down", "spread": 20}
	var s: Simulation = _sim([carrier])
	SimFixture.steps(s, 4)
	assert_eq(s.targets.size(), 1)
	SimFixture.steps(s, 1)
	assert_eq(s.targets.size(), 3, "two launched at age 5")
	assert_eq([s.targets.items[1].x, s.targets.items[2].x], [90.0, 110.0], "spread about the plane")
	assert_eq([s.targets.items[1].flip, s.targets.items[2].flip], [1.0, -1.0], "every other one mirrored")
	SimFixture.steps(s, 30)
	assert_eq(s.spawned, 4, "the plane and its limit of three")
	assert_eq(SimStage.new(s.data.stage).total(), 4)


func test_a_destroyed_plane_launches_nothing_more() -> void:
	var carrier: Dictionary = SimFixture.entry(1, [128, 150])
	carrier["launch"] = {"spawn": "fighter", "count": 1, "first": 60, "every": 10, "limit": 3, "path": "down"}
	var s: Simulation = _sim([carrier])
	SimFixture.steps(s, 50, SimInput.FIRE)
	assert_eq(s.kills, 1)
	SimFixture.steps(s, 60)
	assert_eq(s.spawned, 1)


func test_a_launch_must_name_things_that_exist() -> void:
	var carrier: Dictionary = SimFixture.entry(1, [100, 150])
	carrier["launch"] = {"spawn": "nothing", "count": 1, "first": 0, "every": 0, "limit": 1, "path": "down"}
	var d: SimData = SimFixture.data()
	d.stage["timeline"] = [carrier]
	assert_eq(d.problems("chimera").size(), 2)


func test_a_group_with_a_plane_that_got_away_pays_nothing() -> void:
	var group: Dictionary = SimFixture.entry(1, [128, 120], "still", "", 2)
	group["step"] = [80, 0]
	group["bonus"] = {"name": "SQUADRON", "points": 1000}
	var s: Simulation = _sim([group])
	SimFixture.steps(s, 80, SimInput.FIRE)
	assert_eq(s.kills, 1)
	assert_eq(s.score, 100)
	assert_false(SimFixture.names(s).has("bonus"))


func test_a_bonus_needs_a_one_word_name_points_and_a_known_item() -> void:
	var d: SimData = SimFixture.data()
	var group: Dictionary = SimFixture.entry(1, [128, 120])
	group["bonus"] = {"name": "TWO WORDS", "points": 10}
	d.stage["timeline"] = [group]
	assert_eq(d.problems("chimera").size(), 1)
	group["bonus"] = {"name": "ONE", "points": 10, "drop": "gun_upgrade"}
	assert_eq(d.problems("chimera").size(), 1, "nothing is earned in flight: only the items the rules name")
