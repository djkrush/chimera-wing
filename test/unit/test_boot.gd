extends GutTest
## The boot scene's reading of its command line, the input actions, and where output goes.

const MAIN: GDScript = preload("res://scripts/run/main.gd")


func test_the_stage_named_on_the_command_line_or_the_fixture() -> void:
	assert_eq(MAIN.stage_from(PackedStringArray([])), "fixture_min")
	assert_eq(MAIN.stage_from(PackedStringArray(["--stage", "fixture_min"])), "fixture_min")
	assert_eq(MAIN.stage_from(PackedStringArray(["--stage", "no_such_stage"])), "fixture_min")
	assert_eq(MAIN.stage_from(PackedStringArray(["--stage"])), "fixture_min")


func test_the_number_after_a_flag() -> void:
	assert_eq(MAIN.number_after(PackedStringArray(["--bot", "--capture", "200"]), "--capture"), 200)
	assert_eq(MAIN.number_after(PackedStringArray(["--capture"]), "--capture"), -1)
	assert_eq(MAIN.number_after(PackedStringArray([]), "--capture"), -1)


func test_a_play_seed_is_never_zero() -> void:
	for i: int in 20:
		assert_gt(MAIN.play_seed(), 0)


func test_every_action_is_defined_with_its_keyboard_key() -> void:
	var keys: Dictionary = {"move_left": KEY_LEFT, "move_right": KEY_RIGHT, "move_up": KEY_UP, "move_down": KEY_DOWN,
			"fire": KEY_Z, "special": KEY_X, "transform": KEY_C, "pause": KEY_ENTER, "flag": KEY_F, "save_recording": KEY_F9}
	for action: String in keys:
		assert_true(InputMap.has_action(action), action)
		var found: bool = false
		for event: InputEvent in InputMap.action_get_events(action):
			if event is InputEventKey and (event as InputEventKey).physical_keycode == keys[action]:
				found = true
		assert_true(found, action + " has its key")


func test_the_pad_needs_only_the_dpad_and_four_buttons() -> void:
	var buttons: Dictionary = {}
	for action: String in InputMap.get_actions():
		if action.begins_with("ui_"):
			continue
		for event: InputEvent in InputMap.action_get_events(action):
			if event is InputEventJoypadButton:
				buttons[(event as InputEventJoypadButton).button_index] = true
	assert_eq(buttons.size(), 8, "four directions, A, B, Select, Start")


func test_the_input_reader_maps_actions_to_the_records_bits() -> void:
	assert_eq(InputReader.BITS, {"move_left": 1, "move_right": 2, "move_up": 4, "move_down": 8, "fire": 16, "special": 32, "transform": 64})


func test_output_goes_under_tools_out_from_source() -> void:
	assert_string_ends_with(Settings.out_dir("recordings").replace("\\", "/"), "tools/out/recordings")
