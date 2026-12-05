extends GutTest
## The policy bot flies the fixture stage on seeds 1 to 20. This fails only at the extremes: the bot clears none
## of the 20, or it clears all 20 with the ship's shields at zero. Everything between is for a person to read.

const SEEDS: int = 20
const LIMIT: int = 6000


func _clears(stage_id: String, shields: int) -> int:
	var cleared: int = 0
	for seed_value: int in range(1, SEEDS + 1):
		var sim: Simulation = Simulation.new(DataLoader.stage_data(stage_id), SimRng.new(seed_value), "chimera", shields)
		var bot: PolicyBot = PolicyBot.new(seed_value)
		while not sim.ended and sim.tick < LIMIT:
			sim.step(bot.next(sim))
		if sim.result == "cleared":
			cleared += 1
	return cleared


func test_the_bot_clears_the_fixture_stage_on_some_seed() -> void:
	var cleared: int = _clears("fixture_min", -1)
	gut.p("fixture_min: the bot cleared %d of %d" % [cleared, SEEDS])
	assert_gt(cleared, 0, "a stage the bot never clears may not be clearable")


func test_with_no_shields_the_bot_does_not_clear_every_seed() -> void:
	var cleared: int = _clears("fixture_min", 0)
	gut.p("fixture_min with shields at zero: the bot cleared %d of %d" % [cleared, SEEDS])
	assert_lt(cleared, SEEDS, "a stage that never hits the bot has no teeth")


func test_on_the_ship_stage_the_bot_clears_some_seed_and_uses_all_three_forms() -> void:
	var cleared: int = 0
	var ticks: Dictionary = {"fighter": 0, "guardian": 0, "battloid": 0}
	for seed_value: int in range(1, SEEDS + 1):
		var sim: Simulation = Simulation.new(DataLoader.stage_data("fixture_ship"), SimRng.new(seed_value))
		var bot: PolicyBot = PolicyBot.new(seed_value)
		while not sim.ended and sim.tick < LIMIT:
			sim.step(bot.next(sim))
		cleared += 1 if sim.result == "cleared" else 0
		for form: String in ticks:
			ticks[form] += int(sim.form_ticks[form])
	gut.p("fixture_ship: the bot cleared %d of %d; ticks by form %s" % [cleared, SEEDS, str(ticks)])
	assert_gt(cleared, 0, "a stage the bot never clears may not be clearable")
	for form: String in ticks:
		assert_gt(ticks[form], 0, form)


## The real stage on five seeds (a flight is about 9,000 ticks; it has no boss for now: the owner, 2026-12-05).
## Fails only at the extremes.
func test_the_bot_clears_the_top_down_stage_on_some_seed_and_is_hit_on_the_way() -> void:
	var cleared: int = 0
	var hits: int = 0
	var bonuses: int = 0
	for seed_value: int in range(1, 6):
		var sim: Simulation = Simulation.new(DataLoader.stage_data("orbit_patrol"), SimRng.new(seed_value))
		var bot: PolicyBot = PolicyBot.new(seed_value)
		while not sim.ended and sim.tick < 16000:
			sim.step(bot.next(sim))
		cleared += 1 if sim.result == "cleared" else 0
		hits += sim.hits
		bonuses += 1 if "\n".join(sim.events.lines).contains(" bonus ") else 0
		assert_eq(sim.targets.refused, 0, "the pool never refused a plane")
	gut.p("orbit_patrol: the bot cleared %d of 5, took %d hits, won the squadron bonus on %d" % [cleared, hits, bonuses])
	assert_gt(cleared, 0, "a stage the bot never clears may not be clearable")
	assert_gt(hits, 0, "a stage that never hits the bot has no teeth")

