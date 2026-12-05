extends GutTest
## The tick: its order and its rules (docs/designs/phase-d.md section 2).

const FIRE: int = SimInput.FIRE


func test_it_starts_with_a_stage_start_line_and_the_ship_at_the_modes_start() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(10, [128, 200])], 7)
	assert_eq(s.events.lines[0], "0 stage_start unit top_down 7 chimera twin - - 3 -")
	assert_eq([s.ship.x, s.ship.y], [128.0, 28.0])
	assert_eq([s.ship.form, s.ship.speed, s.ship.hw, s.ship.hh, s.ship.shields], ["fighter", 2.0, 4.0, 5.0, 3])
	assert_eq(s.tick, 0)


func test_the_ship_moves_by_its_forms_speed_and_opposites_cancel() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(500, [128, 200])])
	s.step(SimInput.RIGHT | SimInput.UP)
	assert_eq([s.ship.x, s.ship.y, s.ship.moved_across], [130.0, 30.0, 1])
	s.step(SimInput.LEFT | SimInput.RIGHT)
	assert_eq([s.ship.x, s.ship.moved_across], [130.0, 0])


func test_the_gun_fires_a_volley_then_waits() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(500, [128, 200])])
	s.step(FIRE)
	assert_true(s.ship.fired)
	assert_eq(s.player_bullets.size(), 2)
	var first: SimBullet = s.player_bullets.items[0]
	assert_eq([first.x, first.y, first.vy, first.gun], [125.0, 40.0, 6.0, "twin"], "3 left and 6 ahead, then one move")
	SimFixture.steps(s, 8, FIRE)
	assert_eq(s.player_bullets.size(), 2, "8 ticks of waiting")
	assert_false(s.ship.fired)
	s.step(FIRE)
	assert_eq(s.player_bullets.size(), 4, "the 10th tick fires again: every 9")
	assert_eq(s.shots, 4)


func test_the_gun_fires_only_while_fewer_than_its_cap_are_live() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(500, [128, 200])])
	SimFixture.steps(s, 28, FIRE)
	assert_eq(s.player_bullets.size(), 6, "volleys at ticks 1, 10, 19 make 6; at 28 six are live, so it holds")
	assert_eq(s.shots, 6)
	SimFixture.steps(s, 20, FIRE)
	assert_lt(s.player_bullets.size(), 7)


func test_a_bullet_past_the_field_is_removed() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(500, [128, 200])])
	s.step(FIRE)
	SimFixture.steps(s, 40)
	assert_eq(s.player_bullets.size(), 0)


func test_a_full_pool_refuses_a_new_bullet() -> void:
	var d: SimData = SimFixture.data()
	d.stage["caps"]["player"] = 1
	d.stage["timeline"] = [SimFixture.entry(500, [128, 200])]
	var s: Simulation = Simulation.new(d, SimRng.new(1))
	s.step(FIRE)
	assert_eq(s.player_bullets.size(), 1)
	assert_eq(s.player_bullets.refused, 1)
	assert_eq(s.shots, 1, "only the bullet that got in counts as a shot")


func test_spawns_come_on_their_tick_with_a_spawn_line() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(3, [100, 200], "down")])
	SimFixture.steps(s, 2)
	assert_eq(s.targets.size(), 0)
	s.step(0)
	assert_eq(s.targets.size(), 1)
	assert_eq(s.events.lines[1], "3 spawn fighter 100 200")
	var target: SimTarget = s.targets.items[0]
	assert_eq([target.y, target.age, target.hp, target.ammo], [199.0, 1, 2, 2], "it moves on the tick it spawns")


func test_two_hits_destroy_a_two_point_target_and_the_gun_gets_the_kill() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(1, [121, 80])])
	s.step(FIRE)
	var target: SimTarget = s.targets.items[0]
	var guard: int = 0
	while target.hp == 2 and guard < 30:
		s.step(0)
		guard += 1
	assert_eq(target.hp, 1, "the first bullet hits")
	assert_eq(s.player_bullets.size(), 1, "and ends; the other, 6 to the side, misses and flies on")
	assert_eq(s.kills, 0)
	SimFixture.steps(s, 9, FIRE)
	guard = 0
	while s.kills == 0 and guard < 30:
		s.step(0)
		guard += 1
	assert_eq(s.kills, 1)
	assert_eq(s.targets.size(), 0)
	assert_string_ends_with(s.events.lines[2], " kill fighter twin")


func test_a_bullet_hits_only_the_first_target_in_pool_order() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(1, [121, 80]), SimFixture.entry(1, [121, 81])])
	s.step(FIRE)
	SimFixture.steps(s, 12)
	assert_eq([(s.targets.items[0] as SimTarget).hp, (s.targets.items[1] as SimTarget).hp], [1, 2])


func test_a_target_follows_its_path_and_leaves_past_the_field() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(1, [60, 10], "down")])
	SimFixture.steps(s, 26)
	assert_eq(s.targets.size(), 1, "at forward -16 it is still within the allowance")
	s.step(0)
	assert_eq(s.targets.size(), 0)
	assert_eq(SimFixture.names(s), ["stage_start", "spawn", "stage_end"] as Array[String])
	assert_string_ends_with(s.events.lines[-1], "27 stage_end cleared 27 0 0 1 0")


func test_a_pattern_fires_from_its_first_tick_and_stops_when_the_ammo_is_gone() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(1, [40, 200], "still", "drop")])
	SimFixture.steps(s, 9)
	assert_eq(s.enemy_bullets.size(), 0, "it spawned on tick 1 at age 1, so age 10 is tick 10")
	s.step(0)
	assert_eq(s.enemy_bullets.size(), 1)
	var bullet: SimBullet = s.enemy_bullets.items[0]
	assert_eq([bullet.kind, bullet.vy, bullet.x], ["straight", -2.0, 40.0])
	SimFixture.steps(s, 20)
	assert_eq(s.enemy_bullets.size(), 2)
	assert_eq((s.targets.items[0] as SimTarget).ammo, 0)
	SimFixture.steps(s, 40)
	assert_eq(s.enemy_bullets.size(), 2, "two ammo, two bullets")


func test_an_enemy_bullet_costs_a_shield_and_gives_invulnerability() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(1, [128, 100], "still", "drop")])
	var guard: int = 0
	while s.hits == 0 and guard < 200:
		s.step(0)
		guard += 1
	assert_eq(s.hits, 1)
	assert_eq(s.ship.shields, 2)
	assert_eq(s.ship.invulnerable, 5)
	assert_string_ends_with(s.events.lines[-1], " hit straight fighter 2")
	assert_eq(s.enemy_bullets.size(), 1, "the bullet that hit ends; the second, fired meanwhile, flies on")


func test_no_hit_while_invulnerable() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(1, [128, 100], "still", "drop")])
	s.ship.invulnerable = 1000
	SimFixture.steps(s, 120)
	assert_eq(s.hits, 0)
	assert_eq(s.ship.shields, 3)


func test_ramming_destroys_the_target_and_hits_the_ship() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(1, [128, 28])])
	s.step(0)
	assert_eq(SimFixture.names(s), ["stage_start", "spawn", "kill", "hit", "stage_end"] as Array[String])
	assert_eq(s.events.lines[2], "1 kill fighter ram")
	assert_eq(s.events.lines[3], "1 hit fighter fighter 2")
	assert_eq([s.kills, s.hits, s.targets.size()], [1, 1, 0])


func test_the_fourth_hit_fails_the_mission_and_the_simulation_stops() -> void:
	var timeline: Array = []
	for i: int in 5:
		timeline.append(SimFixture.entry(1 + i * 10, [128, 28]))
	var s: Simulation = SimFixture.sim(timeline)
	SimFixture.steps(s, 31)
	assert_eq([s.hits, s.ship.shields, s.ended], [4, 0, true])
	assert_eq(s.result, "failed")
	assert_false(s.ship.alive)
	assert_eq(s.events.lines[-2], "31 hit fighter fighter 0")
	assert_eq(s.events.lines[-1], "31 stage_end failed 31 4 4 4 0")
	var lines: int = s.events.size()
	SimFixture.steps(s, 50, FIRE)
	assert_eq([s.tick, s.events.size()], [31, lines], "nothing moves after the end")


func test_with_no_shields_the_first_hit_fails() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(1, [128, 28])], 1, 0)
	s.step(0)
	assert_eq(s.result, "failed")


func test_a_state_line_every_60_ticks_and_a_sum_line_every_900() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(2000, [128, 200])])
	SimFixture.steps(s, 900, SimInput.RIGHT)
	var states: int = 0
	for line: String in s.events.lines:
		if line.split(" ")[1] == "state":
			states += 1
	assert_eq(states, 15)
	assert_eq(s.events.lines[1], "60 state 1 248 28 0 0 0", "no random number was drawn; the ship is against the edge")
	assert_eq(s.events.lines[-1], "900 sum 900 0 0 0 0 0 0")


func test_transform_changes_form_on_a_fresh_press_when_the_hull_has_another() -> void:
	var d: SimData = SimFixture.data()
	d.hulls["chimera"]["guns"]["guardian"] = ["spread"]
	d.stage["timeline"] = [SimFixture.entry(500, [128, 200])]
	var s: Simulation = Simulation.new(d, SimRng.new(1))
	s.step(SimInput.TRANSFORM)
	assert_eq([s.ship.form, s.ship.speed, s.ship.hw], ["guardian", 1.0, 5.0])
	assert_eq(s.events.lines[1], "1 form guardian")
	s.step(SimInput.TRANSFORM)
	assert_eq(s.ship.form, "guardian", "held down is not a fresh press")
	s.step(0)
	s.step(SimInput.TRANSFORM)
	assert_eq(s.ship.form, "fighter")
	assert_eq(s.form_ticks, {"fighter": 1, "guardian": 3, "battloid": 0})


func test_r_goes_fighter_guardian_battloid_and_l_goes_the_other_way() -> void:
	var s: Simulation = Simulation.new(DataLoader.stage_data("fixture_ship"), SimRng.new(1))
	var seen: Array[String] = []
	for press: int in [SimInput.TRANSFORM, SimInput.TRANSFORM, SimInput.TRANSFORM, SimInput.TRANSFORM_BACK, SimInput.TRANSFORM_BACK, SimInput.TRANSFORM_BACK]:
		s.step(press)
		seen.append(s.ship.form)
		s.step(0)
	assert_eq(seen, ["guardian", "battloid", "fighter", "battloid", "guardian", "fighter"])
	s.step(SimInput.TRANSFORM | SimInput.TRANSFORM_BACK)
	assert_eq(s.ship.form, "guardian", "both at once: R wins")


func test_transform_does_nothing_on_a_hull_with_one_form() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(500, [128, 200])])
	s.step(SimInput.TRANSFORM)
	assert_eq(s.ship.form, "fighter")
	assert_eq(s.events.size(), 1)


func test_the_same_seed_and_input_give_the_same_events_and_another_seed_does_not() -> void:
	var runs: Array[String] = []
	for seed_value: int in [5, 5, 6]:
		var s: Simulation = SimFixture.sim([SimFixture.entry(1, [128, 150], "sway", "aimed", 3)], seed_value)
		for i: int in 300:
			s.step(FIRE | (SimInput.LEFT if i % 40 < 20 else SimInput.RIGHT))
		runs.append(s.events.text())
	assert_eq(runs[0], runs[1])
	assert_ne(runs[0], runs[2])


func test_no_event_is_ever_malformed() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(1, [128, 150], "sway", "aimed", 3), SimFixture.entry(5, [128, 28])])
	SimFixture.steps(s, 400, FIRE)
	assert_eq(s.events.faults, PackedStringArray())
	for line: String in s.events.lines:
		assert_ne(SimEvents.parse_line(line), {}, line)
