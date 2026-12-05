class_name SimPath
extends RefCounted
## Where a path puts a target: an offset from its spawn point at a given age in ticks. A path names its curve.
##   line  velocity times age
##   sine  line, plus sway[0] pixels across times the sine of one full turn every sway[1] ticks
##   legs  each leg [ticks, across a tick, forward a tick] flown in turn; after the last, its velocity is kept.
##         A leg of [90, 0, 0] is a hold. One curve writes a dive that levels out, a park-and-leave, a V's break.

##   ground  a machine on the ground (side view): it stands on the ground line and goes back with the stage's
##           scroll, less its own `drive` in pixels a tick. The simulation places it; this file gives no offset.
##   seek    a missile: it leaves along `heading` at `speed`, turns toward the ship by up to `turn` radians a tick
##           for its first `ticks`, then flies straight. The simulation steers it; this file gives no offset.
const CURVES: Array[String] = ["line", "sine", "legs", "ground", "seek"]
## The curves the simulation places itself, from more than a target's age.
const STEERED: Array[String] = ["ground", "seek"]


static func across(path: Dictionary, age: int) -> float:
	if path.get("curve", "line") == "legs":
		return _legs(path, age, 1)
	var velocity: Array = path.get("velocity", [0, 0])
	var out: float = float(velocity[0]) * age
	if path.get("curve", "line") == "sine":
		var sway: Array = path.get("sway", [0, 1])
		out += float(sway[0]) * sin(TAU * float(age) / float(sway[1]))
	return out


## A sine path's sway alone (0 for any other curve): `across` already holds it. In side view the simulation moves
## it from the first number of the pair (forward) to the second (up), so a weaving plane weaves up and down.
static func sway(path: Dictionary, age: int) -> float:
	if path.get("curve", "line") != "sine":
		return 0.0
	var pair: Array = path.get("sway", [0, 1])
	return float(pair[0]) * sin(TAU * float(age) / float(pair[1]))


static func forward(path: Dictionary, age: int) -> float:
	if path.get("curve", "line") == "legs":
		return _legs(path, age, 2)
	var velocity: Array = path.get("velocity", [0, 0])
	return float(velocity[1]) * age


static func _legs(path: Dictionary, age: int, axis: int) -> float:
	var out: float = 0.0
	var left: int = age
	var last: Array = [0, 0, 0]
	for leg: Array in (path.get("legs", []) as Array):
		last = leg
		var ticks: int = mini(left, int(leg[0]))
		out += float(leg[axis]) * ticks
		left -= ticks
		if left <= 0:
			return out
	return out + float(last[axis]) * left


## What is wrong with a path's data, as sentences.
static func problems(id: String, path: Dictionary) -> PackedStringArray:
	var out: PackedStringArray = PackedStringArray()
	if not CURVES.has(path.get("curve", "")):
		out.append("path %s: curve must be one of %s" % [id, ", ".join(CURVES)])
	if path.get("curve", "") == "legs":
		var legs: Variant = path.get("legs")
		if not (legs is Array) or (legs as Array).is_empty():
			out.append("path %s: legs must be a list of [ticks, across, forward]" % id)
			return out
		for leg: Variant in (legs as Array):
			if not (leg is Array and (leg as Array).size() == 3 and int((leg as Array)[0]) >= 1):
				out.append("path %s: a leg is [ticks, across, forward] with ticks of 1 or more" % id)
		var end: Array = (legs as Array)[-1]
		if end.size() == 3 and float(end[1]) == 0.0 and float(end[2]) == 0.0:
			out.append("path %s: the last leg must move, or the target never leaves" % id)
		return out
	if path.get("curve", "") == "ground":
		if absf(float(path.get("drive", 0))) > 4.0:
			out.append("path %s: drive is pixels a tick, 4 at most either way" % id)
		return out
	if path.get("curve", "") == "seek":
		var heading: Variant = path.get("heading")
		if float(path.get("speed", 0)) <= 0.0 or float(path.get("turn", -1)) < 0.0 or int(path.get("ticks", -1)) < 0:
			out.append("path %s: seek needs a speed above zero, and turn and ticks of 0 or more" % id)
		if not (heading is Array and (heading as Array).size() == 2) or (float((heading as Array)[0]) == 0.0 and float((heading as Array)[1]) == 0.0):
			out.append("path %s: heading is a pair that is not zero" % id)
		return out
	var velocity: Variant = path.get("velocity")
	if not (velocity is Array and (velocity as Array).size() == 2):
		out.append("path %s: velocity must be a pair" % id)
	if path.get("curve", "") == "sine":
		var sway: Variant = path.get("sway")
		if not (sway is Array and (sway as Array).size() == 2 and float((sway as Array)[1]) > 0.0):
			out.append("path %s: sway must be a pair, pixels and ticks, with ticks above zero" % id)
	return out
