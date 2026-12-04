class_name SimPath
extends RefCounted
## Where a path puts a target: an offset from its spawn point at a given age in ticks. A path names its curve.
##   line  velocity times age
##   sine  line, plus sway[0] pixels across times the sine of one full turn every sway[1] ticks
##   legs  each leg [ticks, across a tick, forward a tick] flown in turn; after the last, its velocity is kept.
##         A leg of [90, 0, 0] is a hold. One curve writes a dive that levels out, a park-and-leave, a V's break.

const CURVES: Array[String] = ["line", "sine", "legs"]


static func across(path: Dictionary, age: int) -> float:
	if path.get("curve", "line") == "legs":
		return _legs(path, age, 1)
	var velocity: Array = path.get("velocity", [0, 0])
	var out: float = float(velocity[0]) * age
	if path.get("curve", "line") == "sine":
		var sway: Array = path.get("sway", [0, 1])
		out += float(sway[0]) * sin(TAU * float(age) / float(sway[1]))
	return out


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
	var velocity: Variant = path.get("velocity")
	if not (velocity is Array and (velocity as Array).size() == 2):
		out.append("path %s: velocity must be a pair" % id)
	if path.get("curve", "") == "sine":
		var sway: Variant = path.get("sway")
		if not (sway is Array and (sway as Array).size() == 2 and float((sway as Array)[1]) > 0.0):
			out.append("path %s: sway must be a pair, pixels and ticks, with ticks above zero" % id)
	return out
