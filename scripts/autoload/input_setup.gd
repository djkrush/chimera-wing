extends Node
## Defines the game's actions for an SNES-style pad: D-pad to move, B (the bottom button) fires, A (the right
## button) is the special, R takes the next form and L the one before (the owner, 2026-12-05; Select did this
## before and now does nothing), Start pauses; and the two keyboard-only test keys. Nothing may need more buttons.
##
## Pad buttons are positions, not labels: Godot calls the bottom button JOY_BUTTON_A and the right one
## JOY_BUTTON_B, so SNES B is JOY_BUTTON_A and SNES A is JOY_BUTTON_B. Some pads report the wrong positions
## (the owner's reports B and A swapped); those get a layout of their own by pad id in
## data/input/pad_bindings.json, applied whenever a pad connects or disconnects.

const BINDINGS: String = "res://data/input/pad_bindings.json"
## action: [keyboard keys, the pad position it sits on ("" for none)]
const ACTIONS: Dictionary = {
	"move_left": [[KEY_LEFT], "dpleft"],
	"move_right": [[KEY_RIGHT], "dpright"],
	"move_up": [[KEY_UP], "dpup"],
	"move_down": [[KEY_DOWN], "dpdown"],
	"fire": [[KEY_Z], "a"],            # SNES B, the bottom button
	"special": [[KEY_X], "b"],         # SNES A, the right button
	"transform": [[KEY_S, KEY_C], "r"],     # R: Fighter, Guardian, Battloid, Fighter
	"transform_back": [[KEY_A], "l"],       # L: Fighter, Battloid, Guardian, Fighter
	"pause": [[KEY_ENTER], "start"],   # Start
	"flag": [[KEY_F], ""],
	"save_recording": [[KEY_F9], ""],
}
## The button Godot reports for each position on a pad that reports them correctly.
const POSITIONS: Dictionary = {"a": JOY_BUTTON_A, "b": JOY_BUTTON_B, "back": JOY_BUTTON_BACK, "start": JOY_BUTTON_START,
		"l": JOY_BUTTON_LEFT_SHOULDER, "r": JOY_BUTTON_RIGHT_SHOULDER,
		"dpup": JOY_BUTTON_DPAD_UP, "dpdown": JOY_BUTTON_DPAD_DOWN, "dpleft": JOY_BUTTON_DPAD_LEFT, "dpright": JOY_BUTTON_DPAD_RIGHT}

## pad id -> { position: button number } for the pads that need their own layout.
var layouts: Dictionary = {}


func _ready() -> void:
	layouts = read_layouts(DataLoader.read(BINDINGS))
	define(connected_pads(), layouts)
	Input.joy_connection_changed.connect(func(_device: int, _connected: bool) -> void: define(connected_pads(), layouts))


## [{ "device": number, "id": pad id }] for every pad plugged in.
static func connected_pads() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for device: int in Input.get_connected_joypads():
		out.append({"device": device, "id": Input.get_joy_guid(device)})
	return out


## The layouts of a bindings file as pad id -> { position: button number }. An entry of the form "b<number>" is
## a button; anything else is left out, and that position keeps Godot's own button.
static func read_layouts(doc: Dictionary) -> Dictionary:
	var out: Dictionary = {}
	var pads: Dictionary = doc.get("pads", {})
	for id: String in pads:
		var layout: Dictionary = {}
		var bindings: Dictionary = (pads[id] as Dictionary).get("bindings", {})
		for position: String in bindings:
			var text: String = bindings[position]
			if POSITIONS.has(position) and text.begins_with("b") and text.substr(1).is_valid_int():
				layout[position] = text.substr(1).to_int()
		out[id] = layout
	return out


## The pad buttons of one action as [device, button] pairs. With no pad plugged in: Godot's own button on any
## pad (device -1). Otherwise, for each pad: its own layout's button if it has one, else Godot's own.
static func pad_buttons(action: String, connected: Array[Dictionary], pad_layouts: Dictionary) -> Array[Array]:
	var out: Array[Array] = []
	var position: String = ACTIONS[action][1]
	if position == "":
		return out
	if connected.is_empty():
		out.append([-1, POSITIONS[position]])
		return out
	for pad: Dictionary in connected:
		var layout: Dictionary = pad_layouts.get(pad["id"], {})
		out.append([pad["device"], int(layout.get(position, POSITIONS[position]))])
	return out


## (Re)defines every action for these pads.
static func define(connected: Array[Dictionary] = [], pad_layouts: Dictionary = {}) -> void:
	for action: String in ACTIONS:
		if InputMap.has_action(action):
			InputMap.erase_action(action)
		InputMap.add_action(action)
		for key: int in ACTIONS[action][0]:
			var event: InputEventKey = InputEventKey.new()
			event.physical_keycode = key as Key
			InputMap.action_add_event(action, event)
		for pair: Array in pad_buttons(action, connected, pad_layouts):
			var pad: InputEventJoypadButton = InputEventJoypadButton.new()
			pad.device = pair[0]
			pad.button_index = pair[1] as JoyButton
			InputMap.action_add_event(action, pad)
