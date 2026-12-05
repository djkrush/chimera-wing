extends Node
## Settings that are not play rules: where tool output goes, whether the journal is on, and the seed of the looks
## random source. Nothing in scripts/sim/ may name this.

const BUILD_STAMP: String = "res://data/play/build.json"
const JOURNAL_VERSION: String = "res://data/play/journal_version.json"

## The journal is on from source and in a build whose stamp names any branch but `main`; off with no screen
## (tests and bot runs). test/fixtures/clean_slate.gd turns it off before every test run.
var journal_on: bool = false
var looks_seed: int = 1
## Whether the field shakes when something big blows up (the PAUSE panel's SHAKE line). Kept for the run only.
var shake: bool = true
## How loud the music and the sounds are, 0 to VOLUME_STEPS (the PAUSE panel's MUSIC and SOUND lines). Kept between
## runs in user://settings.cfg, except with no screen (tests and bot runs), where they are the starting levels.
const VOLUME_STEPS: int = 10
const SAVED: String = "user://settings.cfg"
## The levels a new player starts at, and the setting at which each plays its file as rendered (0 dB). The owner
## liked the first scale's MUSIC 10 and SOUND 2 and asked for those to sit at 7 and 6 (2026-12-05): music has room
## above its file's level, and sounds top out at a third of theirs.
const MUSIC_START: int = 7
const SOUND_START: int = 6
const MUSIC_UNITY: float = 7.0
const SOUND_UNITY: float = 30.0
## The scale saved volumes are on; levels saved on an older scale are dropped for the starting ones.
const VOLUME_SCALE: int = 2
var music_volume: int = MUSIC_START
var sound_volume: int = SOUND_START


func _ready() -> void:
	if DisplayServer.get_name() != "headless":
		var saved: ConfigFile = ConfigFile.new()
		if saved.load(SAVED) == OK and int(saved.get_value("volume", "scale", 1)) == VOLUME_SCALE:
			music_volume = clampi(int(saved.get_value("volume", "music", MUSIC_START)), 0, VOLUME_STEPS)
			sound_volume = clampi(int(saved.get_value("volume", "sound", SOUND_START)), 0, VOLUME_STEPS)
	journal_on = journal_allowed(from_source(), build_stamp().get("branch", ""), DisplayServer.get_name() == "headless")


## A volume one step up or down, kept inside 0 to VOLUME_STEPS.
static func stepped(volume: int, by: int) -> int:
	return clampi(volume + by, 0, VOLUME_STEPS)


## A volume as decibels for a player: `unity` is the setting that plays the file as rendered (0 dB), each step is an
## even share of loudness, 0 is silent.
static func volume_db(volume: int, unity: float) -> float:
	return -80.0 if volume <= 0 else linear_to_db(float(volume) / unity)


## Writes the volumes where the next run reads them. Nothing is written with no screen.
func save_volumes() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var saved: ConfigFile = ConfigFile.new()
	saved.set_value("volume", "scale", VOLUME_SCALE)
	saved.set_value("volume", "music", music_volume)
	saved.set_value("volume", "sound", sound_volume)
	saved.save(SAVED)


static func journal_allowed(source: bool, branch: String, headless: bool) -> bool:
	if headless:
		return false
	return source or (branch != "" and branch != "main")


## True when the game runs from the project folder and not from an exported build.
static func from_source() -> bool:
	return OS.has_feature("editor")


static func build_stamp() -> Dictionary:
	return DataLoader.read(BUILD_STAMP)


static func journal_version() -> int:
	return int(DataLoader.read(JOURNAL_VERSION).get("version", 0))


## Where the game writes a kind of output: tools/out/<kind>/ from source, <kind>/ beside the program in a build.
static func out_dir(kind: String) -> String:
	if from_source():
		return ProjectSettings.globalize_path("res://tools/out").path_join(kind)
	return OS.get_executable_path().get_base_dir().path_join(kind)
