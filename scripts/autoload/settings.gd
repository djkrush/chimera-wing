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


func _ready() -> void:
	journal_on = journal_allowed(from_source(), build_stamp().get("branch", ""), DisplayServer.get_name() == "headless")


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
