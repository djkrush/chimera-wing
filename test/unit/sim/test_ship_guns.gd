extends GutTest
## The ship of Phase E: what a bullet can do beyond flying straight, the armor plate, the loadout and the special
## (docs/designs/phase-e.md sections 2, 5 and 6).

const FIRE: int = SimInput.FIRE


## The fixture with the twin cannon firing one bullet of this kind, and this timeline.
func _sim(bullet: Dictionary, timeline: Array) -> Simulation:
	var d: SimData = SimFixture.data()
	var shot: Dictionary = {"from": [0, 6], "velocity": [0, 6], "damage": 1, "hit": [1, 3]}
	shot.merge(bullet, true)
	d.guns["twin"]["top_down"]["bullets"] = [shot]
	d.stage["timeline"] = timeline
	return Simulation.new(d, SimRng.new(1))


func _hp(s: Simulation) -> Array[int]:
	var out: Array[int] = []
	for target: SimTarget in s.targets.items:
		out.append(target.hp)
	return out


func test_a_piercing_bolt_hurts_each_target_once_and_ends_on_its_last() -> void:
	var s: Simulation = _sim({"pierce": 2}, [SimFixture.entry(1, [128, 80]), SimFixture.entry(1, [128, 100]), SimFixture.entry(1, [128, 120])])
	s.step(FIRE)
	SimFixture.steps(s, 20)
	assert_eq(_hp(s), [1, 1, 2] as Array[int], "it overlaps each box for several ticks and still hurts it once")
	assert_eq(s.player_bullets.size(), 0, "it ended on the second")


func test_a_bullet_with_a_life_ends_on_that_tick() -> void:
	var s: Simulation = _sim({"life": 5}, [SimFixture.entry(500, [128, 200])])
	s.step(FIRE)
	SimFixture.steps(s, 3)
	assert_eq(s.player_bullets.size(), 1, "four ticks old")
	s.step(0)
	assert_eq(s.player_bullets.size(), 0)
	assert_eq(s.blasts.size(), 0, "no blast without one in its data")


func test_a_blast_goes_off_when_the_fuse_runs_out_and_hurts_what_is_within_its_radius() -> void:
	var s: Simulation = _sim({"life": 10, "blast": {"radius": 20, "damage": 1}}, [SimFixture.entry(1, [140, 94]), SimFixture.entry(1, [200, 94])])
	s.step(FIRE)
	SimFixture.steps(s, 8)
	assert_eq(_hp(s), [2, 2] as Array[int], "the bomb passes 12 to the side of the first and touches nothing")
	s.step(0)
	assert_eq(s.blasts, [[128.0, 94.0, 20.0]])
	assert_eq(_hp(s), [1, 2] as Array[int], "the first box is 6 from the blast, the second 66")
	s.step(0)
	assert_eq(s.blasts.size(), 0, "a blast is on the list for its own tick only")


func test_a_blast_also_goes_off_on_a_hit_and_the_gun_gets_the_kill_once() -> void:
	var s: Simulation = _sim({"blast": {"radius": 20, "damage": 1}}, [SimFixture.entry(1, [128, 70]), SimFixture.entry(1, [150, 70])])
	s.step(FIRE)
	SimFixture.steps(s, 8)
	assert_eq(s.kills, 1, "one from the hit and one from the blast: a two-point target is gone")
	assert_eq(_hp(s), [1] as Array[int], "and its neighbor took the blast")
	var kill_lines: int = 0
	for line: String in s.events.lines:
		if line.ends_with(" kill fighter twin"):
			kill_lines += 1
	assert_eq(kill_lines, 1)


func test_a_bullet_that_leaves_the_field_does_not_blast() -> void:
	var s: Simulation = _sim({"blast": {"radius": 20, "damage": 1}}, [SimFixture.entry(1, [128, 216])])
	s.step(FIRE)
	(s.player_bullets.items[0] as SimBullet).x = 20.0
	SimFixture.steps(s, 40)
	assert_eq(s.player_bullets.size(), 0)
	assert_eq(_hp(s), [2] as Array[int])


func test_a_wave_sways_across_its_flight() -> void:
	var s: Simulation = _sim({"sway": [10, 8, 0]}, [SimFixture.entry(500, [128, 200])])
	s.step(FIRE)
	s.step(0)
	var bullet: SimBullet = s.player_bullets.items[0]
	assert_almost_eq(bullet.x, 138.0, 0.0001, "a quarter turn after two ticks: 10 to the side")
	assert_eq(bullet.y, 46.0, "its forward flight is unchanged")
	SimFixture.steps(s, 4)
	assert_almost_eq(bullet.x, 118.0, 0.0001, "three quarters of a turn")


# ---- the armor plate

func _armored(timeline: Array, mend: int = 20) -> Simulation:
	var d: SimData = SimFixture.data()
	d.roles["battloid"] = {"top_down": {"speed": 1.0, "hit": [6, 7], "job": "test"}}
	d.guns["laser"] = {"form": "battloid", "top_down": {"every": 14, "cap": 4, "bullets": [{"from": [0, 8], "velocity": [0, 9], "damage": 4, "hit": [1, 7], "pierce": 3}]}}
	d.hulls["chimera"]["guns"]["battloid"] = ["laser"]
	d.hulls["chimera"]["armor"] = {"form": "battloid", "plates": 1, "mend_ticks": mend}
	d.stage["timeline"] = timeline
	return Simulation.new(d, SimRng.new(1))


func test_a_new_ship_has_its_plate_whole() -> void:
	var s: Simulation = _armored([SimFixture.entry(500, [128, 200])])
	assert_eq([s.ship.plates, s.ship.plates_max, s.ship.mend], [1, 1, 0])
	assert_eq(SimFixture.sim([SimFixture.entry(500, [128, 200])]).ship.plates_max, 0, "a hull with no armor has none")


func test_as_a_battloid_the_plate_takes_the_hit_and_no_shield_is_lost() -> void:
	var s: Simulation = _armored([SimFixture.entry(2, [128, 28])])
	s.step(SimInput.TRANSFORM)
	assert_eq(s.ship.form, "battloid")
	s.step(0)
	assert_eq(s.events.lines[-2], "2 armor fighter battloid 0")
	assert_eq([s.ship.shields, s.ship.plates, s.ship.mend, s.ship.invulnerable, s.hits, s.armor_hits], [3, 0, 20, 5, 0, 1])
	assert_eq(s.ship.form, "battloid", "it is not thrown out of the form")


func test_with_the_plate_broken_the_next_hit_costs_a_shield() -> void:
	var s: Simulation = _armored([SimFixture.entry(2, [128, 28]), SimFixture.entry(10, [128, 28])])
	s.step(SimInput.TRANSFORM)
	SimFixture.steps(s, 9)
	assert_eq(s.events.lines[-2], "10 hit fighter battloid 2")
	assert_eq([s.ship.shields, s.hits, s.armor_hits], [2, 1, 1])


func test_the_plate_is_whole_again_after_its_mending_ticks_in_any_form() -> void:
	var s: Simulation = _armored([SimFixture.entry(2, [128, 28]), SimFixture.entry(30, [128, 28])])
	s.step(SimInput.TRANSFORM)
	s.step(0)
	s.step(SimInput.TRANSFORM)
	assert_eq(s.ship.form, "fighter")
	SimFixture.steps(s, 18)
	assert_eq([s.tick, s.ship.plates], [21, 0])
	s.step(0)
	assert_eq([s.tick, s.ship.plates, s.ship.mend], [22, 1, 0], "broken on tick 2, twenty ticks to mend")
	s.step(SimInput.TRANSFORM)
	SimFixture.steps(s, 7)
	assert_eq(s.events.lines[-2], "30 armor fighter battloid 0", "and it takes a hit again")


func test_in_another_form_a_whole_plate_does_not_help() -> void:
	var s: Simulation = _armored([SimFixture.entry(1, [128, 28])])
	s.step(0)
	assert_eq(s.events.lines[-2], "1 hit fighter fighter 2")
	assert_eq(s.ship.plates, 1)


# ---- the loadout

func _two_guns() -> SimData:
	var d: SimData = SimFixture.data()
	d.guns["pod"] = {"form": "fighter", "top_down": {"every": 20, "cap": 9, "bullets": [{"from": [0, 6], "velocity": [0, 8], "damage": 3, "hit": [1, 3]}]}}
	d.hulls["chimera"]["guns"] = {"fighter": ["twin", "pod"], "guardian": ["spread"]}
	d.stage["timeline"] = [SimFixture.entry(500, [128, 200])]
	return d


func test_with_no_pick_every_form_flies_its_first_gun() -> void:
	var d: SimData = _two_guns()
	assert_eq(d.guns_of("chimera", "fighter"), ["twin", "pod"] as Array[String])
	assert_eq(d.loadout("chimera"), {"fighter": "twin", "guardian": "spread"})
	var s: Simulation = Simulation.new(d, SimRng.new(1))
	assert_eq(s.events.lines[0], "0 stage_start unit top_down 1 chimera twin spread - 3 -")
	assert_eq([s.gun_of("fighter"), s.gun_of("battloid")], ["twin", ""])


func test_a_pick_is_flown_named_at_the_start_and_credited_with_its_kills() -> void:
	var d: SimData = _two_guns()
	d.stage["timeline"] = [SimFixture.entry(1, [128, 70])]
	var s: Simulation = Simulation.new(d, SimRng.new(1), "chimera", -1, {"fighter": "pod"})
	assert_eq(s.events.lines[0], "0 stage_start unit top_down 1 chimera pod spread - 3 -")
	s.step(FIRE)
	assert_eq(s.player_bullets.size(), 1)
	assert_eq([(s.player_bullets.items[0] as SimBullet).gun, (s.player_bullets.items[0] as SimBullet).damage, s.ship.wait], ["pod", 3, 20])
	SimFixture.steps(s, 8)
	assert_string_ends_with(s.events.lines[-2], " kill fighter pod")


func test_a_pick_the_hull_does_not_list_for_that_form_is_not_flown() -> void:
	var d: SimData = _two_guns()
	assert_eq(d.loadout("chimera", {"fighter": "spread", "guardian": "nothing", "battloid": "laser"}), {"fighter": "twin", "guardian": "spread"})


func test_changing_form_changes_the_gun_and_keeps_the_ships_one_wait() -> void:
	var s: Simulation = Simulation.new(_two_guns(), SimRng.new(1))
	s.step(FIRE)
	assert_eq(s.ship.wait, 9)
	s.step(FIRE | SimInput.TRANSFORM)
	assert_eq(s.ship.form, "guardian")
	assert_eq(s.player_bullets.size(), 2, "the spread waits out the twin cannon's wait")
	SimFixture.steps(s, 8, FIRE)
	assert_eq((s.player_bullets.items[-1] as SimBullet).gun, "spread")


# ---- a hit that does not destroy

func test_a_target_that_is_hurt_and_lives_is_marked_for_one_tick_where_the_shot_met_it() -> void:
	var s: Simulation = _sim({}, [SimFixture.entry(1, [128, 70])])
	s.step(FIRE)
	var guard: int = 0
	while s.struck.is_empty() and guard < 20:
		s.step(0)
		guard += 1
	assert_eq(s.struck.size(), 1)
	assert_eq(s.struck[0][0], 128.0)
	assert_between(float(s.struck[0][1]), 64.0, 76.0, "inside the target's box")
	s.step(0)
	assert_eq(s.struck.size(), 0)


func test_a_shot_that_destroys_marks_nothing() -> void:
	var s: Simulation = _sim({"damage": 2}, [SimFixture.entry(1, [128, 70])])
	s.step(FIRE)
	var marks: int = 0
	for i: int in 12:
		s.step(0)
		marks += s.struck.size()
	assert_eq([s.kills, marks], [1, 0])


# ---- the special

func _bomber(timeline: Array, uses: int = 2) -> Simulation:
	var d: SimData = SimFixture.data()
	d.hulls["chimera"]["special"] = {"kind": "bomb", "uses": uses, "damage": 2, "safe_ticks": 30, "wait_ticks": 10}
	d.enemies["tough"] = {"hp": 5, "hit": [6, 6], "points": 0, "ammo": 0, "layer": "air"}
	d.stage["timeline"] = timeline
	return Simulation.new(d, SimRng.new(1))


func test_the_bomb_clears_every_enemy_bullet_and_hurts_every_target_on_the_field() -> void:
	var tough: Dictionary = SimFixture.entry(1, [200, 150])
	tough["spawn"] = "tough"
	var s: Simulation = _bomber([SimFixture.entry(1, [40, 200], "still", "drop"), tough, SimFixture.entry(1, [128, 236])])
	SimFixture.steps(s, 12)
	assert_eq(s.enemy_bullets.size(), 1)
	s.step(SimInput.SPECIAL)
	assert_eq(s.events.lines[-1], "13 special 1 1 2", "one use left; one bullet cleared; two targets on the field")
	assert_eq(s.events.lines[-2], "13 kill fighter special")
	assert_eq(s.enemy_bullets.size(), 0)
	assert_eq(_hp(s), [3, 2] as Array[int], "the tough one is hurt; the one still past the field's edge is untouched")
	assert_eq(s.struck, [[200.0, 150.0]])
	assert_eq([s.ship.specials, s.ship.invulnerable, s.ship.special_wait], [1, 30, 10])


func test_it_needs_a_fresh_press_and_its_wait() -> void:
	var s: Simulation = _bomber([SimFixture.entry(500, [128, 200])])
	SimFixture.steps(s, 5, SimInput.SPECIAL)
	assert_eq(s.ship.specials, 1, "held down, it goes off once")
	s.step(0)
	s.step(SimInput.SPECIAL)
	assert_eq(s.ship.specials, 1, "a press inside its wait does nothing")
	SimFixture.steps(s, 6)
	s.step(SimInput.SPECIAL)
	assert_eq(s.ship.specials, 0)


func test_with_none_left_the_press_is_refused_and_nothing_happens() -> void:
	var s: Simulation = _bomber([SimFixture.entry(1, [128, 200])], 0)
	s.step(SimInput.SPECIAL)
	assert_true(s.ship.special_denied)
	assert_eq([s.events.size(), _hp(s), s.ship.invulnerable], [2, [2] as Array[int], 0])
	s.step(0)
	assert_false(s.ship.special_denied, "refused for that tick only")


func test_a_hull_with_no_special_ignores_the_button() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(500, [128, 200])])
	s.step(SimInput.SPECIAL)
	assert_eq([s.ship.specials, s.ship.special_denied, s.events.size()], [0, false, 1])


func test_the_bomb_keeps_the_ship_safe_from_a_body_it_did_not_destroy() -> void:
	var tough: Dictionary = SimFixture.entry(2, [128, 28])
	tough["spawn"] = "tough"
	var s: Simulation = _bomber([tough])
	s.step(SimInput.SPECIAL)
	SimFixture.steps(s, 20)
	assert_eq(s.hits, 0)


# ---- scatter

func test_a_scattered_round_leaves_at_its_speed_within_its_angle_and_draws_from_the_play_source() -> void:
	var s: Simulation = _sim({"scatter": 0.1, "velocity": [0, 7]}, [SimFixture.entry(500, [128, 200])])
	var before: int = s.rng.state
	s.step(FIRE)
	var bullet: SimBullet = s.player_bullets.items[0]
	assert_ne(s.rng.state, before, "one draw a round")
	assert_almost_eq(sqrt(bullet.vx * bullet.vx + bullet.vy * bullet.vy), 7.0, 0.0001)
	assert_lte(absf(atan2(bullet.vx, bullet.vy)), 0.1001)
	assert_ne(bullet.vx, 0.0)
	var again: Simulation = _sim({"scatter": 0.1, "velocity": [0, 7]}, [SimFixture.entry(500, [128, 200])])
	again.step(FIRE)
	assert_eq((again.player_bullets.items[0] as SimBullet).vx, bullet.vx, "the same seed scatters the same way")


func test_a_round_with_no_scatter_draws_nothing() -> void:
	var s: Simulation = _sim({}, [SimFixture.entry(500, [128, 200])])
	var before: int = s.rng.state
	s.step(FIRE)
	assert_eq(s.rng.state, before)
