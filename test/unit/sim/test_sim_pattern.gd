extends GutTest
## When a pattern fires and how each bullet kind flies.

const EVERY_20: Dictionary = {"first": [10, 10], "every": 20, "bullets": [{"kind": "straight", "speed": 2.0}]}
const ONCE: Dictionary = {"first": [5, 9], "every": 0, "bullets": [{"kind": "aim", "speed": 2.0}]}


func test_the_first_shot_is_drawn_from_the_range_by_the_play_source() -> void:
	assert_eq(SimPattern.first_fire(EVERY_20, SimRng.new(1)), 10)
	assert_eq(SimPattern.first_fire(ONCE, SimRng.new(1)), 5 + 270369 % 5)
	var rng: SimRng = SimRng.new(3)
	for i: int in 50:
		assert_between(SimPattern.first_fire(ONCE, rng), 5, 9)


func test_due_on_the_first_tick_and_every_so_many_after() -> void:
	assert_false(SimPattern.due(EVERY_20, 10, 9))
	assert_true(SimPattern.due(EVERY_20, 10, 10))
	assert_false(SimPattern.due(EVERY_20, 10, 11))
	assert_true(SimPattern.due(EVERY_20, 10, 30))
	assert_true(SimPattern.due(EVERY_20, 10, 50))


func test_every_zero_fires_once() -> void:
	assert_true(SimPattern.due(ONCE, 7, 7))
	assert_false(SimPattern.due(ONCE, 7, 8))
	assert_false(SimPattern.due(ONCE, 7, 14))


func test_no_pattern_never_fires() -> void:
	assert_false(SimPattern.due({}, -1, 10))


func test_an_aimed_bullet_flies_at_where_the_ship_is() -> void:
	var v: Array[float] = SimPattern.velocity("aimed", 5.0, 0.0, 0.0, 30.0, -40.0)
	assert_almost_eq(v[0], 3.0, 0.0001)
	assert_almost_eq(v[1], -4.0, 0.0001)


func test_a_straight_bullet_flies_back_down_the_field() -> void:
	assert_eq(SimPattern.velocity("straight", 2.0, 50.0, 100.0, 0.0, 0.0), [0.0, -2.0])
	assert_eq(SimPattern.velocity("aimed", 2.0, 50.0, 100.0, 50.0, 100.0), [0.0, -2.0], "on top of the ship: straight down")


func test_faults_are_named() -> void:
	var good: Dictionary = SimFixture.data().patterns
	assert_eq(SimPattern.problems(good).size(), 0)
	var bad: Dictionary = {"kinds": {"odd": {"hit": [2], "flight": "curly"}},
			"patterns": {"p": {"first": [9, 5], "every": -1, "bullets": [{"kind": "none", "speed": 0}]}, "q": {"first": [1, 2], "every": 1, "bullets": []}}}
	assert_eq(SimPattern.problems(bad).size(), 7)
