extends GutTest
## The screen that picks each form's gun before a stage, and the HUD's lines for the form and the armor plate.


func _data() -> SimData:
	var d: SimData = SimFixture.data()
	d.guns["pod"] = {"name": "GUN POD", "form": "fighter", "top_down": {"every": 20, "cap": 9, "bullets": [{"from": [0, 6], "velocity": [0, 8], "damage": 3, "hit": [1, 3]}]}}
	d.guns["twin"]["name"] = "TWIN CANNON"
	d.hulls["chimera"]["guns"] = {"fighter": ["twin", "pod"], "guardian": ["spread"]}
	return d


func _screen(before: Dictionary = {}) -> LoadoutScreen:
	var screen: LoadoutScreen = LoadoutScreen.new()
	autofree(screen)
	screen.setup(_data(), "chimera", before)
	return screen


func test_it_starts_on_each_forms_first_gun_or_the_last_flights_picks() -> void:
	assert_eq(_screen().picks, {"fighter": "twin", "guardian": "spread"})
	assert_eq(_screen({"fighter": "pod", "guardian": "gone"}).picks, {"fighter": "pod", "guardian": "spread"})


func test_left_and_right_step_a_forms_guns_and_go_round() -> void:
	var screen: LoadoutScreen = _screen()
	screen.change(1)
	assert_eq(screen.picks["fighter"], "pod")
	screen.change(1)
	assert_eq(screen.picks["fighter"], "twin")
	screen.change(-1)
	assert_eq(screen.picks["fighter"], "pod")


func test_up_and_down_pick_the_form_and_a_form_with_one_gun_stays_on_it() -> void:
	var screen: LoadoutScreen = _screen()
	screen.move(1)
	assert_eq(screen.row, 1)
	screen.change(1)
	assert_eq(screen.picks, {"fighter": "twin", "guardian": "spread"})
	screen.move(1)
	assert_eq(screen.row, 0, "round to the top")
	screen.move(-1)
	assert_eq(screen.row, 1)


func test_a_row_shows_the_form_and_the_guns_name() -> void:
	var screen: LoadoutScreen = _screen()
	assert_eq(screen.row_text(0), ["FIGHTER", "< TWIN CANNON >"] as Array[String])
	assert_eq(screen.row_text(1), ["GUARDIAN", "SPREAD (ONLY GUN)"] as Array[String], "a gun with no name in the data shows its id")


func test_every_text_of_the_screen_and_every_shipped_guns_name_is_in_the_font_and_fits() -> void:
	var chars: String = AssetMap.font(AssetMap.read()).get("chars", "")
	var texts: Array[String] = []
	texts.append_array(LoadoutScreen.TEXTS)
	var names: Dictionary = StageRunner.gun_names(DataLoader.stage_data("fixture_ship"))
	assert_gt(names.size(), 2)
	for gun: String in names:
		texts.append("< %s >" % names[gun])
		texts.append("%s (%s)" % [names[gun], LoadoutScreen.ONLY])
		texts.append(Hud.form_line("battloid", gun, names))
	for text: String in texts:
		assert_eq(BitmapText.missing(text, chars), "", text)
		assert_lte(text.length(), 27, text + ": inside the row's frame")


func test_the_huds_form_and_armor_lines() -> void:
	assert_eq(Hud.form_line("fighter", "twin", {"twin": "TWIN CANNON"}), "FIGHTER: TWIN CANNON")
	var ship: SimShip = SimShip.new()
	assert_eq(Hud.armor_line(ship), "", "a hull with no armor shows nothing")
	ship.plates_max = 1
	ship.plates = 1
	assert_eq(Hud.armor_line(ship), "ARMOR")
	ship.plates = 0
	ship.mend = 600
	assert_eq(Hud.armor_line(ship), "ARMOR IN 10")
	ship.mend = 61
	assert_eq(Hud.armor_line(ship), "ARMOR IN 2")


func test_the_build_line_shown_on_pause_and_on_the_loadout_screen() -> void:
	var chars: String = AssetMap.font(AssetMap.read()).get("chars", "")
	var clean: String = Hud.build_line({"commit": "a05068d", "dirty": false, "date": "2026-12-04 05:41"}, false)
	assert_eq(clean, "BUILD A05068D 2026-12-04 05:41")
	var dirty: String = Hud.build_line({"commit": "a05068d", "dirty": true, "date": "2026-12-04 05:41"}, false)
	assert_eq(dirty, "BUILD A05068D+ 2026-12-04 05:41", "made from uncommitted changes")
	assert_eq(Hud.build_line({"commit": "a05068d"}, true), "BUILD: FROM SOURCE", "the stamp on disk is the last export's, not this run's")
	assert_eq(Hud.build_line({}, false), "BUILD: NO STAMP")
	for line: String in [clean, dirty, "BUILD: FROM SOURCE", "BUILD: NO STAMP"]:
		assert_eq(BitmapText.missing(line, chars), "", line)
		assert_lte(line.length(), 32, line)


func test_a_change_of_form_closes_the_old_picture_and_opens_the_new() -> void:
	assert_eq(StageView.morph_step(12, "fighter", "guardian"), ["fighter", 1.0])
	assert_eq(StageView.morph_step(9, "fighter", "guardian"), ["fighter", 0.5])
	assert_eq(StageView.morph_step(6, "fighter", "guardian"), ["guardian", 0.0], "the turn: a line")
	assert_eq(StageView.morph_step(3, "fighter", "guardian"), ["guardian", 0.5])
	assert_eq(StageView.morph_step(1, "fighter", "guardian")[0], "guardian")
