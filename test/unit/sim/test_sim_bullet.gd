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
