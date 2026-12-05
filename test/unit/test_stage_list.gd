extends GutTest
## The stage list (it took the loadout screen's place): the stage, its boss on or off, each form's gun, START.


func _data() -> SimData:
	var d: SimData = SimFixture.data()
	d.guns["pod"] = {"name": "GUN POD", "form": "fighter", "top_down": {"every": 20, "cap": 9, "bullets": [{"from": [0, 6], "velocity": [0, 8], "damage": 3, "hit": [1, 3]}]}}
	d.guns["twin"]["name"] = "TWIN CANNON"
	d.hulls["chimera"]["guns"] = {"fighter": ["twin", "pod"], "guardian": ["spread"]}
	return d


func _offered() -> Array[Dictionary]:
	return StageList.offered_from({"fixture_x": {"name": "PROVING: X"}, "orbit": {"name": "EARTH ORBIT", "boss": "picket"},
			"hidden": {"mode": "top_down"}, "alps": {"name": "ALPS"}})


func _list(stage_id: String = "", before: Dictionary = {}, boss_on: bool = true) -> StageList:
	var list: StageList = StageList.new()
	autofree(list)
	list.setup(_offered(), _data(), "chimera", stage_id, before, boss_on)
	return list


func test_stages_with_a_name_are_offered_by_name_with_proving_stages_last() -> void:
	var ids: Array = _offered().map(func(s: Dictionary) -> String: return s["id"])
	assert_eq(ids, ["alps", "orbit", "fixture_x"])
	assert_eq(_offered()[1]["boss"], "picket")


func test_every_shipped_stage_is_offered() -> void:
	var shipped: Array[Dictionary] = StageList.offered_from(DataLoader.stages())
	assert_eq(shipped.size(), DataLoader.stages().size(), "a stage file without a name could not be started")
	assert_gte(shipped.size(), 3)


func test_it_starts_on_the_named_stage_with_the_last_flights_choices() -> void:
	assert_eq(_list().stage, 0)
	var list: StageList = _list("orbit", {"fighter": "pod", "guardian": "gone"}, false)
	assert_eq(list.stages[list.stage]["id"], "orbit")
	assert_eq(list.picks, {"fighter": "pod", "guardian": "spread"})
	assert_false(list.with_boss)


func test_the_boss_row_shows_only_for_a_stage_with_a_boss() -> void:
	var list: StageList = _list()
	assert_eq(list.rows(), ["stage", "fighter", "guardian", "start"] as Array[String])
	list.change(1)
	assert_eq(list.rows(), ["stage", "boss", "fighter", "guardian", "start"] as Array[String])
	assert_eq(list.row_text("boss"), ["BOSS", "< ON >"] as Array[String])


func test_left_and_right_change_the_picked_row_and_go_round() -> void:
	var list: StageList = _list("orbit")
	list.change(-1)
	assert_eq(list.stages[list.stage]["id"], "alps")
	list.change(-1)
	assert_eq(list.stages[list.stage]["id"], "fixture_x", "round to the last")
	list.change(1)
	list.change(1)
	list.move(1)
	list.change(1)
	assert_false(list.with_boss)
	list.move(1)
	list.change(1)
	assert_eq(list.picks["fighter"], "pod")
	list.change(1)
	assert_eq(list.picks["fighter"], "twin")
	list.move(1)
	list.change(1)
	assert_eq(list.picks["guardian"], "spread", "a form with one gun stays on it")
	assert_eq(list.row_text("guardian"), ["GUARDIAN", "SPREAD (ONLY GUN)"] as Array[String])
	assert_eq(list.row_text("fighter"), ["FIGHTER", "< TWIN CANNON >"] as Array[String])


func test_the_pick_stays_on_a_row_when_the_boss_row_goes() -> void:
	var list: StageList = _list("orbit")
	list.move(-1)
	assert_eq(list.rows()[list.row], "start", "up from the top goes round to START")
	list.row = 0
	list.change(1)
	assert_eq(list.row, 0)


func test_fire_on_start_gives_the_flight_and_elsewhere_steps_the_row() -> void:
	var list: StageList = _list("orbit")
	watch_signals(list)
	list.press()
	assert_signal_not_emitted(list, "chosen")
	assert_eq(list.stages[list.stage]["id"], "fixture_x", "fire on the stage row steps it")
	list.change(-1)
	list.move(-1)
	list.press()
	assert_signal_emitted_with_parameters(list, "chosen", ["orbit", {"fighter": "twin", "guardian": "spread"}, true])


func test_a_stage_with_no_boss_is_never_flown_with_one() -> void:
	var list: StageList = _list("alps")
	watch_signals(list)
	list.move(-1)
	list.press()
	assert_signal_emitted_with_parameters(list, "chosen", ["alps", {"fighter": "twin", "guardian": "spread"}, false])


func test_every_text_of_the_list_and_every_shipped_name_is_in_the_font_and_fits() -> void:
	var chars: String = AssetMap.font(AssetMap.read()).get("chars", "")
	var texts: Array[String] = []
	texts.append_array(StageList.TEXTS)
	var names: Dictionary = StageRunner.gun_names(DataLoader.stage_data("fixture_ship"))
	assert_gt(names.size(), 2)
	for gun: String in names:
		texts.append("< %s >" % names[gun])
		texts.append("%s (%s)" % [names[gun], StageList.ONLY])
	for offered: Dictionary in StageList.offered_from(DataLoader.stages()):
		texts.append("< %s >" % offered["name"])
	for text: String in texts:
		assert_eq(BitmapText.missing(text, chars), "", text)
		assert_lte(text.length(), 27, text + ": inside the row's frame")


func test_a_builds_list_leaves_the_proving_stages_out() -> void:
	var shown: Array[Dictionary] = StageList.offered_from(DataLoader.stages(), false)
	assert_gt(shown.size(), 0)
	for offered: Dictionary in shown:
		assert_false(String(offered["name"]).begins_with("PROVING"), offered["name"])
	assert_gt(StageList.offered_from(DataLoader.stages()).size(), shown.size(), "from source they are still listed")
