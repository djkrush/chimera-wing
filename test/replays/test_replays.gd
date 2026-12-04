extends GutTest
## Each stored recording, run with no drawing, gives its stored event list exactly. The recordings are made by
## the policy bot and re-made with `python tools/make_replays.py`.

const FOLDER: String = "res://test/replays"


static func names() -> Array[String]:
	var out: Array[String] = []
	for file: String in DirAccess.get_files_at(FOLDER):
		if file.ends_with(".rec"):
			out.append(file.get_basename())
	out.sort()
	return out


## Runs a stored recording through a bare simulation; returns its event text.
static func replay(name: String) -> String:
	var record: Recording = Recording.parse(FileAccess.get_file_as_string(FOLDER.path_join(name + ".rec")))
	var sim: Simulation = Simulation.new(DataLoader.stage_data(record.stage), SimRng.new(record.seed_value), record.hull, record.shields, record.picks(), record.boss != "-")
	var bot: ReplayBot = ReplayBot.new(record.inputs)
	for i: int in record.inputs.size():
		sim.step(bot.next(sim))
	return sim.events.text()


func test_there_are_recordings_of_both_proving_stages_for_seeds_1_to_3() -> void:
	for stage: String in ["fixture_min", "fixture_ship"]:
		for seed_value: int in [1, 2, 3]:
			assert_has(names(), "%s_seed%d" % [stage, seed_value])


func test_the_stored_runs_of_the_ship_stage_use_all_three_forms_all_six_guns_and_the_special() -> void:
	var seen: Dictionary = {}
	for name: String in names():
		if not name.begins_with("fixture_ship"):
			continue
		for line: String in FileAccess.get_file_as_string(FOLDER.path_join(name + ".events")).split("\n"):
			var event: Dictionary = SimEvents.parse_line(line)
			if event.get("name", "") == "form":
				seen["form " + event["fields"]["form"]] = true
			elif event.get("name", "") == "kill":
				seen["kill by " + event["fields"]["by"]] = true
			elif event.get("name", "") == "special":
				seen["special"] = true
	for wanted: String in ["form guardian", "form battloid", "form fighter", "kill by twin", "kill by spread", "kill by laser",
			"kill by vulcan", "kill by helix", "kill by shotgun", "special"]:
		assert_true(seen.has(wanted), wanted)


func test_every_recording_is_well_formed_and_of_this_journal_version() -> void:
	for name: String in names():
		var record: Recording = Recording.parse(FileAccess.get_file_as_string(FOLDER.path_join(name + ".rec")))
		assert_eq(record.faults, PackedStringArray(), name)
		assert_eq(record.journal, Settings.journal_version(), name)
		assert_gt(record.inputs.size(), 100, name)


func test_every_recording_reproduces_its_stored_event_list() -> void:
	for name: String in names():
		var stored: String = FileAccess.get_file_as_string(FOLDER.path_join(name + ".events"))
		assert_gt(stored.length(), 100, name)
		assert_eq(replay(name), stored, name)


func test_every_stored_run_reaches_the_end_of_the_stage() -> void:
	for name: String in names():
		var stored: PackedStringArray = FileAccess.get_file_as_string(FOLDER.path_join(name + ".events")).strip_edges().split("\n")
		# A `state` line of the same tick may follow it.
		assert_string_contains(stored[-1] if stored[-1].contains(" stage_end ") else stored[-2], " stage_end ", name)
