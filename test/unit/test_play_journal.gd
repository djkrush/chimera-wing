extends GutTest
## The play journal: named fields, the clock time added by its thread, and off in tests.

const PATH: String = "user://test_journal/journal.jsonl"


func after_each() -> void:
	PlayJournal.close()
	if FileAccess.file_exists(PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))


func test_the_journal_is_off_in_a_test_run() -> void:
	assert_false(Settings.journal_on)
	assert_false(PlayJournal.is_open())


func test_when_the_journal_is_allowed() -> void:
	assert_true(Settings.journal_allowed(true, "", false), "from source")
	assert_true(Settings.journal_allowed(false, "develop", false), "a develop build")
	assert_false(Settings.journal_allowed(false, "main", false), "a main build never writes one")
	assert_false(Settings.journal_allowed(false, "", false), "a build with no stamp")
	assert_false(Settings.journal_allowed(true, "develop", true), "no screen: tests and bot runs")


func test_an_event_line_becomes_named_fields() -> void:
	assert_eq(PlayJournal.entry_of("220 kill fighter twin"), {"tick": 220, "ev": "kill", "type": "fighter", "by": "twin"})
	assert_eq(PlayJournal.entry_of("60 state 2647435461 128 28 2 0 4"),
			{"tick": 60, "ev": "state", "rng": 2647435461, "across": 128, "forward": 28, "player_bullets": 2, "enemy_bullets": 0, "targets": 4})
	assert_eq(PlayJournal.entry_of("not an event"), {})


func test_it_writes_start_the_events_a_flag_and_quit_each_with_a_clock_time() -> void:
	PlayJournal.open(ProjectSettings.globalize_path(PATH))
	PlayJournal.feed(PackedStringArray(["0 stage_start fixture_min top_down 1 chimera twin - - 3 -", "120 spawn fighter 56 236"]), 0)
	PlayJournal.feed(PackedStringArray(["skipped", "220 kill fighter twin"]), 1)
	PlayJournal.flag(230, "fixture_min", "", "")
	PlayJournal.close()
	var lines: PackedStringArray = FileAccess.get_file_as_string(PATH).strip_edges().split("\n")
	var events: Array[String] = []
	for line: String in lines:
		var entry: Dictionary = JSON.parse_string(line)
		assert_true(entry.has("time") and String(entry["time"]).length() >= 19, line)
		events.append(entry["ev"])
	assert_eq(events, ["start", "stage_start", "spawn", "kill", "flag", "quit"] as Array[String])
	var first: Dictionary = JSON.parse_string(lines[0])
	assert_eq(int(first["journal"]), Settings.journal_version())
	assert_eq(JSON.parse_string(lines[3])["by"], "twin")


func test_feeding_a_closed_journal_does_nothing() -> void:
	PlayJournal.feed(PackedStringArray(["220 kill fighter twin"]), 0)
	PlayJournal.flag(1, "x", "", "")
	assert_false(FileAccess.file_exists(PATH))
