extends GutTest
## The seeded random source: xorshift32 with shifts 13, 17 and 5.


func test_seed_1_gives_the_three_known_numbers() -> void:
	var rng: SimRng = SimRng.new(1)
	assert_eq(rng.next(), 270369)
	assert_eq(rng.next(), 67634689)
	assert_eq(rng.next(), 2647435461)


func test_a_seed_of_zero_is_replaced_by_one() -> void:
	assert_eq(SimRng.new(0).next(), 270369)


func test_the_state_stays_within_32_bits() -> void:
	var rng: SimRng = SimRng.new(0xFFFFFFFF)
	for i: int in 1000:
		var value: int = rng.next()
		assert_between(value, 1, 0xFFFFFFFF)
		if value < 1 or value > 0xFFFFFFFF:
			return


func test_below_is_the_next_value_modulo_n() -> void:
	assert_eq(SimRng.new(1).below(1000), 270369 % 1000)
	assert_eq(SimRng.new(1).between(40, 80), 40 + 270369 % 41)


func test_chance_is_the_next_value_below_p_times_2_to_the_32() -> void:
	assert_true(SimRng.new(1).chance(270370.0 / 4294967296.0))
	assert_false(SimRng.new(1).chance(270369.0 / 4294967296.0))
	assert_false(SimRng.new(1).chance(0.0))
	assert_true(SimRng.new(1).chance(1.0))


func test_two_sources_with_one_seed_agree_and_do_not_share_state() -> void:
	var a: SimRng = SimRng.new(7)
	var b: SimRng = SimRng.new(7)
	a.next()
	assert_eq(b.next(), SimRng.new(7).next())
	assert_ne(a.state, SimRng.new(7).state)
