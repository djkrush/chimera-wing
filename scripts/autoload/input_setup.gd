extends Node
## Defines the game's actions: D-pad, A (fire), B (special), Select (change form), Start (pause), and the two
## keyboard-only test keys. Nothing may need more buttons.

## action: [keys, pad buttons]
const ACTIONS: Dictionary = {
	"move_left": [[KEY_LEFT], [JOY_BUTTON_DPAD_LEFT]],
	"move_right": [[KEY_RIGHT], [JOY_BUTTON_DPAD_RIGHT]],
	"move_up": [[KEY_UP], [JOY_BUTTON_DPAD_UP]],
	"move_down": [[KEY_DOWN], [JOY_BUTTON_DPAD_DOWN]],
	"fire": [[KEY_Z], [JOY_BUTTON_A]],
	"special": [[KEY_X], [JOY_BUTTON_B]],
	"transform": [[KEY_C], [JOY_BUTTON_BACK]],
	"pause": [[KEY_ENTER], [JOY_BUTTON_START]],
	"flag": [[KEY_F], []],
	"save_recording": [[KEY_F9], []],
}


func _ready() -> void:
	define()


static func define() -> void:
	for action: String in ACTIONS:
		if InputMap.has_action(action):
			InputMap.erase_action(action)
		InputMap.add_action(action)
		for key: int in ACTIONS[action][0]:
			var event: InputEventKey = InputEventKey.new()
			event.physical_keycode = key as Key
			InputMap.action_add_event(action, event)
		for button: int in ACTIONS[action][1]:
			var pad: InputEventJoypadButton = InputEventJoypadButton.new()
			pad.button_index = button as JoyButton
			InputMap.action_add_event(action, pad)
