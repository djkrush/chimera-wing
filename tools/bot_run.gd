extends SceneTree
## Flies one stage with a bot and no window, and writes the recording and its event list.
##
##   tools/godot.sh --headless --path . -s tools/bot_run.gd -- --stage fixture_min --seed 1
##       [--bot policy] [--out tools/out/bot] [--name <file name without extension>] [--shields N]
##       [--guns <fighter's>,<guardian's>,<battloid's>]   (a form left empty or `-` flies its first gun)
##       [--boss off]   (a stage with a boss, flown without it)
##
## Writes <out>/<name>.rec and <out>/<name>.events and prints one line:
##   BOT <stage> seed <n>: <cleared|failed|unfinished> in <ticks> ticks, <hits> hits, <kills> of <spawned>
## The seed is used for both the play random source and the bot's own. tools/make_replays.py calls this to
## re-make the recordings the tests use.

const DEFAULT_OUT: String = "res://tools/out/bot"
const JOURNAL_VERSION: String = "res://data/play/journal_version.json"


func _init() -> void:
	quit(_run(_options(OS.get_cmdline_user_args())))


func _options(args: PackedStringArray) -> Dictionary:
	var out: Dictionary = {"stage": "fixture_min", "seed": "1", "bot": "policy", "out": DEFAULT_OUT, "name": "", "shields": "-1", "guns": "", "boss": "on"}
	var i: int = 0
	while i + 1 < args.size():
		if args[i].begins_with("--") and out.has(args[i].substr(2)):
			out[args[i].substr(2)] = args[i + 1]
		i += 2
	return out


func _run(options: Dictionary) -> int:
	var stage_id: String = options["stage"]
	var seed_value: int = String(options["seed"]).to_int()
	var hull: String = "chimera"
	var data: SimData = DataLoader.stage_data(stage_id)
	var faults: PackedStringArray = data.problems(hull)
	if not faults.is_empty():
		print("BOT cannot fly %s: %s" % [stage_id, "; ".join(faults)])
		return 1
	if options["bot"] != "policy":
		print("BOT unknown bot %s" % options["bot"])
		return 1
	var sim: Simulation = Simulation.new(data, SimRng.new(seed_value), hull, String(options["shields"]).to_int(), _picks(options["guns"]), options["boss"] != "off")
	var bot: PolicyBot = PolicyBot.new(seed_value)
	var record: Recording = Recording.new()
	record.journal = int(DataLoader.read(JOURNAL_VERSION).get("version", 0))
	record.seed_value = seed_value
	record.stage = stage_id
	record.take_start(sim)
	var limit: int = int(data.stage.get("target_ticks", 3600)) * 4
	while not sim.ended and sim.tick < limit:
		var input: int = bot.next(sim)
		record.inputs.append(input)
		sim.step(input)
	var folder: String = ProjectSettings.globalize_path(options["out"]) if String(options["out"]).begins_with("res://") else String(options["out"])
	DirAccess.make_dir_recursive_absolute(folder)
	var name: String = options["name"] if options["name"] != "" else "%s_seed%d" % [stage_id, seed_value]
	_write(folder.path_join(name + ".rec"), record.to_text())
	_write(folder.path_join(name + ".events"), sim.events.text())
	print("BOT %s seed %d: %s in %d ticks, %d hits, %d of %d" % [stage_id, seed_value,
			sim.result if sim.ended else "unfinished", sim.tick, sim.hits, sim.kills, sim.spawned])
	return 0 if sim.events.faults.is_empty() else 1


## "a,b,c" as form -> gun id. (The boot scene has the same rule; a -s script cannot share it with a scene script.)
func _picks(text: String) -> Dictionary:
	var out: Dictionary = {}
	var parts: PackedStringArray = text.split(",")
	for i: int in mini(parts.size(), SimData.FORMS.size()):
		if parts[i] != "" and parts[i] != "-":
			out[SimData.FORMS[i]] = parts[i]
	return out


func _write(path: String, text: String) -> void:
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	file.store_string(text)
	file.close()
