extends Node2D
## The boot scene. Shows the stage list (the stage, its boss on or off, the gun of each form), then flies the
## chosen stage; RESTART on a panel flies it again and STAGE LIST comes back here. Command line, after `--`:
##   --stage <id>            the stage the list starts on (play.cmd <stage id>)
##   --guns twin,spread,laser   the guns; skips the list        --boss off   without the stage's boss; skips the list
##   --bot                   the policy bot flies; skips the list
##   --replay <file.rec>     a recording is flown (its stage, seed, guns and boss); skips the list
##   --capture 300,900       saves a frame after each of those ticks to tools/out/shots/ (beside the program in a
##                           build) and quits after the last, so a session can look at a stage without touching
##                           the owner's screen; skips the list
##   --budget                the budget test (scripts/run/budget.gd), then quits

const STAGE_SCENE: PackedScene = preload("res://scenes/stage/stage.tscn")
const DEFAULT_STAGE: String = "orbit_patrol"
const HULL: String = "chimera"
## With the bot flying, ticks after a stage ends before the next flight starts.
const BOT_AGAIN_AFTER: int = 135

var _stage_id: String = DEFAULT_STAGE
var _bot: bool = false
var _captures: Array[int] = []
var _runner: StageRunner = null
var _since_end: int = -1
var _picks: Dictionary = {}
var _with_boss: bool = true
var _list: StageList = null
var _ask: bool = true
var _replay: Recording = null


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	if args.has("--budget"):
		Budget.run_and_quit(get_tree())
		return
	_stage_id = stage_from(args)
	_bot = args.has("--bot")
	_captures = numbers_after(args, "--capture")
	_picks = picks_from(text_after(args, "--guns"))
	_with_boss = text_after(args, "--boss") != "off"
	# A capture may show a side-view stage on another backdrop (a page of takes): the drawing only.
	StageView.backdrop_override = text_after(args, "--backdrop")
	_replay = replay_from(text_after(args, "--replay"))
	if _replay != null:
		_stage_id = _replay.stage
		_picks = _replay.picks()
		_with_boss = _replay.boss != "-"
	_ask = not (_bot or not _captures.is_empty() or args.has("--guns") or args.has("--boss") or _replay != null)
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


## The recording in a file; null when there is no such file or it is not a sound recording.
static func replay_from(path: String) -> Recording:
	if path == "" or not FileAccess.file_exists(path):
		return null
	var record: Recording = Recording.parse(FileAccess.get_file_as_string(path))
	return record if record.faults.is_empty() and DataLoader.stage_exists(record.stage) else null


## The stage list, or straight into the stage when the flight was given on the command line.
func _next() -> void:
	var data: SimData = DataLoader.stage_data(_stage_id)
	if not _ask or not data.problems(HULL).is_empty():
		_start()
		return
	if _runner != null:
		_runner.queue_free()
		_runner = null
	_since_end = -1
	_list = StageList.new()
	var map: Dictionary = AssetMap.read()
	var font: Dictionary = AssetMap.font(map)
	_list.text = BitmapText.new(font, load("res://" + String(font.get("image", ""))) as Texture2D if font.has("image") else null)
	_list.setup(StageList.offered_from(DataLoader.stages(), Settings.from_source()), data, HULL, _stage_id, _picks, _with_boss)
	add_child(_list)
	_list.chosen.connect(func(stage_id: String, picks: Dictionary, with_boss: bool) -> void:
		_stage_id = stage_id
		_picks = picks
		_with_boss = with_boss
		_list.queue_free()
		_list = null
		_start())


## The stage id after `--stage` in the arguments; the default when there is none or no such stage.
static func stage_from(args: PackedStringArray) -> String:
	var at: int = args.find("--stage")
	if at >= 0 and at + 1 < args.size() and DataLoader.stage_exists(args[at + 1]):
		return args[at + 1]
	return DEFAULT_STAGE


## The whole numbers after a flag, "300" or "300,900", in rising order; empty when the flag is absent or has none.
static func numbers_after(args: PackedStringArray, flag: String) -> Array[int]:
	var out: Array[int] = []
	for part: String in text_after(args, flag).split(",", false):
		if part.is_valid_int() and part.to_int() >= 0:
			out.append(part.to_int())
	out.sort()
	return out


func _capture(at_tick: int, last: bool) -> void:
	# Drawn now and not awaited: a window that is covered or minimized is never drawn by the engine's own loop, and a
	# capture that waited for its next frame hung there (twice on 2026-12-05, while the owner worked in other windows).
	RenderingServer.force_draw(false)
	var folder: String = Settings.out_dir("shots")
	DirAccess.make_dir_recursive_absolute(folder)
	var frame: Image = get_viewport().get_texture().get_image()
	frame.save_png(folder.path_join("%s_tick%d.png" % [_stage_id, at_tick]))
	frame = null
	if not last:
		return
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
	var seed_value: int = _replay.seed_value if _replay != null else play_seed()
	var source: Variant = null
	if _replay != null:
		source = ReplayBot.new(_replay.inputs)
	elif _bot:
		source = PolicyBot.new(seed_value)
	var faults: PackedStringArray = _runner.setup(_stage_id, seed_value, source, HULL, _replay.shields if _replay != null else -1, _picks, _with_boss)
	for fault: String in faults:
		print("DATA FAULT: " + fault)
	_runner.ended.connect(func(_result: String) -> void: _since_end = 0)
	_runner.chose.connect(func(what: String) -> void:
		if what == "restart":
			_start.call_deferred()
		else:
			_ask = true
			_next.call_deferred())


## A new seed for each flight, from the clock: outside the simulation, and kept in the recording.
static func play_seed() -> int:
	return (Time.get_ticks_usec() ^ int(Time.get_unix_time_from_system())) & 0x7FFFFFFF | 1


func _physics_process(_delta: float) -> void:
	if not _captures.is_empty() and _runner != null and _runner.sim != null:
		# A stage that ends before a tick asked for gives its last frame instead.
		if _runner.sim.tick >= _captures[0] or _runner.sim.ended:
			var at: int = _captures.pop_front()
			_capture(at, _captures.is_empty() or _runner.sim.ended)
			if _runner.sim.ended:
				_captures.clear()
	if _since_end < 0:
		return
	_since_end += 1
	if _bot and _since_end > BOT_AGAIN_AFTER:
		_start()
