extends GutTest
## The replay bot and the policy bot.


func test_the_replay_bot_gives_each_ticks_byte_then_zeros() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(500, [128, 200])])
	var bot: ReplayBot = ReplayBot.new(PackedByteArray([2, 16]))
	assert_eq(bot.next(s), 2)
	s.step(2)
	assert_eq(bot.next(s), 16)
	s.step(16)
	assert_eq(bot.next(s), 0)


func _steady_bot() -> PolicyBot:
	var bot: PolicyBot = PolicyBot.new(1)
	bot.rng = SimRng.new(2)        # seed 2's first draws are not multiples of 8: no repeated input in these tests
	return bot


func test_the_policy_bot_always_holds_fire_and_lines_up_on_the_nearest_target_ahead() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(1, [200, 200])])
	s.step(0)
	var input: int = _steady_bot().next(s)
	assert_true(SimInput.held(input, SimInput.FIRE))
	assert_true(SimInput.held(input, SimInput.RIGHT))
	s.ship.x = 230.0
	assert_true(SimInput.held(_steady_bot().next(s), SimInput.LEFT))
	s.ship.x = 200.0
	assert_eq(_steady_bot().next(s) & (SimInput.LEFT | SimInput.RIGHT), 0, "lined up")


func test_it_steps_away_from_a_bullet_that_will_reach_it() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(500, [128, 200])])
	var bullet: SimBullet = SimBullet.new()
	bullet.x = 130.0
	bullet.y = 60.0
	bullet.vy = -2.0
	bullet.hw = 2.0
	bullet.hh = 2.0
	s.enemy_bullets.add(bullet)
	assert_true(SimInput.held(_steady_bot().next(s), SimInput.LEFT), "the bullet comes down on its right")
	bullet.x = 126.0
	assert_true(SimInput.held(_steady_bot().next(s), SimInput.RIGHT))
	bullet.x = 60.0
	assert_eq(_steady_bot().next(s) & (SimInput.LEFT | SimInput.RIGHT), 0, "a bullet that will miss is left alone")


func test_it_does_not_dodge_into_the_wall() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(500, [128, 200])])
	s.ship.x = 10.0
	var bullet: SimBullet = SimBullet.new()
	bullet.x = 12.0
	bullet.y = 60.0
	bullet.vy = -2.0
	s.enemy_bullets.add(bullet)
	assert_true(SimInput.held(_steady_bot().next(s), SimInput.RIGHT))


func test_ticks_to_touch() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(500, [128, 200])])
	assert_eq(PolicyBot.ticks_to_touch(s.ship, 128.0, 60.0, 0.0, -2.0, 2.0, 2.0), 12, "32 up, less the boxes' 10, at 2 a tick")
	assert_eq(PolicyBot.ticks_to_touch(s.ship, 128.0, 200.0, 0.0, -2.0, 2.0, 2.0), -1, "too far to matter yet")
	assert_eq(PolicyBot.ticks_to_touch(s.ship, 128.0, 60.0, 0.0, 2.0, 2.0, 2.0), -1, "going away")


func test_it_returns_to_its_home_row() -> void:
	var s: Simulation = SimFixture.sim([SimFixture.entry(500, [128, 200])])
	s.ship.y = 60.0
	assert_true(SimInput.held(_steady_bot().next(s), SimInput.DOWN))
	s.ship.y = 10.0
	assert_true(SimInput.held(_steady_bot().next(s), SimInput.UP))


func test_one_seed_always_flies_the_same_and_the_bot_has_its_own_random_source() -> void:
	var texts: Array[String] = []
	for round: int in 2:
		var s: Simulation = Simulation.new(DataLoader.stage_data("fixture_min"), SimRng.new(4))
		var bot: PolicyBot = PolicyBot.new(4)
		assert_not_same(bot.rng, s.rng)
		while not s.ended and s.tick < 3000:
			s.step(bot.next(s))
		texts.append(s.events.text())
	assert_eq(texts[0], texts[1])


func _field(types: Array) -> Simulation:
	var d: SimData = SimFixture.data()
	d.enemies["heavy"] = {"hp": 48, "hit": [20, 12], "points": 0, "ammo": 0, "layer": "air"}
	d.roles["battloid"] = {"top_down": {"speed": 1.0, "hit": [6, 7], "job": "test"}}
	d.guns["laser"] = {"form": "battloid", "top_down": {"every": 14, "cap": 4, "bullets": [{"from": [0, 8], "velocity": [0, 9], "damage": 4, "hit": [1, 7]}]}}
	d.hulls["chimera"]["guns"] = {"fighter": ["twin"], "guardian": ["spread"], "battloid": ["laser"]}
	d.stage["timeline"] = []
	for i: int in types.size():
		var entry: Dictionary = SimFixture.entry(1, [40 + i * 40, 200])
		entry["spawn"] = types[i]
		d.stage["timeline"].append(entry)
	var s: Simulation = Simulation.new(d, SimRng.new(1))
	s.step(0)
	return s


func test_the_bot_wants_the_form_the_role_table_gives() -> void:
	assert_eq(PolicyBot.wanted_form(_field(["fighter"])), "fighter")
	assert_eq(PolicyBot.wanted_form(_field(["fighter", "fighter", "fighter"])), "guardian", "a crowd")
	assert_eq(PolicyBot.wanted_form(_field(["fighter", "heavy"])), "battloid", "a heavy target")
	assert_eq(PolicyBot.wanted_form(_field(["heavy", "fighter", "fighter", "fighter"])), "battloid", "a heavy target comes before a crowd")


func test_the_bot_presses_transform_until_it_is_in_that_form_and_then_stays() -> void:
	var s: Simulation = _field(["fighter", "heavy"])
	var bot: PolicyBot = _steady_bot()
	var presses: int = 0
	for i: int in 12:
		var input: int = bot.next(s)
		if SimInput.held(input, SimInput.TRANSFORM):
			presses += 1
		s.step(input)
	assert_eq(s.ship.form, "battloid")
	assert_eq(presses, 2, "Fighter, Guardian, Battloid: two presses, each a fresh one")


func test_down_to_its_last_shield_with_a_hit_coming_the_bot_uses_the_special() -> void:
	var d: SimData = SimFixture.data()
	d.hulls["chimera"]["special"] = {"kind": "bomb", "uses": 1, "damage": 2, "safe_ticks": 30, "wait_ticks": 10}
	d.stage["timeline"] = [SimFixture.entry(500, [128, 200])]
	var s: Simulation = Simulation.new(d, SimRng.new(1))
	var bullet: SimBullet = SimBullet.new()
	bullet.x = 128.0
	bullet.y = 60.0
	bullet.vy = -2.0
	s.enemy_bullets.add(bullet)
	assert_false(SimInput.held(_steady_bot().next(s), SimInput.SPECIAL), "with shields to spare it only dodges")
	s.ship.shields = 1
	var bot: PolicyBot = _steady_bot()
	var input: int = bot.next(s)
	assert_true(SimInput.held(input, SimInput.SPECIAL))
	s.step(input)
	assert_eq([s.ship.specials, s.enemy_bullets.size()], [0, 0])
	assert_false(SimInput.held(bot.next(s), SimInput.SPECIAL), "none left, and nothing coming")


func test_as_a_battloid_the_bot_closes_on_a_heavy_target() -> void:
	var s: Simulation = _field(["heavy"])
	assert_eq(PolicyBot.home_row(s), 28.0, "not as a Fighter")
	s.ship.form = "battloid"
	assert_eq(PolicyBot.home_row(s), 120.0, "70 below it, and no further up than the limit")
	(s.targets.items[0] as SimTarget).y = 150.0
	assert_eq(PolicyBot.home_row(s), 80.0)
	(s.targets.items[0] as SimTarget).hp = 3
	assert_eq(PolicyBot.home_row(s), 80.0, "a heavy target nearly destroyed is still the Battloid's")
	assert_eq(PolicyBot.wanted_form(s), "battloid")
