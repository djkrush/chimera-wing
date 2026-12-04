extends GutTest
## Where a path puts a target.

const LINE: Dictionary = {"curve": "line", "velocity": [0.5, -1.5]}
const SINE: Dictionary = {"curve": "sine", "velocity": [0, -1], "sway": [24, 120]}


func test_a_line_is_velocity_times_age() -> void:
	assert_eq(SimPath.across(LINE, 10), 5.0)
	assert_eq(SimPath.forward(LINE, 10), -15.0)
	assert_eq(SimPath.across(LINE, 0), 0.0)


func test_a_sine_sways_across_one_full_turn_every_period() -> void:
	assert_almost_eq(SimPath.across(SINE, 30), 24.0, 0.0001, "a quarter turn is the full sway")
	assert_almost_eq(SimPath.across(SINE, 60), 0.0, 0.0001)
	assert_almost_eq(SimPath.across(SINE, 90), -24.0, 0.0001)
	assert_almost_eq(SimPath.across(SINE, 120), 0.0, 0.0001)
	assert_eq(SimPath.forward(SINE, 90), -90.0, "the sway does not change the way down")


func test_faults_are_named() -> void:
	assert_eq(SimPath.problems("ok", LINE).size(), 0)
	assert_eq(SimPath.problems("ok", SINE).size(), 0)
	assert_eq(SimPath.problems("bad", {"curve": "loop", "velocity": [0, 0]}).size(), 1)
	assert_eq(SimPath.problems("bad", {"curve": "line", "velocity": [0]}).size(), 1)
	assert_eq(SimPath.problems("bad", {"curve": "sine", "velocity": [0, 0], "sway": [24, 0]}).size(), 1)
