class_name StageRunner
extends Node2D
## Owns one simulation. Each physics tick, unless paused: asks whoever is flying for an input record, records
## it, steps the simulation, and hands the new events to the drawing, the sound and the journal. Pause is here,
## outside the simulation: while paused no tick runs and nothing is recorded.

signal ended(result: String)

## Tests set this and call tick() themselves.
var manual: bool = false
var sim: Simulation = null
var record: Recording = Recording.new()
var view: StageView = null
var hud: Hud = null
var sound: SoundPlayer = null
var paused: bool = false
var _source: Variant = null
var _told: bool = false


## Builds the stage. `source` is whoever flies: anything with next(sim) -> int; the keyboard and pad when null.
## Returns what is wrong with the data, as sentences; empty when the stage is ready.
## `picks` is the gun for each form (form -> gun id); a form without one flies the hull's first gun for it.
## A stage with a boss is flown with it unless `with_boss` is false.
func setup(stage_id: String, seed_value: int, source: Variant = null, hull: String = "chimera", shields: int = -1, picks: Dictionary = {}, with_boss: bool = true) -> PackedStringArray:
	var data: SimData = DataLoader.stage_data(stage_id)
	var faults: PackedStringArray = data.problems(hull)
	hud = Hud.new()
	if not faults.is_empty():
		hud.fault = true
		add_child(hud)
		return faults
	sim = Simulation.new(data, SimRng.new(seed_value), hull, shields, picks, with_boss)
	_source = source if source != null else InputReader.new()
	record.journal = Settings.journal_version()
	record.seed_value = seed_value
	record.stage = stage_id
	record.take_start(sim)
	var map: Dictionary = AssetMap.read()
	view = StageView.new()
	view.setup(sim, map, SimRng.new(Settings.looks_seed))
	add_child(view)
	var font: Dictionary = AssetMap.font(map)
	hud.text = BitmapText.new(font, load("res://" + String(font.get("image", ""))) as Texture2D if font.has("image") else null)
	hud.sim = sim
	hud.stamp = Settings.build_stamp()
	hud.from_source = Settings.from_source()
	hud.gun_names = gun_names(data)
	add_child(hud)
	sound = SoundPlayer.new()
	add_child(sound)
	sound.setup(map)
	PlayJournal.feed(sim.events.lines, 0)
	return faults


func _physics_process(_delta: float) -> void:
	if sim == null or manual:
		return
	if Input.is_action_just_pressed("pause") and not sim.ended:
		paused = not paused
		hud.paused = paused
		hud.queue_redraw()
	if Input.is_action_just_pressed("flag"):
		PlayJournal.flag(sim.tick, record.stage, sim.data.stage.get("song", ""), sim.data.stage.get("backdrop", ""))
	if Input.is_action_just_pressed("save_recording"):
		save_recording(Settings.out_dir("recordings"))
		hud.note_ticks = 90
	if not paused:
		tick()


## Each gun's name as shown: gun id -> name (the id in capitals when the data gives none).
static func gun_names(data: SimData) -> Dictionary:
	var out: Dictionary = {}
	for id: String in data.guns:
		out[id] = String((data.guns[id] as Dictionary).get("name", id.to_upper()))
	return out


## One tick of play.
func tick() -> void:
	if sim == null or sim.ended:
		return
	var input: int = _source.next(sim)
	record.inputs.append(input)
	var from: int = sim.events.size()
	sim.step(input)
	var new_lines: PackedStringArray = sim.events.lines.slice(from)
	view.after_tick()
	sound.after_tick(sim, sim.gun_of(sim.ship.form), new_lines)
	PlayJournal.feed(sim.events.lines, from)
	if hud.note_ticks > 0:
		hud.note_ticks -= 1
	hud.queue_redraw()
	if sim.ended and not _told:
		_told = true
		ended.emit(sim.result)


## Writes the recording so far and its event list; returns the recording's path.
func save_recording(folder: String) -> String:
	DirAccess.make_dir_recursive_absolute(folder)
	var name: String = "%s_seed%d_%s" % [record.stage, record.seed_value, Time.get_datetime_string_from_system().replace(":", "-")]
	var path: String = folder.path_join(name + ".rec")
	for pair: Array in [[path, record.to_text()], [folder.path_join(name + ".events"), sim.events.text()]]:
		var file: FileAccess = FileAccess.open(pair[0], FileAccess.WRITE)
		if file != null:
			file.store_string(pair[1])
			file.close()
	return path
