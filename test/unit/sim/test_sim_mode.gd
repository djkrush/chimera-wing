extends GutTest
## The mode object the simulation and a boss ask: one rule set a mode, and what a flown boss does in side view.


func test_the_mode_object_of_each_mode() -> void:
	var top: SimMode = SimMode.of("top_down")
	assert_eq([top.name, top.axis, top.span, top.start_x, top.start_y, top.has_ground], ["top_down", 1, 224.0, 128.0, 28.0, false])
	assert_false(top.grounded(0.0), "top-down has no ground")
	assert_eq(top.along(3.0, 7.0), 7.0)
	var side: SimMode = SimMode.of("side_view")
	assert_eq([side.name, side.axis, side.span, side.start_x, side.start_y, side.ground], ["side_view", 0, 256.0, 48.0, 124.0, 24.0])
	assert_true(side.grounded(20.0))
	assert_eq(side.along(3.0, 7.0), 3.0)
	assert_eq(side.move(9.0, 35.0, SimInput.LEFT | SimInput.DOWN, 2.4), [8.0, 34.0])
	assert_eq(top.move(9.0, 9.0, SimInput.LEFT | SimInput.DOWN, 2.4), [8.0, 8.0])


func test_a_boss_step_laid_on_its_side() -> void:
	# A fan of one, straight "down the field": in side view that is back along forward, toward the ship's side.
	var fan: Array = SimBoss.volley_along(0, {"fire": "fan", "count": 1, "speed": 2.0}, 200.0, 60.0, 50.0, 60.0, 0)
	assert_almost_eq(float(fan[0][0]), -2.0, 0.0001)
	assert_almost_eq(float(fan[0][1]), 0.0, 0.0001)
	# Aimed at a ship straight above the gun: straight up.
	var aimed: Array = SimBoss.volley_along(0, {"fire": "aimed", "count": 1, "speed": 2.0}, 100.0, 40.0, 100.0, 140.0, 0)
	assert_almost_eq(float(aimed[0][0]), 0.0, 0.0001)
	assert_almost_eq(float(aimed[0][1]), 2.0, 0.0001)
	var same: Array = SimBoss.volley_along(1, {"fire": "aimed", "count": 1, "speed": 2.0}, 100.0, 150.0, 200.0, 150.0, 0)
	assert_eq(same, SimBoss.volley({"fire": "aimed", "count": 1, "speed": 2.0}, 100.0, 150.0, 200.0, 150.0, 0), "top-down is unchanged")


func test_a_hull_flown_over_runs_along_forward_in_side_view() -> void:
	var def: Dictionary = {"pass": {"across": 0, "length": 300, "speed": 1.0, "turn_ticks": 10}, "dying_ticks": 5, "parts": {}}
	var boss: SimBoss = SimBoss.new("fort", def, SimMode.of("side_view"))
	assert_eq([boss.x, boss.y], [406.0, 24.0], "its near end just past the right edge, standing on the ground")
	boss.move()
	assert_eq([boss.x, boss.y], [405.0, 24.0])
	for i: int in 560:
		boss.move()
	assert_true(boss.turning >= 0, "its far end has gone by the left edge: the ship comes about")
