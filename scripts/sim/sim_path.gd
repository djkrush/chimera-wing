class_name SimPath
extends RefCounted
## Where a path puts a target: an offset from its spawn point at a given age in ticks. A path names its curve.
##   line  velocity times age
##   sine  line, plus sway[0] pixels across times the sine of one full turn every sway[1] ticks

const CURVES: Array[String] = ["line", "sine"]


static func across(path: Dictionary, age: int) -> float:
	var velocity: Array = path.get("velocity", [0, 0])
	var out: float = float(velocity[0]) * age
	if path.get("curve", "line") == "sine":
		var sway: Array = path.get("sway", [0, 1])
		out += float(sway[0]) * sin(TAU * float(age) / float(sway[1]))
	return out


static func forward(path: Dictionary, age: int) -> float:
	var velocity: Array = path.get("velocity", [0, 0])
	return float(velocity[1]) * age


## What is wrong with a path's data, as sentences.
static func problems(id: String, path: Dictionary) -> PackedStringArray:
	var out: PackedStringArray = PackedStringArray()
	if not CURVES.has(path.get("curve", "")):
		out.append("path %s: curve must be one of %s" % [id, ", ".join(CURVES)])
	var velocity: Variant = path.get("velocity")
	if not (velocity is Array and (velocity as Array).size() == 2):
		out.append("path %s: velocity must be a pair" % id)
	if path.get("curve", "") == "sine":
		var sway: Variant = path.get("sway")
		if not (sway is Array and (sway as Array).size() == 2 and float((sway as Array)[1]) > 0.0):
			out.append("path %s: sway must be a pair, pixels and ticks, with ticks above zero" % id)
	return out
