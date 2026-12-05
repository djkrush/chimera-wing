extends GutTest
## The side-view rule set and the mode object the simulation asks.


func test_the_field_is_the_screen_over_a_ground_line() -> void:
	assert_eq([SimSideView.FORWARD, SimSideView.UP, SimSideView.GROUND], [256.0, 224.0, 24.0])
	assert_eq(SimSideView.MODE, "side_view")


func test_the_stick_moves_the_ship_forward_and_up() -> void:
	assert_eq(SimSideView.move(100.0, 100.0, SimInput.RIGHT, 2.4), [102.4, 100.0], "right is forward")
	assert_eq(SimSideView.move(100.0, 100.0, SimInput.LEFT | SimInput.UP, 2.0), [98.0, 102.0], "a diagonal is not slowed")
	assert_eq(SimSideView.move(100.0, 100.0, SimInput.DOWN, 2.0), [100.0, 98.0])


func test_the_ship_stays_on_the_field_and_off_the_ground() -> void:
	assert_eq(SimSideView.move(9.0, 35.0, SimInput.LEFT | SimInput.DOWN, 2.4), [8.0, 34.0], "10 above the ground line")
	assert_eq(SimSideView.move(247.0, 215.0, SimInput.RIGHT | SimInput.UP, 2.4), [248.0, 216.0])


func test_off_the_field_and_at_the_ground() -> void:
	assert_false(SimSideView.off_field(264.0, 100.0, 8.0))
	assert_true(SimSideView.off_field(264.1, 100.0, 8.0))
	assert_true(SimSideView.off_field(100.0, 15.9, 8.0), "under the ground is off the field")
	assert_true(SimSideView.grounded(24.0))
	assert_false(SimSideView.grounded(24.1))
