class_name SimFixture
extends RefCounted
## Small hand-made data for the simulation's unit tests, so they do not move when the game's data is tuned.


static func data() -> SimData:
	var d: SimData = SimData.new()
	d.stage_id = "unit"
	d.hulls = {"chimera": {"shields": 3, "invulnerable_ticks": 5, "guns": {"fighter": ["twin"]}}}
	d.roles = {"fighter": {"top_down": {"speed": 2.0, "hit": [4, 5], "job": "test"}},
			"guardian": {"top_down": {"speed": 1.0, "hit": [5, 6], "job": "test"}}}
	d.guns = {"twin": {"form": "fighter", "top_down": {"every": 9, "cap": 5, "bullets": [
			{"from": [-3, 6], "velocity": [0, 6], "damage": 1, "hit": [1, 3]},
			{"from": [3, 6], "velocity": [0, 6], "damage": 1, "hit": [1, 3]}]}},
			"spread": {"form": "guardian", "top_down": {"every": 12, "cap": 9, "bullets": [
			{"from": [0, 6], "velocity": [0, 4], "damage": 1, "hit": [1, 1]}]}}}
	d.enemies = {"fighter": {"hp": 2, "hit": [6, 6], "points": 100, "ammo": 2, "layer": "air"}}
	d.paths = {"down": {"curve": "line", "velocity": [0, -1]}, "still": {"curve": "line", "velocity": [0, 0]},
			"sway": {"curve": "sine", "velocity": [0, -1], "sway": [24, 120]}}
	d.patterns = {"kinds": {"aim": {"hit": [2, 2], "flight": "aimed"}, "straight": {"hit": [2, 2], "flight": "straight"}},
			"patterns": {"drop": {"first": [10, 10], "every": 20, "bullets": [{"kind": "straight", "speed": 2.0}]},
			"aimed": {"first": [5, 9], "every": 0, "bullets": [{"kind": "aim", "speed": 2.0}]}}}
	d.stage = {"mode": "top_down", "target_ticks": 600, "caps": {"player": 100, "enemy": 200, "targets": 40},
			"timeline": [{"t": 10, "spawn": "fighter", "count": 2, "gap": 5, "at": [128, 200], "step": [20, 0], "path": "still", "pattern": ""}],
			"ends": "all_spawned_gone"}
	return d


## A simulation of data() with one change: the timeline.
static func sim(timeline: Array, seed_value: int = 1, shields: int = -1) -> Simulation:
	var d: SimData = data()
	d.stage["timeline"] = timeline
	return Simulation.new(d, SimRng.new(seed_value), "chimera", shields)


static func entry(t: int, at: Array, path: String = "still", pattern: String = "", count: int = 1) -> Dictionary:
	return {"t": t, "spawn": "fighter", "count": count, "gap": 0, "at": at, "step": [0, 0], "path": path, "pattern": pattern}


static func steps(s: Simulation, count: int, record: int = 0) -> void:
	for i: int in count:
		s.step(record)


## The names of the events so far, in order, without `state` lines.
static func names(s: Simulation) -> Array[String]:
	var out: Array[String] = []
	for line: String in s.events.lines:
		var name: String = line.split(" ")[1]
		if name != "state":
			out.append(name)
	return out


## data() with a boss: one gun (hp 4) and a core (hp 6) that waits on it; it arrives in 10 ticks at (128, 150)
## and sits still. The timeline is one fighter at tick 1 that leaves at once, so the boss starts on tick 2.
static func boss_data() -> SimData:
	var d: SimData = data()
	d.bosses = {"programs": {
			"pair": {"cycle": 50, "steps": [{"t": 5, "fire": "aimed", "kind": "aim", "count": 2, "spread": 0.2, "speed": 2.0}]},
			"fan": {"cycle": 50, "steps": [{"t": 0, "fire": "fan", "kind": "straight", "count": 3, "spread": 0.5, "speed": 1.0}]},
			"ring": {"cycle": 40, "steps": [{"t": 0, "fire": "ring", "kind": "straight", "count": 4, "speed": 1.0, "turn": 0.5}]}},
			"bosses": {"picket": {"name": "PICKET", "enter": {"from": [128, 250], "to": [128, 150], "ticks": 10}, "dying_ticks": 3,
			"parts": {"gun": {"at": [-20, 0], "hit": [6, 6], "hp": 4, "points": 500, "program": "pair", "offset": 0},
			"core": {"at": [0, 4], "hit": [8, 8], "hp": 6, "points": 3000, "program": "ring", "offset": 0, "waits_on": ["gun"]}}}}}
	d.stage["timeline"] = [{"t": 1, "spawn": "fighter", "count": 1, "gap": 0, "at": [128, 400], "step": [0, 0], "path": "still", "pattern": ""}]
	d.stage["boss"] = "picket"
	d.stage["ends"] = "boss_beaten"
	return d
