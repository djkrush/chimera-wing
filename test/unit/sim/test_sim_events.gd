extends GutTest
## The ordered list of play events and its text form.


func test_a_line_is_tick_name_and_fields_with_single_spaces() -> void:
	var events: SimEvents = SimEvents.new()
	events.add(120, "spawn", ["fighter", 280, 200])
	events.add(180, "state", [2647435461, 128, 40, 2, 0, 4])
	assert_eq(events.text(), "120 spawn fighter 280 200\n180 state 2647435461 128 40 2 0 4\n")
	assert_eq(events.size(), 2)
	assert_eq(events.faults.size(), 0)


func test_an_empty_list_is_empty_text() -> void:
	assert_eq(SimEvents.new().text(), "")


func test_an_unknown_event_or_a_wrong_field_count_is_a_fault_and_not_a_line() -> void:
	var events: SimEvents = SimEvents.new()
	events.add(1, "nonsense", [])
	events.add(2, "spawn", ["fighter"])
	assert_eq(events.size(), 0)
	assert_eq(events.faults.size(), 2)


func test_every_event_of_the_plan_has_its_fields() -> void:
	assert_eq(SimEvents.FIELDS.keys(), ["stage_start", "spawn", "form", "hit", "armor", "kill", "special", "state", "sum", "stage_end", "bonus", "drop", "pickup", "boss_start", "boss_part", "boss_pass", "boss_end"])
	assert_eq(SimEvents.FIELDS["stage_start"].size(), 9)
	assert_eq(SimEvents.FIELDS["sum"].size(), 7)
	assert_eq(SimEvents.FIELDS["stage_end"], ["result", "ticks", "hits", "kills", "spawned", "score"])


func test_a_line_parses_back_to_named_fields() -> void:
	var parsed: Dictionary = SimEvents.parse_line("220 kill fighter twin")
	assert_eq(parsed, {"tick": 220, "name": "kill", "fields": {"type": "fighter", "by": "twin"}})
	assert_eq(SimEvents.parse_line("x kill fighter twin"), {})
	assert_eq(SimEvents.parse_line("220 kill fighter"), {})
	assert_eq(SimEvents.parse_line(""), {})
