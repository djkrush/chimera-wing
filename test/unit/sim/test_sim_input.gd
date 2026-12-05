extends GutTest
## One input record a tick: eight bits, the top one always zero.


func test_the_bits_in_order_from_the_lowest() -> void:
	assert_eq([SimInput.LEFT, SimInput.RIGHT, SimInput.UP, SimInput.DOWN, SimInput.FIRE, SimInput.SPECIAL, SimInput.TRANSFORM],
			[1, 2, 4, 8, 16, 32, 64])


func test_opposite_directions_cancel() -> void:
	assert_eq(SimInput.clean(SimInput.LEFT | SimInput.RIGHT | SimInput.FIRE), SimInput.FIRE)
	assert_eq(SimInput.clean(SimInput.UP | SimInput.DOWN | SimInput.LEFT), SimInput.LEFT)
	assert_eq(SimInput.clean(SimInput.LEFT | SimInput.UP), SimInput.LEFT | SimInput.UP)


func test_the_unused_bit_is_always_zero() -> void:
	assert_eq(SimInput.clean(128 | SimInput.FIRE), SimInput.TRANSFORM_BACK | SimInput.FIRE, "the eighth bit is L")
	assert_eq(SimInput.clean(255), SimInput.FIRE | SimInput.SPECIAL | SimInput.TRANSFORM | SimInput.TRANSFORM_BACK)


func test_axes() -> void:
	assert_eq(SimInput.across(SimInput.RIGHT), 1)
	assert_eq(SimInput.across(SimInput.LEFT), -1)
	assert_eq(SimInput.across(0), 0)
	assert_eq(SimInput.forward(SimInput.UP), 1)
	assert_eq(SimInput.forward(SimInput.DOWN), -1)


func test_a_fresh_press_is_the_tick_the_button_goes_down() -> void:
	assert_true(SimInput.pressed(SimInput.TRANSFORM, 0, SimInput.TRANSFORM))
	assert_false(SimInput.pressed(SimInput.TRANSFORM, SimInput.TRANSFORM, SimInput.TRANSFORM))
	assert_false(SimInput.pressed(0, SimInput.TRANSFORM, SimInput.TRANSFORM))
	assert_true(SimInput.held(SimInput.FIRE | SimInput.LEFT, SimInput.FIRE))
