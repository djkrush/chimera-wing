extends GutTest
## The item a destroyed group drops (the owner's rule, 2026-12-04: the red squadron drops one that gives back a
## shield). It restores; it never upgrades.


func _squadron(shields: int = 2) -> Simulation:
	var group: Dictionary = SimFixture.entry(1, [128, 120], "still", "", 2)
	group["step"] = [0, 20]
	group["bonus"] = {"name": "SQUADRON", "points": 1000, "drop": "shield"}
	var d: SimData = SimFixture.data()
	# A plane far to the side that comes late keeps the stage going while the item drifts down.
	d.stage["timeline"] = [group, SimFixture.entry(900, [20, 200])]
	assert_eq(Array(d.problems("chimera")), [])
	var s: Simulation = Simulation.new(d, SimRng.new(1))
	s.ship.shields = shields
	return s


func test_a_group_destroyed_whole_pays_its_bonus_and_drops_its_item() -> void:
	var s: Simulation = _squadron()
	SimFixture.steps(s, 70, SimInput.FIRE)
	assert_eq(s.kills, 2)
	assert_eq(s.score, 1200, "two planes and the bonus")
	var names: Array[String] = SimFixture.names(s)
	assert_true(names.has("bonus") and names.has("drop"))
	assert_eq(s.pickups.size() + (1 if names.has("pickup") else 0), 1)


func test_the_item_gives_back_one_shield_and_never_more_than_the_flight_started_with() -> void:
	var s: Simulation = _squadron(2)
	SimFixture.steps(s, 400, SimInput.FIRE)
	assert_true(SimFixture.names(s).has("pickup"), "it drifts down onto the ship")
	assert_eq(s.ship.shields, 3)
	assert_eq(s.pickups.size(), 0)
	var full: Simulation = _squadron(3)
	SimFixture.steps(full, 400, SimInput.FIRE)
	assert_eq(full.ship.shields, 3)


func test_an_item_nobody_takes_drifts_off_the_field() -> void:
	var s: Simulation = _squadron()
	SimFixture.steps(s, 70, SimInput.FIRE)
	if s.pickups.is_empty():
		pass_test("taken on the way down")
		return
	s.ship.alive = false
	SimFixture.steps(s, 400)
	assert_eq(s.pickups.size(), 0)

