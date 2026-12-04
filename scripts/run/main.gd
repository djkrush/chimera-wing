extends Node2D
## The boot scene. Shows the loadout screen (which gun each form flies with), then starts one stage:
## `fixture_ship`, or the one named after `--stage` on the command line (play.cmd <stage id>). When the stage
## ends, fire goes back to the loadout screen. `--guns twin,spread,laser` names the guns and skips the screen, as
## do `--bot` and `--capture`. With `--bot` the policy bot flies, for
## watching a stage without playing it: tools/godot.sh --path . -- --bot. With `--capture <ticks>` the game
## saves one frame after that many ticks to tools/out/shots/ (beside the program in a build) and quits, so a
## session can look at a stage without touching the owner's screen. The stage list arrives in Phase F.

const STAGE_SCENE: PackedScene = preload("res://scenes/stage/stage.tscn")
const DEFAULT_STAGE: String = "fixture_ship"
const HULL: String = "chimera"
const AGAIN_AFTER: int = 45

var _stage_id: String = DEFAULT_STAGE
var _bot: bool = false
var _capture_at: int = -1
var _runner: StageRunner = null
var _since_end: int = -1
var _picks: Dictionary = {}
var _screen: LoadoutScreen = null
var _ask: bool = true


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	_stage_id = stage_from(args)
	_bot = args.has("--bot")
	_capture_at = number_after(args, "--capture")
	_picks = picks_from(text_after(args, "--guns"))
	_ask = not (_bot or _capture_at >= 0 or args.has("--guns"))
	_next()


## The text after a flag in the arguments; "" when the flag is absent or last.
static func text_after(args: PackedStringArray, flag: String) -> String:
	var at: int = args.find(flag)
	return args[at + 1] if at >= 0 and at + 1 < args.size() else ""


## "twin,spread,laser" as form -> gun id, in Fighter, Guardian, Battloid order; an empty place or `-` is no pick.
static func picks_from(text: String) -> Dictionary:
	var out: Dictionary = {}
	var parts: PackedStringArray = text.split(",")
	for i: int in mini(parts.size(), SimData.FORMS.size()):
		if parts[i] != "" and parts[i] != "-":
			out[SimData.FORMS[i]] = parts[i]
	return out


## The loadout screen, or straight into the stage when the guns were given.
func _next() -> void:
	var data: SimData = DataLoader.stage_data(_stage_id)
	if not _ask or not data.problems(HULL).is_empty():
		_start()
		return
	if _runner != null:
		_runner.queue_free()
		_runner = null
	_since_end = -1
	_screen = LoadoutScreen.new()
	var map: Dictionary = AssetMap.read()
	var font: Dictionary = AssetMap.font(map)
	_screen.text = BitmapText.new(font, load("res://" + String(font.get("image", ""))) as Texture2D if font.has("image") else null)
	_screen.setup(data, HULL, _picks)
	add_child(_screen)
	_screen.chosen.connect(func(picks: Dictionary) -> void:
		_picks = picks
		_screen.queue_free()
		_screen = null
		_start())


## The stage id after `--stage` in the arguments; the default when there is none or no such stage.
static func stage_from(args: PackedStringArray) -> String:
	var at: int = args.find("--stage")
	if at >= 0 and at + 1 < args.size() and DataLoader.stage_exists(args[at + 1]):
		return args[at + 1]
	return DEFAULT_STAGE


## The whole number after a flag in the arguments; -1 when the flag is absent or has no number.
static func number_after(args: PackedStringArray, flag: String) -> int:
	var at: int = args.find(flag)
	if at >= 0 and at + 1 < args.size() and args[at + 1].is_valid_int():
		return args[at + 1].to_int()
	return -1


func _capture(at_tick: int) -> void:
	await RenderingServer.frame_post_draw
	var folder: String = Settings.out_dir("shots")
	DirAccess.make_dir_recursive_absolute(folder)
	var frame: Image = get_viewport().get_texture().get_image()
	frame.save_png(folder.path_join("%s_tick%d.png" % [_stage_id, at_tick]))
	frame = null
	_runner.queue_free()
	_runner = null
	await get_tree().process_frame
	get_tree().quit()


func _start() -> void:
	if _runner != null:
		_runner.queue_free()
	_since_end = -1
	_runner = STAGE_SCENE.instantiate() as StageRunner
	add_child(_runner)
	var seed_value: int = play_seed()
	var faults: PackedStringArray = _runner.setup(_stage_id, seed_value, PolicyBot.new(seed_value) if _bot else null, HULL, -1, _picks)
	for fault: String in faults:
		print("DATA FAULT: " + fault)
	_runner.ended.connect(func(_result: String) -> void: _since_end = 0)


## A new seed for each flight, from the clock: outside the simulation, and kept in the recording.
static func play_seed() -> int:
	return (Time.get_ticks_usec() ^ int(Time.get_unix_time_from_system())) & 0x7FFFFFFF | 1


func _physics_process(_delta: float) -> void:
	if _capture_at >= 0 and _runner != null and _runner.sim != null and _runner.sim.tick == _capture_at:
		_capture(_capture_at)
		_capture_at = -2
	if _since_end < 0:
		return
	_since_end += 1
	if _since_end > AGAIN_AFTER and (Input.is_action_just_pressed("fire") or (_bot and _since_end > AGAIN_AFTER * 3)):
		_next()
