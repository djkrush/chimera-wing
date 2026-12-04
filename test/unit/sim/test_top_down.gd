extends GutTest
## The top-down rule set.


func test_the_field_is_the_screen() -> void:
	assert_eq([SimTopDown.ACROSS, SimTopDown.FORWARD], [256.0, 224.0])
	assert_eq(SimTopDown.MODE, "top_down")


func test_the_stick_moves_one_step_on_each_axis() -> void:
	assert_eq(SimTopDown.move(100.0, 100.0, SimInput.RIGHT, 2.4), [102.4, 100.0])
	assert_eq(SimTopDown.move(100.0, 100.0, SimInput.LEFT | SimInput.UP, 2.0), [98.0, 102.0], "a diagonal is not slowed")
	assert_eq(SimTopDown.move(100.0, 100.0, SimInput.DOWN, 2.0), [100.0, 98.0], "down the screen is back along the field")
	assert_eq(SimTopDown.move(100.0, 100.0, SimInput.FIRE, 2.0), [100.0, 100.0])


func test_the_ship_is_held_inside_the_field() -> void:
	assert_eq(SimTopDown.move(9.0, 9.0, SimInput.LEFT | SimInput.DOWN, 2.4), [8.0, 8.0])
	assert_eq(SimTopDown.move(247.0, 215.0, SimInput.RIGHT | SimInput.UP, 2.4), [248.0, 216.0])


func test_off_field_is_past_the_edge_by_more_than_the_allowance() -> void:
	assert_false(SimTopDown.off_field(-8.0, 100.0, 8.0))
	assert_true(SimTopDown.off_field(-8.1, 100.0, 8.0))
	assert_true(SimTopDown.off_field(100.0, 232.1, 8.0))
	assert_false(SimTopDown.off_field(128.0, 236.0, SimTopDown.TARGET_PAST), "where the fixture's enemies spawn")
	assert_true(SimTopDown.off_field(128.0, -16.5, SimTopDown.TARGET_PAST))
