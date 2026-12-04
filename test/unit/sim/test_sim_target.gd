extends GutTest
## One target and its single take-damage rule.


func test_damage_takes_hit_points_and_zero_destroys() -> void:
	var target: SimTarget = SimTarget.new()
	target.hp = 2
	assert_false(target.take(1))
	assert_true(target.alive)
	assert_true(target.take(1))
	assert_false(target.alive)


func test_more_damage_than_hit_points_destroys() -> void:
	var target: SimTarget = SimTarget.new()
	target.hp = 2
	assert_true(target.take(5))


func test_a_new_target_has_no_pattern() -> void:
	var target: SimTarget = SimTarget.new()
	assert_eq(target.first_fire, -1)
	assert_eq(target.layer, "air")
