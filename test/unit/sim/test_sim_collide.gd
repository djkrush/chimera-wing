extends GutTest
## The box test.


func test_overlapping_boxes() -> void:
	assert_true(SimCollide.boxes(0.0, 0.0, 4.0, 5.0, 5.0, 6.0, 2.0, 2.0))


func test_boxes_that_only_touch_do_not_overlap() -> void:
	assert_false(SimCollide.boxes(0.0, 0.0, 4.0, 5.0, 6.0, 0.0, 2.0, 2.0))
	assert_true(SimCollide.boxes(0.0, 0.0, 4.0, 5.0, 5.99, 0.0, 2.0, 2.0))


func test_both_axes_must_overlap() -> void:
	assert_false(SimCollide.boxes(0.0, 0.0, 4.0, 5.0, 0.0, 7.0, 2.0, 2.0))
	assert_false(SimCollide.boxes(0.0, 0.0, 4.0, 5.0, 6.0, 7.0, 2.0, 2.0))
	assert_true(SimCollide.boxes(0.0, 0.0, 4.0, 5.0, 0.0, 6.9, 2.0, 2.0))


func test_it_is_the_same_either_way_round() -> void:
	assert_eq(SimCollide.boxes(1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 1.0, 1.0), SimCollide.boxes(5.0, 6.0, 1.0, 1.0, 1.0, 2.0, 3.0, 4.0))
