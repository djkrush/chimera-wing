extends GutTest
## The HUD's layout values, lines and panels (docs/designs/phase-f.md section 6).


func _part(hp: int, hp_max: int, alive: bool = true) -> SimTarget:
	var part: SimTarget = SimTarget.new()
	part.hp = hp
	part.hp_max = hp_max
	part.alive = alive
	return part


func test_the_rows_keep_to_the_top_and_the_bottom_of_the_screen() -> void:
	assert_lt(Hud.TOP_Y + 10, 16, "the top row")
	assert_gt(Hud.BOTTOM_Y, 208, "the bottom row")
	assert_lte(Hud.BOTTOM_Y + 10, 224)
	assert_lte(Hud.BOSS_BAR.end.x, 256 - 8)
	assert_gt(Hud.BOSS_BAR.position.x, 8 + (Hud.SCORE % 0).length() * 8, "the bar starts clear of the score")
	assert_gt(Hud.FORM_X[0], Hud.SHIELD_AT.x + 5 * Hud.MARK_STEP, "the forms start clear of five shields")


func test_the_lines() -> void:
	assert_eq(Hud.SCORE % 4700, "SCORE 0004700")
	assert_eq(Hud.time_line(0), "TIME 0:00")
	assert_eq(Hud.time_line(60 * 247 + 59), "TIME 4:07")
	assert_eq(Hud.form_line("fighter", "twin", {"twin": "TWIN CANNON"}), "FIGHTER: TWIN CANNON")
	assert_eq([Hud.percent(7, 8), Hud.percent(8, 8), Hud.percent(0, 0)], [87, 100, 100])


func test_the_boss_bar_is_the_live_parts_share_with_a_notch_between_parts() -> void:
	var parts: Array[SimTarget] = [_part(60, 60), _part(60, 60), _part(160, 160)]
	assert_eq(Hud.boss_bar(parts, 112), {"filled": 112, "notches": [24, 48] as Array[int]})
	parts[0].alive = false
	parts[1].hp = 30
	assert_eq(Hud.boss_bar(parts, 112)["filled"], 190 * 112 / 280)
	parts[1].alive = false
	parts[2].hp = 1
	assert_eq(Hud.boss_bar(parts, 112)["filled"], 1, "never empty while a part lives")
	parts[2].alive = false
	assert_eq(Hud.boss_bar(parts, 112)["filled"], 0)


func test_the_panels_choices_go_round_and_say_what_they_do() -> void:
	var hud: Hud = autofree(Hud.new())
	assert_eq(hud.choice(), "")
	hud.open("pause")
	assert_eq(hud.choice(), "resume")
	hud.move(1)
	assert_eq(hud.choice(), "restart")
	hud.move(1)
	assert_eq(hud.choice(), "music")
	hud.move(-3)
	assert_eq(hud.choice(), "list", "up from the top goes round to the foot")
	hud.move(1)
	assert_eq(hud.choice(), "resume")
	hud.open("failed")
	assert_eq(hud.choice(), "restart")
	hud.move(-1)
	assert_eq(hud.choice(), "list")
	hud.open("clear")
	assert_eq(hud.choice(), "restart")


func test_the_clear_and_failed_panels_lines() -> void:
	var hud: Hud = autofree(Hud.new())
	var s: Simulation = SimFixture.sim([SimFixture.entry(10, [128, 200])])
	s.score = 1200
	s.tick = 3600 + 125
	s.hits = 2
	s.kills = 3
	s.spawned = 4
	hud.sim = s
	hud.open("clear")
	assert_eq(hud.panel_lines(), ["SCORE 0001200", "TIME 1:02", "HITS TAKEN 2"] as Array[String])
	hud.show_percent = true
	assert_eq(hud.panel_lines()[-1], "SHOT DOWN 75%")
	hud.open("failed")
	assert_eq(hud.panel_lines(), ["TIME 1:02", "SHOT DOWN 3 OF 4"] as Array[String])
	hud.open("pause")
	assert_eq(hud.panel_lines(), [] as Array[String])


func test_the_build_line_shown_on_pause_and_on_the_stage_list() -> void:
	var chars: String = AssetMap.font(AssetMap.read()).get("chars", "")
	var clean: String = Hud.build_line({"commit": "a05068d", "dirty": false, "date": "2026-12-04 05:41"}, false)
	assert_eq(clean, "BUILD A05068D 2026-12-04 05:41")
	var dirty: String = Hud.build_line({"commit": "a05068d", "dirty": true, "date": "2026-12-04 05:41"}, false)
	assert_eq(dirty, "BUILD A05068D+ 2026-12-04 05:41", "made from uncommitted changes")
	assert_eq(Hud.build_line({"commit": "a05068d"}, true), "BUILD: FROM SOURCE", "the stamp on disk is the last export's, not this run's")
	assert_eq(Hud.build_line({}, false), "BUILD: NO STAMP")
	for line: String in [clean, dirty, "BUILD: FROM SOURCE", "BUILD: NO STAMP"]:
		assert_eq(BitmapText.missing(line, chars), "", line)
		assert_lte(line.length(), 32, line)


func test_every_shipped_boss_name_is_in_the_font_and_fits() -> void:
	var chars: String = AssetMap.font(AssetMap.read()).get("chars", "")
	var bosses: Dictionary = DataLoader.read(DataLoader.BOSSES).get("bosses", {})
	assert_gt(bosses.size(), 0)
	for id: String in bosses:
		var name: String = bosses[id].get("name", "")
		assert_gt(name.length(), 0, id)
		assert_eq(BitmapText.missing(name, chars), "", name)
		assert_lte(name.length(), 30, name)


func test_a_change_of_form_closes_the_old_picture_and_opens_the_new() -> void:
	assert_eq(StageView.morph_step(12, "fighter", "guardian"), ["fighter", 1.0])
	assert_eq(StageView.morph_step(9, "fighter", "guardian"), ["fighter", 0.5])
	assert_eq(StageView.morph_step(6, "fighter", "guardian"), ["guardian", 0.0], "the turn: a line")
	assert_eq(StageView.morph_step(3, "fighter", "guardian"), ["guardian", 0.5])
	assert_eq(StageView.morph_step(1, "fighter", "guardian")[0], "guardian")


func test_a_change_with_in_between_frames_holds_each_the_same_number_of_ticks() -> void:
	var seen: Array[int] = []
	for left: int in range(StageView.MORPH_TICKS, 0, -1):
		seen.append(StageView.morph_frame(left, 4))
	assert_eq(seen, [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3] as Array[int])


func test_every_change_of_form_in_the_map_has_its_frames() -> void:
	var ship: Dictionary = AssetMap.read()["ship"]["chimera"]
	var forms: Array[String] = ["fighter", "guardian", "battloid"]
	for i: int in forms.size():
		var frames: Array = ship[forms[i]]["top_down"]["change_to"][forms[(i + 1) % 3]]
		assert_eq(frames.size(), 4, forms[i])
		for path: String in frames:
			assert_true(ResourceLoader.exists("res://" + path), path)


func test_the_ship_blinks_slowly_then_fast_for_the_last_third_of_its_safe_time() -> void:
	assert_true(StageView.blink_shows(0, 90, 7), "not safe: always drawn")
	var slow: Array[bool] = []
	for tick: int in 12:
		slow.append(StageView.blink_shows(60, 90, tick))
	assert_eq(slow, [true, true, true, true, true, true, false, false, false, false, false, false] as Array[bool])
	var fast: Array[bool] = []
	for tick: int in 4:
		fast.append(StageView.blink_shows(30, 90, tick))
	assert_eq(fast, [true, true, false, false] as Array[bool], "the last third")


func test_the_shake_is_most_beside_the_ship_and_nothing_far_away() -> void:
	assert_eq(StageView.shake_size(0.0), StageView.SHAKE_MOST)
	assert_eq(StageView.shake_size(130.0), 2)
	assert_eq(StageView.shake_size(400.0), 0)


func test_the_boss_seen_far_below_crosses_the_whole_screen() -> void:
	assert_lt(StageView.sighting_x(0, 720), 0)
	assert_eq(StageView.sighting_x(360, 720), 128)
	assert_gt(StageView.sighting_x(719, 720), 256)


func test_a_bonus_shows_its_line_for_a_while_and_the_pause_panel_names_the_shake() -> void:
	var hud: Hud = autofree(Hud.new())
	hud.bonus("SQUADRON", 1000)
	assert_eq(hud.bonus_line, "SQUADRON BONUS 1000")
	assert_eq(hud.bonus_ticks, Hud.BONUS_TICKS)
	assert_eq(hud.words_of(["shake", "SHAKE ON"]), "SHAKE ON")
	hud.shake_on = false
	assert_eq(hud.words_of(["shake", "SHAKE ON"]), "SHAKE OFF")
	assert_eq(hud.words_of(["resume", "RESUME"]), "RESUME")


func test_an_explosions_frames_are_each_held_three_ticks_first_to_last() -> void:
	var seen: Array[int] = []
	for left: int in range(30, 0, -1):
		seen.append(StageView.burst_frame(left, 10))
	assert_eq(seen.slice(0, 7), [0, 0, 0, 1, 1, 1, 2] as Array[int])
	assert_eq(seen.slice(27), [9, 9, 9] as Array[int])


func test_the_asset_map_has_nine_frames_of_each_explosion_and_they_exist() -> void:
	var effect: Dictionary = AssetMap.read()["effect"]
	for size: String in ["explosion_small", "explosion_large"]:
		assert_eq((effect[size] as Array).size(), 9, size)
		for path: String in effect[size]:
			assert_true(ResourceLoader.exists("res://" + path), path)


func test_a_plane_banks_only_while_it_moves_across_fast_enough() -> void:
	assert_eq(StageView.moving_across(0.0), 0)
	assert_eq(StageView.moving_across(0.3), 0, "a slow drift is level flight")
	assert_eq(StageView.moving_across(1.2), 1)
	assert_eq(StageView.moving_across(-0.7), -1)


func test_every_gun_enemy_shot_enemy_and_item_has_its_pictures_in_the_map() -> void:
	var map: Dictionary = AssetMap.read()
	var data: SimData = DataLoader.stage_data("orbit_patrol")
	var wanted: Array[String] = ["bomb", "item_shield"]
	for gun: String in data.guns:
		wanted.append("shot_" + gun)
	for kind: String in data.patterns["kinds"]:
		wanted.append("enemy_shot_" + kind)
	for key: String in wanted:
		assert_gt((map["effect"].get(key, []) as Array).size(), 0, key)
		for path: String in map["effect"].get(key, []):
			assert_true(ResourceLoader.exists("res://" + path), path)
	for type: String in data.enemies:
		assert_eq(AssetMap.enemy(map, type, "top_down").size(), 1, type)
		var bank: Dictionary = AssetMap.enemy_bank(map, type, "top_down")
		assert_true(ResourceLoader.exists("res://" + String(bank.get("left", ""))) and ResourceLoader.exists("res://" + String(bank.get("right", ""))), type)



func test_coming_about_plays_its_frames_forward_and_then_backward_and_the_stars_turn_with_it() -> void:
	assert_eq(StageView.flip_frame(72, 72, 6, 1), 0)
	assert_eq(StageView.flip_frame(1, 72, 6, 1), 5)
	assert_eq(StageView.flip_frame(72, 72, 6, -1), 5, "turning back to face up the field: the same frames backward")
	assert_eq(StageView.flip_frame(1, 72, 6, -1), 0)
	assert_eq(StageView.star_pace(1, 0, 72), 1.0)
	assert_eq(StageView.star_pace(-1, 0, 72), -1.0, "flying back, the stars run the other way")
	assert_eq(StageView.star_pace(1, 72, 72), 1.0)
	assert_eq(StageView.star_pace(1, 36, 72), 0.0, "half way through coming about they stand still")
	assert_eq(StageView.star_pace(1, 0, 0), 1.0)


func test_the_pause_panel_has_a_music_and_a_sound_volume_and_they_step_inside_their_range() -> void:
	var hud: Hud = Hud.new()
	add_child_autofree(hud)
	hud.music_volume = 7
	hud.sound_volume = 0
	assert_eq(hud.words_of(["music", "MUSIC %d"]), "< MUSIC 7 >")
	assert_eq(hud.words_of(["sound", "SOUND %d"]), "< SOUND 0 >")
	var does: Array = (Hud.PANELS["pause"] as Array).map(func(entry: Array) -> String: return entry[0])
	assert_true(does.has("music") and does.has("sound"))
	assert_eq([Settings.stepped(10, 1), Settings.stepped(0, -1), Settings.stepped(5, -1)], [10, 0, 4])
	assert_eq(Settings.volume_db(7, Settings.MUSIC_UNITY), 0.0, "MUSIC 7 plays the song as rendered: the old scale's 10")
	assert_almost_eq(Settings.volume_db(6, Settings.SOUND_UNITY), linear_to_db(0.2), 0.0001, "SOUND 6 is the old scale's 2")
	assert_eq(Settings.volume_db(0, Settings.MUSIC_UNITY), -80.0, "the bottom step is silent")
	assert_gt(Settings.volume_db(10, Settings.MUSIC_UNITY), 0.0, "room above for the music")
	assert_eq([Settings.MUSIC_START, Settings.SOUND_START], [7, 6])


func test_an_engine_flame_stands_on_its_nozzle_and_flickers_by_the_tick() -> void:
	assert_eq([StageView.engine_frame(0, 3, 4), StageView.engine_frame(2, 3, 4), StageView.engine_frame(3, 3, 4), StageView.engine_frame(12, 3, 4)], [0, 0, 1, 0])
	assert_eq(StageView.engine_corner(Vector2(60, 10), Vector2(9, 19)), Vector2(56, -8), "its foot row is the mouth's row; it reaches astern past the picture's edge")
	var engines: Array = AssetMap.boss(AssetMap.read(), "methyl_picket").get("engines", [])
	var nozzles: int = 0
	for group: Dictionary in engines:
		assert_eq((group["frames"] as Array).size(), 4)
		nozzles += (group["at"] as Array).size()
	assert_eq(nozzles, 4, "the slab's four nozzles, in two sizes")


func test_a_boss_part_flashes_for_four_ticks_after_a_hit() -> void:
	assert_true(StageView.part_flashes(10, 10))
	assert_true(StageView.part_flashes(13, 10))
	assert_false(StageView.part_flashes(14, 10))
	assert_false(StageView.part_flashes(3, -1), "never hit")
