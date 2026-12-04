extends GutTest
## The ship's own state.


func test_the_next_form_goes_round_the_forms_the_hull_has() -> void:
	var ship: SimShip = SimShip.new()
	ship.forms = ["fighter", "guardian", "battloid"]
	ship.form = "fighter"
	assert_eq(ship.next_form(), "guardian")
	ship.form = "battloid"
	assert_eq(ship.next_form(), "fighter")


func test_a_hull_with_one_form_stays_in_it() -> void:
	var ship: SimShip = SimShip.new()
	ship.forms = ["fighter"]
	ship.form = "fighter"
	assert_eq(ship.next_form(), "fighter")


func test_a_new_ship_is_alive_and_has_not_fired() -> void:
	var ship: SimShip = SimShip.new()
	assert_true(ship.alive)
	assert_false(ship.fired)
	assert_eq(ship.invulnerable, 0)
