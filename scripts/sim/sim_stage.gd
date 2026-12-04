class_name SimStage
extends RefCounted
## A stage's timeline: what spawns on each tick, and when everything has spawned. An entry spawns `count` of one
## enemy, one every `gap` ticks from tick `t`, the first at `at` and each next one `step` further. An entry may
## fly its path mirrored (`mirror`), pay a bonus when the whole group is destroyed (`bonus`: {name, points, drop}) and
## give each plane planes of its own to launch (`launch`).

## `boss_beaten` belongs to a stage with a boss; flown without it, that stage ends as `all_spawned_gone`.
const ENDS: Array[String] = ["all_spawned_gone", "boss_beaten"]

var timeline: Array = []
var ends: String = ""
var _last_tick: int = 0
var _total: int = 0


func _init(stage: Dictionary = {}) -> void:
	timeline = stage.get("timeline", [])
	ends = stage.get("ends", "")
	for entry: Dictionary in timeline:
		var count: int = int(entry.get("count", 1))
		_total += count + count * int((entry.get("launch", {}) as Dictionary).get("limit", 0))
		_last_tick = maxi(_last_tick, int(entry.get("t", 0)) + (count - 1) * int(entry.get("gap", 0)))


## How many enemies the whole timeline can spawn, with the planes its planes launch.
func total() -> int:
	return _total


## The spawns due on this tick, in timeline order: { "type", "x", "y", "path", "pattern", "mirror", "group",
## "launch" }.
func spawns_at(tick: int) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for index: int in timeline.size():
		var entry: Dictionary = timeline[index]
		var since: int = tick - int(entry.get("t", 0))
		var gap: int = int(entry.get("gap", 0))
		var count: int = int(entry.get("count", 1))
		if since < 0:
			continue
		var at: Array = entry.get("at", [0, 0])
		var step: Array = entry.get("step", [0, 0])
		for i: int in count:
			if i * gap == since:
				out.append({"type": entry.get("spawn", ""), "x": float(at[0]) + float(step[0]) * i,
						"y": float(at[1]) + float(step[1]) * i, "path": entry.get("path", ""), "pattern": entry.get("pattern", ""),
						"mirror": bool(entry.get("mirror", false)), "group": index if entry.has("bonus") else -1,
						"launch": entry.get("launch", {})})
	return out


## True once nothing more will spawn.
func all_spawned(tick: int) -> bool:
	return tick >= _last_tick


## True when everything the timeline spawns has come and gone: the end of a stage with no boss, and the moment
## a boss starts.
func cleared(tick: int, live_targets: int) -> bool:
	return ENDS.has(ends) and all_spawned(tick) and live_targets == 0
