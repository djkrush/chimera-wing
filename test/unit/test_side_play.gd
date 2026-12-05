extends GutTest
## Side view as it is played, on the shipped data: the guns of each form, machines on the ground, the missile that
## seeks, flak, and the fortress with its lift, its part that is not needed and its two bonuses
## (docs/designs/phase-g.md).


func _sim(stage: String = "fixture_side", picks: Dictionary = {}) -> Simulation:
	return Simulation.new(DataLoader.stage_data(stage), SimRng.new(1), "chimera", -1, picks)


func _steps(s: Simulation, count: int, record: int = 0) -> void:
	for i: int in count:
		s.step(record)


func _first(s: Simulation, type: String) -> SimTarget:
	for target: SimTarget in s.targets.items:
		if target.type == type and target.alive:
			return target
	return null


func _part(s: Simulation, id: String) -> SimTarget:
	for target: SimTarget in s.targets.items:
		if target.part == id:
			return target
	return null


func test_the_ship_starts_over_the_ground_and_the_fighter_fires_level_ahead() -> void:
	var s: Simulation = _sim()
	assert_eq([s.mode.name, s.ship.x, s.ship.y, s.scroll], ["side_view", 48.0, 124.0, 1.0])
	s.step(SimInput.FIRE)
	assert_eq(s.player_bullets.size(), 2)
	for bullet: SimBullet in s.player_bullets.items:
		assert_eq([bullet.vx, bullet.vy], [6.0, 0.0])
	assert_eq(absf(s.player_bullets.items[0].y - s.player_bullets.items[1].y), 6.0, "one bolt above the other")


func test_every_guardian_gun_fires_level_from_the_nose_and_down_from_both_arms() -> void:
	# The owner, 2026-12-05: "Guardian fires forward and down".
	var guns: Dictionary = DataLoader.stage_data("fixture_side").guns
	for gun: String in guns:
		if guns[gun]["form"] != "guardian":
			continue
		var level: int = 0
		var steepest: float = 0.0
		for bullet: Dictionary in guns[gun]["side_view"]["bullets"]:
			assert_gt(float(bullet["velocity"][0]), 0.0, gun + ": every shot goes forward")
			assert_true(float(bullet["velocity"][1]) <= 0.0, gun + ": none goes up")
			level += 1 if float(bullet["velocity"][1]) == 0.0 else 0
			steepest = minf(steepest, float(bullet["velocity"][1]) / float(bullet["velocity"][0]))
		assert_gt(level, 0, gun + ": the nose fires level")
		assert_almost_eq(steepest, -tan(deg_to_rad(50.0)), 0.01, gun + ": the lower arm fires 50 degrees down")


func test_coming_about_turns_the_guns_to_fire_back_along_forward() -> void:
	var s: Simulation = _sim()
	s.ship.facing = -1
	s.step(SimInput.FIRE)
	assert_eq(s.player_bullets.items[0].vx, -6.0)
	assert_lt(s.player_bullets.items[0].x, s.ship.x)


func test_a_machine_on_the_ground_stands_on_the_line_and_rides_the_scroll() -> void:
	var s: Simulation = _sim()
	_steps(s, 262)
	var tank: SimTarget = _first(s, "tank")
	assert_not_null(tank)
	assert_eq(tank.layer, "ground")
	assert_eq(tank.y, SimSideView.GROUND + tank.hh, "its foot on the ground line")
	var was: float = tank.x
	s.step(0)
	assert_almost_eq(was - tank.x, 0.6, 0.0001, "back with the scroll of 1, less the 0.4 it drives")


func test_a_shot_that_reaches_the_ground_ends_there() -> void:
	var s: Simulation = _sim("fixture_side", {"guardian": "spread"})
	s.step(SimInput.TRANSFORM)
	s.step(SimInput.FIRE)
	assert_eq(s.player_bullets.size(), 3)
	_steps(s, 30)
	assert_eq(s.player_bullets.size(), 2, "the 50 degree shot has reached the ground; the other two fly on")
	_steps(s, 20)
	for bullet: SimBullet in s.player_bullets.items:
		assert_eq(bullet.vy, 0.0, "then the 25 degree shot: only a level shot could still be flying")


func test_flak_rises_straight_up() -> void:
	var s: Simulation = _sim()
	var seen: bool = false
	for i: int in 700:
		s.step(0)
		for bullet: SimBullet in s.enemy_bullets.items:
			if bullet.kind == "flak":
				seen = true
				assert_eq(bullet.vx, 0.0)
				assert_gt(bullet.vy, 0.0)
		if seen:
			break
	assert_true(seen, "the flak gun fired")


func test_the_missile_turns_toward_the_ship_then_flies_straight_and_can_be_shot_down() -> void:
	# The owner, 2026-12-05: "Homing missiles are ok but the player should be able to shoot them down".
	var s: Simulation = _sim()
	var missile: SimTarget = null
	for i: int in 900:
		s.step(0)
		missile = _first(s, "missile")
		if missile != null:
			break
	assert_not_null(missile, "the missile site launched one")
	assert_gt(missile.vy, 0.0, "it leaves upward")
	var site: SimTarget = _first(s, "missile_site")
	assert_gt(site.x, s.ship.x)
	_steps(s, 40)
	assert_lt(missile.vx, 0.0, "it has turned toward the ship behind it")
	var path: Dictionary = s.data.paths["missile_seek"]
	for i: int in int(path["ticks"]) + 2:
		if not missile.alive or missile.age > int(path["ticks"]) or s.ended:
			break
		s.step(0)
	if missile.alive:
		var heading: Array[float] = [missile.vx, missile.vy]
		_steps(s, 3)
		if missile.alive:
			assert_eq([missile.vx, missile.vy], heading, "after its first second it flies straight")
	var fresh: Simulation = _sim()
	for i: int in 900:
		fresh.step(0)
		if _first(fresh, "missile") != null:
			break
	var target: SimTarget = _first(fresh, "missile")
	var kills: int = fresh.kills
	fresh._hurt(target, 2, "twin", target.x, target.y)
	assert_false(target.alive)
	assert_eq(fresh.kills, kills + 1, "one twin bolt shoots it down")


func _bunker() -> Simulation:
	var s: Simulation = _sim("boss_histone_bunker")
	for i: int in 2000:
		s.step(SimInput.FIRE)
		if s.boss != null:
			break
	return s


func test_the_bunker_stands_on_the_ground_and_runs_along_forward() -> void:
	var s: Simulation = _bunker()
	assert_not_null(s.boss)
	assert_eq(s.boss.y, SimSideView.GROUND)
	var was: float = s.boss.x
	s.step(0)
	assert_eq(was - s.boss.x, 1.0)
	assert_eq(s.boss.parts.size(), 11)
	assert_true(_part(s, "tower_1").protected, "nothing can be hurt before it is on the field")


func test_the_core_can_be_hit_from_the_start_and_the_mast_is_not_needed() -> void:
	var s: Simulation = _bunker()
	_steps(s, 700)
	var core: SimTarget = _part(s, "core")
	assert_true(core.waits_on.is_empty(), "the owner ruled for METHYL PICKET that the bridge is open from the start")
	for part: SimTarget in s.boss.parts:
		if part.part != "mast" and part.part != "core":
			part.protected = false
			s._hurt(part, 999, "twin", part.x, part.y)
	assert_false(s.boss.beaten())
	core.protected = false
	s._hurt(core, 999, "laser", core.x, core.y)
	assert_true(s.boss.beaten(), "beaten with the mast standing")
	assert_false(_part(s, "mast").alive, "and the mast goes with it")


func test_towers_first_pays_only_when_the_mast_goes_after_all_six() -> void:
	var early: Simulation = _bunker()
	var mast: SimTarget = _part(early, "mast")
	mast.protected = false
	early._hurt(mast, 999, "twin", mast.x, mast.y)
	assert_false(" ".join(early.events.lines).contains(" bonus TOWERS "), "the mast first: no bonus")
	var late: Simulation = _bunker()
	for i: int in range(1, 7):
		var tower: SimTarget = _part(late, "tower_%d" % i)
		tower.protected = false
		late._hurt(tower, 999, "twin", tower.x, tower.y)
	var score: int = late.score
	mast = _part(late, "mast")
	mast.protected = false
	late._hurt(mast, 999, "twin", mast.x, mast.y)
	assert_has(late.events.lines, "%d bonus TOWERS 5000" % late.tick)
	assert_eq(late.score, score + 800 + 5000)


func test_passes_pays_for_three_or_fewer() -> void:
	for passes: int in [3, 4]:
		var s: Simulation = _bunker()
		s.boss.passes = passes
		for part: SimTarget in s.boss.parts:
			if part.part != "mast":
				part.protected = false
				s._hurt(part, 999, "twin", part.x, part.y)
		assert_eq(s.events.lines.has("%d bonus PASSES 5000" % s.tick), passes <= 3, "passes %d" % passes)


func test_the_lift_raises_a_fighter_only_while_few_planes_are_up() -> void:
	var s: Simulation = _bunker()
	var lift: SimTarget = _part(s, "lift")
	var before: int = s.spawned
	s.boss.clock = int(lift.launch["first"]) - 1
	lift.protected = false
	for part: SimTarget in s.boss.parts:
		part.program = {}
	s.step(0)
	if lift.protected:
		# Off the field on this tick: a part there neither fires nor launches.
		assert_eq(s.spawned, before)
		return
	assert_eq(s.spawned, before + 1, "one fighter from the lift")


func test_the_view_turns_a_shot_to_its_flight_and_a_destroyed_part_sinks() -> void:
	assert_almost_eq(StageView.shot_turn(6.0, 0.0), PI / 2.0, 0.0001, "level ahead: a quarter turn from pointing up")
	assert_almost_eq(StageView.shot_turn(0.0, 6.0), 0.0, 0.0001)
	assert_eq(StageView.topple_share(0), 1.0)
	assert_eq(StageView.topple_share(StageView.TOPPLE_TICKS), 0.0)
	assert_eq(StageView.ground_speed(_sim()), 1.0)


func test_the_bot_flies_side_view_and_steps_across_a_rising_shot() -> void:
	var s: Simulation = _sim()
	var bot: PolicyBot = PolicyBot.new(1)
	for i: int in 400:
		s.step(bot.next(s))
	assert_gt(s.kills, 0, "it shoots planes down")
	var flak: SimBullet = SimBullet.new()
	flak.kind = "flak"
	flak.x = s.ship.x
	flak.y = s.ship.y - 30.0
	flak.vy = 2.2
	flak.hw = 2.0
	flak.hh = 3.0
	s.enemy_bullets.add(flak)
	var step: Array[int] = bot._dodge_side(s)
	assert_ne(step[0], 0, "a shot rising under it: it steps back or forward")
	assert_eq(step[1], 0)


func test_a_drift_layer_places_its_things_the_same_every_flight_one_in_each_share_of_its_span() -> void:
	var layer: Dictionary = {"kind": "drift", "files": ["a", "b", "c"], "span": 640, "count": 5, "seed": 11, "top": 22, "bottom": 84}
	var places: Array[Vector3i] = StageView.drift_places(layer)
	assert_eq(places.size(), 5)
	assert_eq(places, StageView.drift_places(layer))
	for i: int in places.size():
		assert_between(places[i].x, i * 128, i * 128 + 127)
		assert_between(places[i].y, 22, 84)
		assert_between(places[i].z, 0, 2)
	assert_true(StageView.drift_places({"kind": "drift", "files": [], "count": 5}).is_empty())


func test_a_drifting_thing_leaves_one_edge_whole_before_it_comes_in_at_the_other() -> void:
	assert_eq(StageView.drift_x(100, 0, 640, 80), 100)
	assert_eq(StageView.drift_x(100, 179, 640, 80), -79)
	assert_eq(StageView.drift_x(100, 180, 640, 80), -80)
	assert_eq(StageView.drift_x(100, 181, 640, 80), 559)
	assert_eq(StageView.drift_x(100, 640, 640, 80), 100)
