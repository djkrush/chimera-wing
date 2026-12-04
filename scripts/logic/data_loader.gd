class_name DataLoader
extends RefCounted
## Reads the data files into the dictionaries a simulation is built from. The simulation itself never reads a file.

const HULLS: String = "res://data/ship/hulls.json"
const ROLES: String = "res://data/ship/form_roles.json"
const GUNS: String = "res://data/ship/guns.json"
const ENEMIES: String = "res://data/enemies/enemies.json"
const PATHS: String = "res://data/enemies/paths.json"
const PATTERNS: String = "res://data/enemies/patterns.json"
const BOSSES: String = "res://data/bosses/bosses.json"
const STAGE: String = "res://data/stages/%s.json"


## A JSON file as a dictionary; empty when the file is missing or is not an object.
static func read(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed if parsed is Dictionary else {}


static func stage_exists(stage_id: String) -> bool:
	return stage_id.is_valid_filename() and FileAccess.file_exists(STAGE % stage_id)


## Every stage's data by id.
static func stages() -> Dictionary:
	var out: Dictionary = {}
	for file: String in DirAccess.get_files_at(STAGE.get_base_dir()):
		if file.ends_with(".json"):
			out[file.get_basename()] = read(STAGE % file.get_basename())
	return out


## Everything a simulation of this stage needs. Check it with SimData.problems before building one.
static func stage_data(stage_id: String) -> SimData:
	var data: SimData = SimData.new()
	data.hulls = read(HULLS)
	data.roles = read(ROLES)
	data.guns = read(GUNS)
	data.enemies = read(ENEMIES)
	data.paths = read(PATHS)
	data.patterns = read(PATTERNS)
	data.bosses = read(BOSSES)
	data.stage = read(STAGE % stage_id) if stage_id.is_valid_filename() else {}
	data.stage_id = stage_id
	return data
