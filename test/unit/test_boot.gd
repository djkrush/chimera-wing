extends GutTest
## The boot scene's reading of its command line, the input actions, and where output goes.

const MAIN: GDScript = preload("res://scripts/run/main.gd")


func test_the_stage_named_on_the_command_line_or_the_fixture() -> void:
	assert_eq(MAIN.stage_from(PackedStringArray([])), "fixture_ship")
	assert_eq(MAIN.stage_from(PackedStringArray(["--stage", "fixture_min"])), "fixture_min")
	assert_eq(MAIN.stage_from(PackedStringArray(["--stage", "no_such_stage"])), "fixture_ship")
	assert_eq(MAIN.stage_from(PackedStringArray(["--stage"])), "fixture_ship")


func test_the_guns_named_on_the_command_line() -> void:
	assert_eq(MAIN.text_after(PackedStringArray(["--bot", "--guns", "twin,spread,laser"]), "--guns"), "twin,spread,laser")
	assert_eq(MAIN.text_after(PackedStringArray(["--guns"]), "--guns"), "")
	assert_eq(MAIN.picks_from("twin,spread,laser"), {"fighter": "twin", "guardian": "spread", "battloid": "laser"})
	assert_eq(MAIN.picks_from("-,,laser"), {"battloid": "laser"}, "an empty place or a dash is no pick")
	assert_eq(MAIN.picks_from(""), {})


func test_the_number_after_a_flag() -> void:
	assert_eq(MAIN.numbers_after(PackedStringArray(["--bot", "--capture", "200"]), "--capture"), [200] as Array[int])
	assert_eq(MAIN.numbers_after(PackedStringArray(["--capture", "900,300,x"]), "--capture"), [300, 900] as Array[int], "a list, in rising order")
	assert_eq(MAIN.numbers_after(PackedStringArray(["--capture"]), "--capture"), [] as Array[int])
	assert_eq(MAIN.numbers_after(PackedStringArray([]), "--capture"), [] as Array[int])


func test_a_recording_named_on_the_command_line_is_read() -> void:
	var path: String = ProjectSettings.globalize_path("res://test/replays/fixture_boss_seed1_noboss.rec")
	var record: Recording = MAIN.replay_from(path)
	assert_not_null(record)
	assert_eq([record.stage, record.boss], ["fixture_boss", "-"])
	assert_null(MAIN.replay_from(""))
	assert_null(MAIN.replay_from(path + ".missing"))


func test_the_budget_run_keeps_every_pool_full_and_times_each_tick() -> void:
	var result: Dictionary = Budget.run(2, 30)
	assert_true(result["full"], "100 player bullets, 200 enemy bullets and 40 targets at the start of every tick")
	assert_eq((result["medians_ms"] as Array).size(), 2)
	assert_gt(float(result["median_ms"]), 0.0)
	assert_eq(result["limit_ms"], 2.0)


func test_a_play_seed_is_never_zero() -> void:
	for i: int in 20:
		assert_gt(MAIN.play_seed(), 0)


func test_every_action_is_defined_with_its_keyboard_key() -> void:
	var keys: Dictionary = {"move_left": KEY_LEFT, "move_right": KEY_RIGHT, "move_up": KEY_UP, "move_down": KEY_DOWN,
			"fire": KEY_Z, "special": KEY_X, "transform": KEY_S, "transform_back": KEY_A, "pause": KEY_ENTER, "flag": KEY_F, "save_recording": KEY_F9}
	for action: String in keys:
		assert_true(InputMap.has_action(action), action)
		var found: bool = false
		for event: InputEvent in InputMap.action_get_events(action):
			if event is InputEventKey and (event as InputEventKey).physical_keycode == keys[action]:
				found = true
		assert_true(found, action + " has its key")


const OWNERS_PAD: String = "0300c680790000001100000000000000"


func test_on_an_snes_pad_b_fires_and_a_is_the_special() -> void:
	# Godot names buttons by position: the bottom one (SNES B) is JOY_BUTTON_A, the right one (SNES A) JOY_BUTTON_B.
	var none: Array[Dictionary] = []
	assert_eq(InputSetup.pad_buttons("fire", none, {}), [[-1, JOY_BUTTON_A]] as Array[Array], "SNES B, the bottom button")
	assert_eq(InputSetup.pad_buttons("special", none, {}), [[-1, JOY_BUTTON_B]] as Array[Array], "SNES A, the right button")
	assert_eq(InputSetup.pad_buttons("transform", none, {}), [[-1, JOY_BUTTON_RIGHT_SHOULDER]] as Array[Array], "R: the next form")
	assert_eq(InputSetup.pad_buttons("transform_back", none, {}), [[-1, JOY_BUTTON_LEFT_SHOULDER]] as Array[Array], "L: the form before")
	assert_eq(InputSetup.pad_buttons("pause", none, {}), [[-1, JOY_BUTTON_START]] as Array[Array], "Start")
	assert_eq(InputSetup.pad_buttons("flag", none, {}), [] as Array[Array], "keyboard only")


func test_the_owners_pad_which_reports_b_and_a_swapped_has_its_own_layout() -> void:
	var layouts: Dictionary = InputSetup.read_layouts(DataLoader.read(InputSetup.BINDINGS))
	assert_true(layouts.has(OWNERS_PAD))
	var pads: Array[Dictionary] = [{"device": 0, "id": OWNERS_PAD}, {"device": 1, "id": "some-other-pad"}]
	assert_eq(InputSetup.pad_buttons("fire", pads, layouts), [[0, 1], [1, JOY_BUTTON_A]] as Array[Array],
			"his pad sends button 1 for its B; any other pad keeps Godot's own position")
	assert_eq(InputSetup.pad_buttons("special", pads, layouts), [[0, 0], [1, JOY_BUTTON_B]] as Array[Array])
	assert_eq(InputSetup.pad_buttons("pause", pads, layouts), [[0, 6], [1, JOY_BUTTON_START]] as Array[Array])
	assert_eq(InputSetup.pad_buttons("transform_back", pads, layouts), [[0, 10], [1, JOY_BUTTON_LEFT_SHOULDER]] as Array[Array],
			"his pad sends the right shoulder button for its L")
	assert_eq(InputSetup.pad_buttons("transform", pads, layouts), [[1, JOY_BUTTON_RIGHT_SHOULDER]] as Array[Array],
			"and no button at all for its R")
	assert_eq(InputSetup.pad_axes("transform", pads, layouts), [[0, 5, 1]] as Array[Array], "its R is the right trigger axis, pushed")
	assert_eq(InputSetup.pad_axes("fire", pads, layouts).size(), 0)
	assert_eq(InputSetup.pad_buttons("move_up", pads, layouts)[0], [0, 11])


func test_a_layout_entry_that_is_not_a_button_is_left_out() -> void:
	var layouts: Dictionary = InputSetup.read_layouts({"pads": {"p": {"bindings": {"a": "b3", "b": "+a5", "nonsense": "b1", "start": "bx"}}}})
	assert_eq(layouts, {"p": {"a": "b3", "b": "+a5"}}, "a button or an axis; nonsense is left out")


func test_defining_for_a_plugged_in_pad_binds_its_own_buttons_to_that_pad() -> void:
	var pads: Array[Dictionary] = [{"device": 0, "id": OWNERS_PAD}]
	InputSetup.define(pads, InputSetup.read_layouts(DataLoader.read(InputSetup.BINDINGS)))
	var found: Array = []
	for event: InputEvent in InputMap.action_get_events("fire"):
		if event is InputEventJoypadButton:
			found.append([event.device, (event as InputEventJoypadButton).button_index])
	InputSetup.define()
	assert_eq(found, [[0, 1]])


func test_the_pad_needs_only_the_dpad_and_four_buttons() -> void:
	var buttons: Dictionary = {}
	for action: String in InputMap.get_actions():
		if action.begins_with("ui_"):
			continue
		for event: InputEvent in InputMap.action_get_events(action):
			if event is InputEventJoypadButton:
				buttons[(event as InputEventJoypadButton).button_index] = true
	assert_eq(buttons.size(), 9, "four directions, B, A, L, R, Start")


func test_the_input_reader_maps_actions_to_the_records_bits() -> void:
	assert_eq(InputReader.BITS, {"move_left": 1, "move_right": 2, "move_up": 4, "move_down": 8, "fire": 16, "special": 32, "transform": 64, "transform_back": 128})


func test_output_goes_under_tools_out_from_source() -> void:
	assert_string_ends_with(Settings.out_dir("recordings").replace("\\", "/"), "tools/out/recordings")
