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
