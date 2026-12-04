extends GutTest
## One bullet.


func test_a_bullet_moves_by_its_velocity() -> void:
	var bullet: SimBullet = SimBullet.new()
	bullet.x = 10.0
	bullet.y = 20.0
	bullet.vx = 0.5
	bullet.vy = 6.0
	bullet.move()
	bullet.move()
	assert_eq(bullet.x, 11.0)
	assert_eq(bullet.y, 32.0)


func test_a_new_bullet_is_alive_does_one_damage_and_belongs_to_no_one() -> void:
	var bullet: SimBullet = SimBullet.new()
	assert_true(bullet.alive)
	assert_eq(bullet.damage, 1)
	assert_eq(bullet.kind, "")
	assert_eq(bullet.gun, "")


func test_a_bullet_ages_and_is_spent_when_its_life_runs_out() -> void:
	var b: SimBullet = SimBullet.new()
	b.life = 2
	b.launch()
	b.move()
	assert_false(b.spent())
	b.move()
	assert_true(b.spent())
	var forever: SimBullet = SimBullet.new()
	forever.move()
	assert_false(forever.spent(), "no life: it lasts as long as it is on the field")


func test_a_wave_sways_to_the_side_of_whichever_way_it_flies() -> void:
	var b: SimBullet = SimBullet.new()
	b.x = 50.0
	b.y = 50.0
	b.vx = 4.0
	b.sway = 6.0
	b.sway_ticks = 4
	b.launch()
	assert_almost_eq(b.y, 50.0, 0.0001)
	b.move()
	assert_almost_eq(b.x, 54.0, 0.0001)
	assert_almost_eq(b.y, 44.0, 0.0001, "flying across, it sways along the field")
	var other: SimBullet = SimBullet.new()
	other.vy = 4.0
	other.sway = 6.0
	other.sway_ticks = 4
	other.sway_start = 0.5
	other.launch()
	other.move()
	assert_almost_eq(other.x, -6.0, 0.0001, "half a turn in, it starts the other way: two of them make a helix")
