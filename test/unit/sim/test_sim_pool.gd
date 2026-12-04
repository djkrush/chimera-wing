extends GutTest
## A pool with a cap: full means refuse.


func test_a_full_pool_refuses_and_keeps_what_it_has() -> void:
	var pool: SimPool = SimPool.new(2)
	var first: SimBullet = SimBullet.new()
	assert_true(pool.add(first))
	assert_true(pool.add(SimBullet.new()))
	assert_false(pool.add(SimBullet.new()))
	assert_eq(pool.size(), 2)
	assert_eq(pool.refused, 1)
	assert_same(pool.items[0], first, "the oldest is not removed")


func test_has_room() -> void:
	var pool: SimPool = SimPool.new(3)
	pool.add(SimBullet.new())
	assert_true(pool.has_room(2))
	assert_false(pool.has_room(3))


func test_sweep_drops_the_dead_and_keeps_the_order() -> void:
	var pool: SimPool = SimPool.new(4)
	var kept: Array[SimTarget] = []
	for i: int in 4:
		var target: SimTarget = SimTarget.new()
		target.alive = i % 2 == 0
		pool.add(target)
		if target.alive:
			kept.append(target)
	pool.sweep()
	assert_eq(pool.size(), 2)
	assert_same(pool.items[0], kept[0])
	assert_same(pool.items[1], kept[1])
	assert_true(pool.add(SimTarget.new()), "room again after a sweep")
