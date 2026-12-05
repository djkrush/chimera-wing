extends GutTest
## The same recordings, run through the stage scene with the drawing, the HUD and the sound attached, give the
## same event lists; and drawing leaves the simulation's state untouched.

const STAGE: PackedScene = preload("res://scenes/stage/stage.tscn")
const REPLAYS: GDScript = preload("res://test/replays/test_replays.gd")
const FOLDER: String = "res://test/replays"


func _runner_for(name: String) -> StageRunner:
	var record: Recording = Recording.parse(FileAccess.get_file_as_string(FOLDER.path_join(name + ".rec")))
	var runner: StageRunner = STAGE.instantiate() as StageRunner
	runner.manual = true
	add_child_autofree(runner)
	var faults: PackedStringArray = runner.setup(record.stage, record.seed_value, ReplayBot.new(record.inputs), record.hull, record.shields, record.picks(), record.boss != "-")
	assert_eq(faults, PackedStringArray(), name)
	return runner


func test_with_the_drawing_attached_every_recording_gives_its_stored_list() -> void:
	for name: String in REPLAYS.names():
		var runner: StageRunner = _runner_for(name)
		var ticks: int = 0
		while not runner.sim.ended and ticks < 20000:
			runner.tick()
			ticks += 1
			if ticks % 200 == 0:
				await wait_process_frames(1)        # let the drawing really draw along the way
		assert_eq(runner.sim.events.text(), FileAccess.get_file_as_string(FOLDER.path_join(name + ".events")), name)
		assert_eq(runner.record.to_text(), FileAccess.get_file_as_string(FOLDER.path_join(name + ".rec")), name + ": the runner records what it was fed")


func test_drawing_does_not_change_the_simulation() -> void:
	var runner: StageRunner = _runner_for("fixture_min_seed1")
	for i: int in 200:
		runner.tick()
	var sim: Simulation = runner.sim
	var before: Array = [sim.tick, sim.rng.state, sim.ship.x, sim.ship.y, sim.targets.size(), sim.player_bullets.size(),
			sim.enemy_bullets.size(), sim.events.size()]
	assert_gt(sim.targets.size(), 0, "something is on screen to draw")
	await wait_process_frames(5)
	assert_eq([sim.tick, sim.rng.state, sim.ship.x, sim.ship.y, sim.targets.size(), sim.player_bullets.size(),
			sim.enemy_bullets.size(), sim.events.size()], before)


func test_the_runner_tells_when_the_stage_ends_and_then_stops() -> void:
	var runner: StageRunner = _runner_for("fixture_min_seed1")
	watch_signals(runner)
	for i: int in 3000:
		runner.tick()
	assert_signal_emit_count(runner, "ended", 1)
	assert_signal_emitted_with_parameters(runner, "ended", ["cleared"])
	assert_eq(runner.record.inputs.size(), runner.sim.tick, "nothing is recorded after the end")


func test_a_stage_with_faulty_data_shows_the_fault_and_builds_no_simulation() -> void:
	var runner: StageRunner = STAGE.instantiate() as StageRunner
	runner.manual = true
	add_child_autofree(runner)
	var faults: PackedStringArray = runner.setup("no_such_stage", 1)
	assert_gt(faults.size(), 0)
	assert_null(runner.sim)
	assert_true(runner.hud.fault)
	runner.tick()
	await wait_process_frames(2)
	pass_test("no error")


func test_a_saved_recording_replays_to_the_same_events() -> void:
	var runner: StageRunner = _runner_for("fixture_min_seed2")
	for i: int in 400:
		runner.tick()
	var folder: String = ProjectSettings.globalize_path("user://test_recordings")
	var path: String = runner.save_recording(folder)
	var record: Recording = Recording.parse(FileAccess.get_file_as_string(path))
	assert_eq(record.faults, PackedStringArray())
	assert_eq(record.inputs.size(), 400)
	var sim: Simulation = Simulation.new(DataLoader.stage_data(record.stage), SimRng.new(record.seed_value), record.hull, record.shields, record.picks(), record.boss != "-")
	for input: int in record.inputs:
		sim.step(input)
	assert_eq(sim.events.text(), FileAccess.get_file_as_string(path.get_basename() + ".events"))
	for file: String in DirAccess.get_files_at(folder):
		DirAccess.remove_absolute(folder.path_join(file))


# ---- the panels: pause, defeat and clear (sign-off item 4)


func _fresh(stage_id: String, shields: int = -1, source: Variant = null) -> StageRunner:
	var runner: StageRunner = STAGE.instantiate() as StageRunner
	runner.manual = true
	add_child_autofree(runner)
	assert_eq(runner.setup(stage_id, 1, source if source != null else ReplayBot.new(), "chimera", shields), PackedStringArray())
	return runner


func test_pause_opens_its_panel_stops_the_ticks_and_resume_closes_it() -> void:
	var runner: StageRunner = _fresh("fixture_min")
	runner.set_paused(true)
	assert_eq(runner.hud.panel, "pause")
	assert_true(runner.paused)
	watch_signals(runner)
	runner.choose()
	assert_false(runner.paused, "RESUME is the first choice")
	assert_eq(runner.hud.panel, "")
	assert_signal_not_emitted(runner, "chose")
	runner.set_paused(true)
	runner.hud.move(1)
	runner.choose()
	assert_signal_emitted_with_parameters(runner, "chose", ["restart"])
	runner.hud.move(1)
	assert_eq(runner.hud.choice(), "music")
	Settings.music_volume = 10
	runner.turn_volume(-1)
	assert_eq([Settings.music_volume, runner.hud.music_volume], [9, 9], "left on MUSIC: one step quieter, shown at once")
	assert_almost_eq(runner.music.volume_db if runner.music != null else Settings.volume_db(9, Settings.MUSIC_UNITY), Settings.volume_db(9, Settings.MUSIC_UNITY), 0.001)
	runner.turn_volume(1)
	runner.hud.move(1)
	assert_eq(runner.hud.choice(), "sound")
	Settings.sound_volume = 10
	runner.turn_volume(-1)
	assert_eq(Settings.sound_volume, 9)
	runner.turn_volume(1)
	runner.hud.move(1)
	var shaking: bool = Settings.shake
	runner.choose()
	assert_eq(Settings.shake, not shaking, "SHAKE turns the shake on and off and stays on the panel")
	assert_eq(runner.hud.panel, "pause")
	runner.choose()
	assert_eq(Settings.shake, shaking)
	runner.hud.move(1)
	runner.choose()
	assert_signal_emitted_with_parameters(runner, "chose", ["list"])


func test_defeat_opens_the_failed_panel_and_its_choices_lead_back() -> void:
	var runner: StageRunner = _fresh("fixture_ship", 0)
	var ticks: int = 0
	while not runner.sim.ended and ticks < 3000:
		runner.tick()
		ticks += 1
	assert_eq(runner.sim.result, "failed", "no shields and nobody flying")
	assert_eq(runner.hud.panel, "", "the panel waits a moment")
	runner.manual = false
	await wait_physics_frames(StageRunner.PANEL_AFTER + 3)
	assert_eq(runner.hud.panel, "failed")
	assert_eq(runner.hud.panel_lines().size(), 2)
	watch_signals(runner)
	runner.hud.move(1)
	runner.choose()
	assert_signal_emitted_with_parameters(runner, "chose", ["list"])


func test_clear_opens_the_clear_panel() -> void:
	var record: Recording = Recording.parse(FileAccess.get_file_as_string(FOLDER.path_join("fixture_boss_seed1.rec")))
	var runner: StageRunner = _runner_for("fixture_boss_seed1")
	for i: int in record.inputs.size():
		runner.tick()
	assert_eq(runner.sim.result, "cleared")
	runner.manual = false
	await wait_physics_frames(StageRunner.PANEL_AFTER + 3)
	assert_eq(runner.hud.panel, "clear")
	assert_eq(runner.hud.panel_lines()[0], "SCORE %07d" % runner.sim.score)
	assert_gt(runner.sim.score, 4000, "the boss's three parts alone pay 4000")
	watch_signals(runner)
	runner.choose()
	assert_signal_emitted_with_parameters(runner, "chose", ["restart"])


func test_the_boss_shows_its_bar_and_its_name() -> void:
	var runner: StageRunner = _runner_for("fixture_boss_seed1")
	for i: int in 500:
		runner.tick()
	assert_not_null(runner.sim.boss)
	assert_eq(runner.hud.boss_name, "TEST BOSS")
	assert_eq(Hud.boss_bar(runner.sim.boss.parts, 112)["filled"], 112)
	await wait_process_frames(3)
	pass_test("the boss, its bar and its name drew without an error")
