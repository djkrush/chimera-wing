class_name SimBoss
extends RefCounted
## A boss: a parent with a position and no hit points, and parts that are targets in the one target list, each
## placed at the parent's position plus its own offset. There are two kinds. One with `enter` flies in, then holds
## and sways. One with `pass` is a long hull the ship flies over: it runs down the field at a steady speed, and
## when its far end has gone by with parts still alive the ship comes about (`turn_ticks`, nothing on the field)
## and the hull runs back up the field from under it; and so on, down and up, as many times as it takes. Each part fires by a
## fixed program off the boss's clock; no random number is drawn here, so a fight is the same every time. The
## format is docs/designs/phase-f.md sections 3, 4 and 15.
##   aimed  `count` bullets fanned `spread` apart about the line to where the ship is
##   fan    `count` bullets fanned `spread` apart about straight down the field, turned by `angle`
##   ring   `count` bullets evenly all round, each ring turned `turn` from the one before

## An aimed step of a hull flown over fires only from a gun at least this far ahead of the ship.
const AIM_AHEAD: float = 24.0
const FIRES: Array[String] = ["aimed", "fan", "ring"]
const STEP_FIELDS: Array[String] = ["t", "fire", "kind", "count", "spread", "speed", "angle", "turn"]
const PART_FIELDS: Array[String] = ["at", "hit", "hp", "points", "program", "offset", "waits_on", "optional", "bonus", "launch"]

var id: String = ""
var def: Dictionary = {}
var x: float = 0.0
var y: float = 0.0
## Ticks since it started flying in, and since it arrived (-1 until then).
var age: int = 0
var clock: int = -1
## Its parts, in the data's order.
var parts: Array[SimTarget] = []
## A hull flown over: which pass this is (from 1), which way it runs (1 down the field, -1 back up it, every second
## pass), and the ticks left of the ship's coming about between passes (-1 during a pass).
var passes: int = 1
var way: int = 1
var turning: int = -1
## True on the one tick a turn starts and on the one tick a new pass starts.
var turn_began: bool = false
var pass_began: bool = false
## Ticks left of its breaking up; -1 while it is not beaten.
var dying: int = -1
## True once it has broken up: the stage is cleared.
var done: bool = false
## The axis a flown hull runs along (0 for `x`, 1 for `y`) and the field's length on it: the flight's mode. In side
## view a flown boss stands on the ground, `across` above it.
var axis: int = 1
var span: float = SimTopDown.FORWARD


func _init(p_id: String = "", p_def: Dictionary = {}, mode: SimMode = null) -> void:
	id = p_id
	def = p_def
	if mode != null:
		axis = mode.axis
		span = mode.span
	if flown():
		if axis == 1:
			x = float(_pass()["across"])
			y = _pass_start()
		else:
			x = _pass_start()
			y = float(_pass()["across"]) + (mode.ground if mode != null else 0.0)
		clock = 0
		return
	var from: Array = (def.get("enter", {}) as Dictionary).get("from", [0, 0])
	x = float(from[0])
	y = float(from[1])


## True for a hull the ship flies over in passes.
func flown() -> bool:
	return def.has("pass")


func _pass() -> Dictionary:
	return def.get("pass", {})


## Where the hull's middle is as a pass starts: its near end just past the far edge of the field.
func _pass_start() -> float:
	return span + float(_pass()["length"]) / 2.0


## Its place along the axis it runs on.
func _along() -> float:
	return x if axis == 0 else y


## True once it has arrived and until it is beaten, and not while it comes about: its parts can be hurt and fire.
func holding() -> bool:
	return clock >= 0 and dying < 0 and turning < 0


func beaten() -> bool:
	return dying >= 0 or done


## One tick of flight: in along a straight line, then holding with its sway. Places every part.
func move() -> void:
	age += 1
	if flown():
		_move_flown()
		return
	var enter: Dictionary = def.get("enter", {})
	var from: Array = enter.get("from", [0, 0])
	var to: Array = enter.get("to", [0, 0])
	var ticks: int = maxi(1, int(enter.get("ticks", 1)))
	if clock < 0:
		var share: float = minf(1.0, float(age) / float(ticks))
		x = float(from[0]) + (float(to[0]) - float(from[0])) * share
		y = float(from[1]) + (float(to[1]) - float(from[1])) * share
		if age >= ticks:
			clock = 0
	elif dying < 0:
		clock += 1
		var sway: Array = (def.get("hold", {}) as Dictionary).get("sway", [0, 1])
		x = float(to[0]) + float(sway[0]) * sin(TAU * float(clock) / float(sway[1]))
		y = float(to[1])
	for part: SimTarget in parts:
		part.x = x + part.start_x
		part.y = y + part.start_y
	var live: Dictionary = {}
	for part: SimTarget in parts:
		live[part.part] = part.alive
	for part: SimTarget in parts:
		part.protected = not holding()
		for other: String in part.waits_on:
			if live.get(other, false):
				part.protected = true


## One tick of a hull flown over. It keeps running while it breaks up, and the ship does not come about for it then.
func _move_flown() -> void:
	turn_began = false
	pass_began = false
	var half: float = float(_pass()["length"]) / 2.0
	if turning >= 0:
		turning -= 1
		if turning < 0:
			way = -way
			passes += 1
			pass_began = true
	else:
		if dying < 0:
			clock += 1
		if axis == 1:
			y -= float(_pass()["speed"]) * way
		else:
			x -= float(_pass()["speed"]) * way
		if dying < 0 and (_along() < -half if way > 0 else _along() > span + half):
			turning = int(_pass()["turn_ticks"])
			turn_began = true
	var live: Dictionary = {}
	for part: SimTarget in parts:
		live[part.part] = part.alive
	for part: SimTarget in parts:
		part.x = x + part.start_x
		part.y = y + part.start_y
		var at: float = part.x if axis == 0 else part.y
		part.protected = not holding() or at < 0.0 or at > span
		for other: String in part.waits_on:
			if live.get(other, false):
				part.protected = true


## True when a part of a hull flown over may fire a step: an aimed step only at a ship the gun is still ahead of,
## the way the ship faces (a gun the ship has passed does not turn to fire after it).
## `ship_along` is the ship's place on the axis the hull runs along.
func may_fire(part: SimTarget, step: Dictionary, ship_along: float, facing: int = 1) -> bool:
	var at: float = part.x if axis == 0 else part.y
	return not flown() or step.get("fire", "") != "aimed" or (at - ship_along) * facing >= AIM_AHEAD


## How many parts that must be destroyed still live (a part marked `optional` is not counted).
func left() -> int:
	var out: int = 0
	for part: SimTarget in parts:
		if part.alive and not part.optional:
			out += 1
	return out


## True when every part named is destroyed.
func all_gone(ids: Array) -> bool:
	for part: SimTarget in parts:
		if part.alive and ids.has(part.part):
			return false
	return true


## The steps a part's program fires on this tick of the boss's clock, each with the number of its cycle:
## [[step, cycle], ...].
static func steps_due(program: Dictionary, offset: int, clock: int) -> Array:
	var out: Array = []
	var cycle: int = int(program.get("cycle", 0))
	var t: int = clock - offset
	if cycle < 1 or t < 0:
		return out
	for step: Dictionary in (program.get("steps", []) as Array):
		if int(step.get("t", 0)) == t % cycle:
			out.append([step, t / cycle])
	return out


## The velocities of one step's bullets, each [across, forward], fired from a point with the ship at another.
## An angle is measured from straight down the field, turning toward larger across.
static func volley(step: Dictionary, from_x: float, from_y: float, ship_x: float, ship_y: float, cycle: int) -> Array:
	var out: Array = []
	var count: int = int(step.get("count", 1))
	var speed: float = float(step.get("speed", 0))
	var fire: String = step.get("fire", "")
	for i: int in count:
		var angle: float = 0.0
		if fire == "ring":
			angle = float(step.get("turn", 0)) * cycle + TAU * float(i) / float(count)
		else:
			var base: float = float(step.get("angle", 0))
			if fire == "aimed":
				var dx: float = ship_x - from_x
				var dy: float = ship_y - from_y
				base = atan2(dx, -dy) if dx * dx + dy * dy > 0.000001 else 0.0
			angle = base + (float(i) - float(count - 1) / 2.0) * float(step.get("spread", 0))
		out.append([sin(angle) * speed, -cos(angle) * speed])
	return out


## A step's bullets in a mode's own space. On the `y` axis this is `volley`. On the `x` axis (side view) "down the
## field" is back toward the ship's side, and an angle turns upward: the same step, laid on its side.
static func volley_along(p_axis: int, step: Dictionary, from_x: float, from_y: float, ship_x: float, ship_y: float, cycle: int) -> Array:
	if p_axis == 1:
		return volley(step, from_x, from_y, ship_x, ship_y, cycle)
	var out: Array = []
	for velocity: Array in volley(step, from_y, from_x, ship_y, ship_x, cycle):
		out.append([velocity[1], velocity[0]])
	return out


## What is wrong with the boss file's data, as sentences. `kinds` is the enemy bullet kinds.
static func problems(doc: Dictionary, kinds: Dictionary) -> PackedStringArray:
	var out: PackedStringArray = PackedStringArray()
	var programs: Dictionary = doc.get("programs", {})
	for program_id: String in programs:
		var program: Dictionary = programs[program_id]
		var cycle: int = int(program.get("cycle", 0))
		var steps: Array = program.get("steps", [])
		if cycle < 1 or steps.is_empty():
			out.append("program %s: needs a cycle of 1 or more ticks and at least one step" % program_id)
		for step: Dictionary in steps:
			for key: String in step:
				if not STEP_FIELDS.has(key):
					out.append("program %s: a step has no field %s" % [program_id, key])
			if not FIRES.has(step.get("fire", "")):
				out.append("program %s: fire must be one of %s" % [program_id, ", ".join(FIRES)])
			if not kinds.has(step.get("kind", "")):
				out.append("program %s: no bullet kind %s" % [program_id, step.get("kind", "")])
			if int(step.get("t", -1)) < 0 or int(step.get("t", 0)) >= maxi(cycle, 1):
				out.append("program %s: a step's t must be inside the cycle" % program_id)
			if int(step.get("count", 0)) < 1 or float(step.get("speed", 0)) <= 0.0:
				out.append("program %s: a step needs a count of 1 or more and a speed above zero" % program_id)
	var bosses: Dictionary = doc.get("bosses", {})
	for boss_id: String in bosses:
		var boss: Dictionary = bosses[boss_id]
		var enter: Dictionary = boss.get("enter", {})
		var over: Dictionary = boss.get("pass", {})
		if boss.has("pass") == boss.has("enter"):
			out.append("boss %s: needs exactly one of enter (it holds) and pass (it is flown over)" % boss_id)
		elif boss.has("pass"):
			if float(over.get("length", 0)) <= 0.0 or float(over.get("speed", 0)) <= 0.0 or int(over.get("turn_ticks", -1)) < 0 or not over.has("across"):
				out.append("boss %s: pass needs across, a length and a speed above zero, and turn_ticks of 0 or more" % boss_id)
			for part_id: String in (boss.get("parts", {}) as Dictionary):
				var at: Variant = (boss["parts"][part_id] as Dictionary).get("at")
				if SimData._pair(at) and absf(float(at[1])) > float(over.get("length", 0)) / 2.0:
					out.append("boss %s, part %s: is off the end of the hull" % [boss_id, part_id])
		elif not SimData._pair(enter.get("from")) or not SimData._pair(enter.get("to")) or int(enter.get("ticks", 0)) < 1:
			out.append("boss %s: enter needs from and to pairs and ticks of 1 or more" % boss_id)
		var hold: Dictionary = boss.get("hold", {})
		if hold.has("sway") and (not SimData._pair(hold["sway"]) or float(hold["sway"][1]) <= 0.0):
			out.append("boss %s: hold.sway is a pair, pixels and ticks, with ticks above zero" % boss_id)
		if int(boss.get("dying_ticks", -1)) < 0:
			out.append("boss %s: dying_ticks must be 0 or more" % boss_id)
		var parts: Dictionary = boss.get("parts", {})
		if parts.is_empty():
			out.append("boss %s: has no parts, so it cannot be beaten" % boss_id)
		for part_id: String in parts:
			var part: Dictionary = parts[part_id]
			var who: String = "boss %s, part %s" % [boss_id, part_id]
			for key: String in part:
				if not PART_FIELDS.has(key):
					out.append("%s: has no field %s" % [who, key])
			if not SimData._pair(part.get("at")) or not SimData._pair(part.get("hit")) or int(part.get("hp", 0)) < 1:
				out.append("%s: needs at and hit pairs and hp of 1 or more" % who)
			if part.has("program") and not programs.has(part["program"]):
				out.append("%s: no program %s" % [who, part["program"]])
			if int(part.get("offset", 0)) < 0:
				out.append("%s: offset must be 0 or more" % who)
			for other: Variant in (part.get("waits_on", []) as Array):
				if not parts.has(other):
					out.append("%s: waits on %s, which the boss does not have" % [who, other])
		if _waiting_loops(parts):
			out.append("boss %s: its parts wait on each other in a loop, so it cannot be beaten" % boss_id)
	return out


## True when no order exists in which every part can be destroyed.
static func _waiting_loops(parts: Dictionary) -> bool:
	var gone: Dictionary = {}
	var moved: bool = true
	while moved:
		moved = false
		for part_id: String in parts:
			if gone.has(part_id):
				continue
			var free: bool = true
			for other: Variant in ((parts[part_id] as Dictionary).get("waits_on", []) as Array):
				if parts.has(other) and not gone.has(other):
					free = false
			if free:
				gone[part_id] = true
				moved = true
	return gone.size() < parts.size()
