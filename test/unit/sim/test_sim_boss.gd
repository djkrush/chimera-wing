extends GutTest
## The boss: arrival, parts, programs and fire steps, protection, and being beaten
## (docs/designs/phase-f.md sections 3 and 4).


func _sim(with_boss: bool = true) -> Simulation:
	return Simulation.new(SimFixture.boss_data(), SimRng.new(1), "chimera", -1, {}, with_boss)


func _part(s: Simulation, id: String) -> SimTarget:
	for target: SimTarget in s.targets.items:
		if target.part == id:
			return target
	return null


func test_the_shipped_and_fixture_boss_data_have_no_faults() -> void:
	assert_eq(SimFixture.boss_data().problems("chimera"), PackedStringArray())


func test_the_boss_starts_when_the_timeline_is_spent_and_flies_in_protected() -> void:
	var s: Simulation = _sim()
	assert_string_ends_with(s.events.lines[0], " picket")
	SimFixture.steps(s, 2)
	assert_not_null(s.boss)
	assert_has(s.events.lines, "2 boss_start picket")
	assert_eq(s.targets.size(), 2)
	assert_true(_part(s, "gun").protected, "nothing can be hurt while it flies in")
	SimFixture.steps(s, 8)
	assert_eq(s.boss.clock, -1)
	s.step(0)
	assert_eq([s.boss.clock, s.boss.x, s.boss.y], [0, 128.0, 150.0])
	assert_eq([_part(s, "gun").x, _part(s, "gun").y], [108.0, 150.0], "a part sits at the boss plus its own place")
	assert_false(_part(s, "gun").protected)
	assert_true(_part(s, "core").protected, "the core waits on the gun")


func test_it_sways_while_it_holds() -> void:
	var d: SimData = SimFixture.boss_data()
	d.bosses["bosses"]["picket"]["hold"] = {"sway": [40, 400]}
	var s: Simulation = Simulation.new(d, SimRng.new(1))
	SimFixture.steps(s, 11 + 100)
	assert_almost_eq(s.boss.x, 168.0, 0.001, "a quarter of the turn: full sway")
	assert_eq(s.boss.y, 150.0)


func test_a_program_fires_its_steps_on_fixed_ticks_of_the_boss_clock() -> void:
	assert_eq(SimBoss.steps_due({"cycle": 50, "steps": [{"t": 5}]}, 0, 4).size(), 0)
	assert_eq(SimBoss.steps_due({"cycle": 50, "steps": [{"t": 5}]}, 0, 5).size(), 1)
	assert_eq(SimBoss.steps_due({"cycle": 50, "steps": [{"t": 5}]}, 0, 105)[0][1], 2, "the third cycle is number 2")
	assert_eq(SimBoss.steps_due({"cycle": 50, "steps": [{"t": 5}]}, 8, 5).size(), 0, "an offset part fires later")
	assert_eq(SimBoss.steps_due({"cycle": 50, "steps": [{"t": 5}]}, 8, 13).size(), 1)


func test_aimed_fans_about_the_line_to_the_ship() -> void:
	var step: Dictionary = {"fire": "aimed", "count": 2, "spread": 0.2, "speed": 2.0}
	var shots: Array = SimBoss.volley(step, 100.0, 150.0, 100.0, 50.0, 0)
	assert_eq(shots.size(), 2)
	assert_almost_eq(float(shots[0][0]), -sin(0.1) * 2.0, 0.0001)
	assert_almost_eq(float(shots[0][1]), -cos(0.1) * 2.0, 0.0001)
	assert_almost_eq(float(shots[1][0]), sin(0.1) * 2.0, 0.0001)
	var one: Array = SimBoss.volley({"fire": "aimed", "count": 1, "speed": 2.0}, 100.0, 150.0, 200.0, 150.0, 0)
	assert_almost_eq(float(one[0][0]), 2.0, 0.0001, "the ship level with it, across: the shot flies across")
	assert_almost_eq(float(one[0][1]), 0.0, 0.0001)


func test_a_fan_is_fixed_and_a_ring_turns_each_cycle() -> void:
	var fan: Array = SimBoss.volley({"fire": "fan", "count": 3, "spread": 0.5, "speed": 1.0}, 10.0, 10.0, 200.0, 0.0, 0)
	assert_almost_eq(float(fan[1][0]), 0.0, 0.0001, "the middle shot flies straight down the field wherever the ship is")
	assert_almost_eq(float(fan[1][1]), -1.0, 0.0001)
	assert_almost_eq(float(fan[2][0]), sin(0.5), 0.0001)
	var ring: Array = SimBoss.volley({"fire": "ring", "count": 4, "speed": 1.0, "turn": 0.5}, 0.0, 0.0, 0.0, 0.0, 0)
	assert_eq(ring.size(), 4)
	assert_almost_eq(float(ring[1][0]), 1.0, 0.0001, "four round: down, across, up, across")
	var turned: Array = SimBoss.volley({"fire": "ring", "count": 4, "speed": 1.0, "turn": 0.5}, 0.0, 0.0, 0.0, 0.0, 2)
	assert_almost_eq(float(turned[0][0]), sin(1.0), 0.0001, "the third ring is turned two steps")


func test_parts_fire_by_their_programs_and_a_protected_part_does_not() -> void:
	var s: Simulation = _sim()
	SimFixture.steps(s, 11)
	assert_eq(s.enemy_bullets.size(), 0, "the core's ring is due at clock 0, but the core is protected")
	SimFixture.steps(s, 5)
	assert_eq(s.enemy_bullets.size(), 2, "the gun's aimed pair at clock 5")
	assert_eq((s.enemy_bullets.items[0] as SimBullet).kind, "aim")
	var shot: SimBullet = s.enemy_bullets.items[0]
	assert_almost_eq(sqrt(shot.vx * shot.vx + shot.vy * shot.vy), 2.0, 0.0001)
	assert_almost_eq(shot.x - shot.vx, 108.0, 0.0001, "it left from the gun, and has moved once")


func test_a_boss_draws_no_random_number() -> void:
	var s: Simulation = _sim()
	SimFixture.steps(s, 2)
	var before: int = s.rng.state
	SimFixture.steps(s, 400)
	assert_eq(s.rng.state, before)
	assert_gt(s.enemy_bullets.size() + s.enemy_bullets.refused + s.hits, 0, "and it did fire")


func test_a_protected_part_takes_nothing_and_stops_the_shot() -> void:
	var s: Simulation = _sim()
	SimFixture.steps(s, 11)
	var core: SimTarget = _part(s, "core")
	s._hurt(core, 100, "twin", core.x, core.y)
	assert_eq(core.hp, 6)
	assert_eq(s.blocked.size(), 1)
	assert_eq(s.struck.size(), 0)


func test_the_special_does_nothing_to_a_protected_part() -> void:
	var d: SimData = SimFixture.boss_data()
	d.hulls["chimera"]["special"] = {"kind": "bomb", "uses": 1, "damage": 3, "safe_ticks": 5, "wait_ticks": 5}
	var s: Simulation = Simulation.new(d, SimRng.new(1))
	SimFixture.steps(s, 11)
	s.step(SimInput.SPECIAL)
	assert_eq([_part(s, "gun").hp, _part(s, "core").hp], [1, 6])
	assert_string_ends_with(s.events.lines[-1], " special 0 0 1")


func test_parts_fall_in_order_and_the_last_beats_the_boss() -> void:
	var s: Simulation = _sim()
	SimFixture.steps(s, 11)
	var gun: SimTarget = _part(s, "gun")
	var core: SimTarget = _part(s, "core")
	assert_eq(gun.hurt_at, -1)
	s._hurt(gun, 1, "twin", gun.x, gun.y)
	assert_eq([gun.hurt_at, s.struck.size()], [11, 1], "a hit it survives is remembered, for the flash and the sound")
	assert_true(SoundPlayer._part_struck(s))
	s._hurt(gun, 4, "laser", gun.x, gun.y)
	assert_has(s.events.lines, "11 boss_part picket gun laser")
	assert_eq([s.score, s.kills], [500, 0], "a part pays its points and is not a kill")
	s.step(0)
	assert_false(core.protected, "the gun is gone: the core opens")
	SimFixture.steps(s, 45)
	assert_gt(s.enemy_bullets.size(), 0, "and fires its rings")
	s._hurt(core, 6, "laser", core.x, core.y)
	assert_has(s.events.lines, "%d boss_end picket %d" % [s.tick, s.boss.clock])
	s.step(0)
	assert_eq(s.enemy_bullets.size(), 0, "every enemy bullet is removed")
	assert_gt(s.ship.invulnerable, 0)
	assert_false(s.ended)
	SimFixture.steps(s, 3)
	assert_true(s.ended)
	assert_string_ends_with(s.events.lines[-1], " stage_end cleared %d 0 0 1 3500" % s.tick)


func test_the_boss_never_leaves() -> void:
	var s: Simulation = _sim()
	SimFixture.steps(s, 11)
	s.ship.invulnerable = 100000
	SimFixture.steps(s, 20000)
	assert_false(s.ended)
	assert_eq(s.targets.size(), 2)
	assert_eq([s.boss.x, s.boss.y], [128.0, 150.0])


func test_parts_do_not_ram_the_ship() -> void:
	var s: Simulation = _sim()
	SimFixture.steps(s, 11)
	s.ship.x = 108.0
	s.ship.y = 150.0
	s.step(0)
	assert_eq(s.hits, 0)
	assert_true(_part(s, "gun").alive)


func test_flown_without_its_boss_the_stage_ends_when_the_planes_are_gone() -> void:
	var s: Simulation = _sim(false)
	assert_eq(s.events.lines[0].split(" ")[-1], "-")
	SimFixture.steps(s, 3)
	assert_null(s.boss)
	assert_true(s.ended)
	assert_eq(s.result, "cleared")


func test_the_timeline_cannot_take_the_places_kept_for_the_parts() -> void:
	var d: SimData = SimFixture.boss_data()
	d.stage["caps"]["targets"] = 4
	d.stage["timeline"] = [SimFixture.entry(1, [40, 200], "still", "", 4)]
	var s: Simulation = Simulation.new(d, SimRng.new(1))
	s.step(0)
	assert_eq(s.targets.size(), 2, "four places, two kept for the gun and the core")
	assert_eq(s.targets.refused, 2)


func test_data_faults_are_named() -> void:
	var d: SimData = SimFixture.boss_data()
	d.bosses["bosses"]["picket"]["parts"]["gun"]["waits_on"] = ["core"]
	assert_true(_has(d.problems("chimera"), "loop"))
	d = SimFixture.boss_data()
	d.bosses["bosses"]["picket"]["parts"]["core"]["waits_on"] = ["wing"]
	assert_true(_has(d.problems("chimera"), "which the boss does not have"))
	d = SimFixture.boss_data()
	d.bosses["programs"]["pair"]["steps"][0]["fire"] = "random"
	assert_true(_has(d.problems("chimera"), "fire must be one of"))
	d = SimFixture.boss_data()
	d.bosses["programs"]["pair"]["steps"][0]["wobble"] = 1
	assert_true(_has(d.problems("chimera"), "no field wobble"))
	d = SimFixture.boss_data()
	d.bosses["programs"]["pair"]["steps"][0]["kind"] = "plasma"
	assert_true(_has(d.problems("chimera"), "no bullet kind plasma"))
	d = SimFixture.boss_data()
	d.stage["boss"] = "nobody"
	assert_true(_has(d.problems("chimera"), "no boss nobody"))
	d = SimFixture.boss_data()
	d.stage["ends"] = "all_spawned_gone"
	assert_true(_has(d.problems("chimera"), "boss_beaten exactly when"))
	d = SimFixture.boss_data()
	d.stage["caps"]["targets"] = 2
	assert_true(_has(d.problems("chimera"), "leave room"))
	d = SimFixture.boss_data()
	d.bosses["bosses"]["picket"]["parts"] = {}
	assert_true(_has(d.problems("chimera"), "has no parts"))


func _has(faults: PackedStringArray, words: String) -> bool:
	for fault: String in faults:
		if fault.contains(words):
			return true
	return false


# ---- a hull the ship flies over (docs/designs/phase-f.md section 15) ----

## The fixture's boss as a hull 100 long, flown over at 2 a tick, 5 ticks to come about: gun toward the end that
## arrives first, core toward the other.
func _flown(turn_ticks: int = 5) -> Simulation:
	var d: SimData = SimFixture.boss_data()
	var boss: Dictionary = d.bosses["bosses"]["picket"]
	boss.erase("enter")
	boss["pass"] = {"across": 128, "length": 100, "speed": 2.0, "turn_ticks": turn_ticks}
	boss["parts"]["gun"]["at"] = [-20, -40]
	boss["parts"]["core"]["at"] = [0, 30]
	return Simulation.new(d, SimRng.new(1))


func test_a_hull_flown_over_has_no_faults_and_a_boss_needs_exactly_one_kind_of_flight() -> void:
	var s: Simulation = _flown()
	assert_eq(s.data.problems("chimera"), PackedStringArray())
	var both: SimData = SimFixture.boss_data()
	both.bosses["bosses"]["picket"]["pass"] = {"across": 128, "length": 100, "speed": 2.0, "turn_ticks": 5}
	assert_string_contains("\n".join(both.problems("chimera")), "exactly one of enter")
	var off: Simulation = _flown()
	off.data.bosses["bosses"]["picket"]["parts"]["gun"]["at"] = [0, 60]
	assert_string_contains("\n".join(off.data.problems("chimera")), "off the end of the hull")


func test_it_runs_down_the_field_from_the_top_and_a_part_can_be_hurt_only_on_the_field() -> void:
	var s: Simulation = _flown()
	SimFixture.steps(s, 2)
	assert_true(s.boss.flown())
	assert_eq([s.boss.x, s.boss.y], [128.0, 272.0], "it started with its near end at the top of the field and has moved once")
	assert_true(_part(s, "gun").protected, "the gun is still above the field")
	SimFixture.steps(s, 6)
	assert_eq(s.boss.y, 260.0)
	assert_eq([_part(s, "gun").x, _part(s, "gun").y], [108.0, 220.0])
	assert_false(_part(s, "gun").protected, "on the field it can be hurt")
	assert_true(_part(s, "core").protected, "the core waits on the gun")


func test_with_parts_left_the_ship_comes_about_and_the_hull_runs_back_up_the_field() -> void:
	var s: Simulation = _flown()
	# 274 down to below -50 at 2 a tick: its 163rd move, and it moves first on tick 2.
	SimFixture.steps(s, 2 + 161)
	assert_eq(s.boss.turning, -1)
	s.enemy_bullets.add(SimBullet.new())
	var ship_y: float = s.ship.y
	s.step(0)
	assert_eq(s.boss.turning, 5, "its far end has gone by")
	assert_eq(s.enemy_bullets.size(), 0, "the field is cleared of its fire")
	assert_eq(s.ship.turn, 5, "and the ship starts to come about")
	assert_true(_part(s, "gun").protected, "nothing can be hurt meanwhile")
	var clock: int = s.boss.clock
	var y: float = s.boss.y
	s.step(SimInput.FIRE | SimInput.UP)
	assert_eq(s.player_bullets.size(), 0, "coming about, the ship cannot fire")
	SimFixture.steps(s, 4)
	assert_eq([s.ship.turn, s.ship.facing], [0, -1], "the ship now faces down the field")
	assert_eq(s.ship.y, ship_y, "it comes about where it is (the owner, 2026-12-05)")
	s.step(0)
	assert_eq([s.boss.passes, s.boss.way, s.boss.turning], [2, -1, -1])
	assert_eq(s.boss.y, y, "the hull waited where it was")
	assert_eq(s.boss.clock, clock, "and its clock did not run")
	assert_has(s.events.lines, "%d boss_pass picket 2" % s.tick)
	s.step(SimInput.FIRE)
	assert_eq(s.boss.y, y + 2.0, "it runs back up the field")
	assert_eq(_part(s, "gun").x, 108.0, "it is not turned round: each part is where it was on the hull")
	assert_gt(s.player_bullets.size(), 0)
	assert_lt(s.player_bullets.items[0].vy, 0.0, "the ship fires down the field")
	assert_lt(s.player_bullets.items[0].y, s.ship.y)


func test_at_the_top_it_comes_about_again_and_a_boss_beaten_on_the_way_back_turns_the_ship_home() -> void:
	var s: Simulation = _flown()
	# The whole way back: from -52 up past 274 at 2 a tick, after the first pass and the turn.
	SimFixture.steps(s, 2 + 162 + 6 + 164)
	assert_eq(s.boss.turning, 5, "its end has gone off the top")
	SimFixture.steps(s, 6)
	assert_eq([s.boss.passes, s.boss.way, s.ship.facing], [3, 1, 1])
	var back: Simulation = _flown()
	SimFixture.steps(back, 2 + 162 + 8)
	assert_eq(back.ship.facing, -1)
	for part: SimTarget in back.boss.parts:
		part.alive = false
	back.boss.parts[0].alive = true
	back.boss.parts[0].protected = false
	back._hurt(back.boss.parts[0], 999, "twin", 0.0, 0.0)
	assert_gt(back.ship.turn, 0, "beaten flying back: the ship comes about once more")
	SimFixture.steps(back, 3)
	assert_eq(back.ship.facing, 1)


func test_it_never_leaves_and_is_beaten_on_any_pass() -> void:
	var s: Simulation = _flown()
	SimFixture.steps(s, 2 + 172 * 3)
	assert_eq(s.boss.passes, 4)
	assert_false(s.ended, "it is flown over again and again until it is beaten")
	for part: SimTarget in s.boss.parts:
		part.alive = false
	s.boss.parts[0].alive = true
	s.boss.parts[0].protected = false
	s._hurt(s.boss.parts[0], 999, "vulcan", 0.0, 0.0)
	assert_true(s.boss.beaten())
	var y: float = s.boss.y
	s.step(0)
	assert_ne(s.boss.y, y, "it runs on while it breaks up")
	SimFixture.steps(s, 5)
	assert_eq(s.result, "cleared")


func test_a_gun_the_ship_has_passed_holds_its_aimed_fire_and_fires_its_other_steps() -> void:
	var s: Simulation = _flown()
	SimFixture.steps(s, 2)
	var gun: SimTarget = _part(s, "gun")
	gun.y = s.ship.y + SimBoss.AIM_AHEAD
	assert_true(s.boss.may_fire(gun, {"fire": "aimed"}, s.ship.y))
	gun.y = s.ship.y + SimBoss.AIM_AHEAD - 1.0
	assert_false(s.boss.may_fire(gun, {"fire": "aimed"}, s.ship.y))
	assert_true(s.boss.may_fire(gun, {"fire": "fan"}, s.ship.y))
	assert_true(s.boss.may_fire(gun, {"fire": "ring"}, s.ship.y))
	assert_true(s.boss.may_fire(gun, {"fire": "aimed"}, gun.y + SimBoss.AIM_AHEAD, -1), "flying back, ahead is down the field")
	assert_false(s.boss.may_fire(gun, {"fire": "aimed"}, gun.y - SimBoss.AIM_AHEAD, -1))
	var held: Simulation = _sim()
	SimFixture.steps(held, 2)
	_part(held, "gun").y = 0.0
	assert_true(held.boss.may_fire(_part(held, "gun"), {"fire": "aimed"}, 100.0), "a boss that holds fires as before")
