class_name SimData
extends RefCounted
## Everything a simulation is built from, as plain dictionaries (the data files, already read by something
## outside the simulation), and every fault in them as a sentence. The formats are docs/designs/phase-d.md.

const FORMS: Array[String] = ["fighter", "guardian", "battloid"]
const MODES: Array[String] = ["top_down"]
const LAYERS: Array[String] = ["air", "ground"]

var hulls: Dictionary = {}
var roles: Dictionary = {}
var guns: Dictionary = {}
var enemies: Dictionary = {}
var paths: Dictionary = {}
## The pattern file: { "kinds": {...}, "patterns": {...} }.
var patterns: Dictionary = {}
var stage: Dictionary = {}
var stage_id: String = ""


static func _pair(value: Variant) -> bool:
	return value is Array and (value as Array).size() == 2


## The forms a hull has a gun for, in changing order.
func forms_of(hull_id: String) -> Array[String]:
	var out: Array[String] = []
	var carried: Dictionary = (hulls.get(hull_id, {}) as Dictionary).get("guns", {})
	for form: String in FORMS:
		if carried.has(form) and not (carried[form] as Array).is_empty():
			out.append(form)
	return out


## The gun a form is flown with: the first the hull lists for it; "" for none.
func gun_of(hull_id: String, form: String) -> String:
	var carried: Dictionary = (hulls.get(hull_id, {}) as Dictionary).get("guns", {})
	var list: Array = carried.get(form, [])
	return list[0] if not list.is_empty() else ""


## What is wrong, as sentences; empty when a simulation can be built for this hull on this stage.
func problems(hull_id: String) -> PackedStringArray:
	var out: PackedStringArray = PackedStringArray()
	var mode: String = stage.get("mode", "")
	if not MODES.has(mode):
		out.append("stage %s: mode must be one of %s" % [stage_id, ", ".join(MODES)])
	var caps: Dictionary = stage.get("caps", {})
	for pool: String in ["player", "enemy", "targets"]:
		if int(caps.get(pool, 0)) < 1:
			out.append("stage %s: caps.%s must be 1 or more" % [stage_id, pool])
	if not SimStage.ENDS.has(stage.get("ends", "")):
		out.append("stage %s: ends must be one of %s" % [stage_id, ", ".join(SimStage.ENDS)])
	var timeline: Array = stage.get("timeline", [])
	if timeline.is_empty():
		out.append("stage %s: the timeline is empty" % stage_id)
	for entry: Dictionary in timeline:
		var who: String = "stage %s, t %s" % [stage_id, str(entry.get("t", "?"))]
		if not enemies.has(entry.get("spawn", "")):
			out.append("%s: no enemy %s" % [who, entry.get("spawn", "")])
		if not paths.has(entry.get("path", "")):
			out.append("%s: no path %s" % [who, entry.get("path", "")])
		var pattern: String = entry.get("pattern", "")
		if pattern != "" and not (patterns.get("patterns", {}) as Dictionary).has(pattern):
			out.append("%s: no pattern %s" % [who, pattern])
		if int(entry.get("t", -1)) < 0 or int(entry.get("count", 0)) < 1 or int(entry.get("gap", -1)) < 0:
			out.append("%s: t and gap must be 0 or more and count 1 or more" % who)
		if not _pair(entry.get("at")) or not _pair(entry.get("step")):
			out.append("%s: at and step must be pairs" % who)
	for id: String in enemies:
		var enemy: Dictionary = enemies[id]
		if int(enemy.get("hp", 0)) < 1 or int(enemy.get("ammo", -1)) < 0 or not _pair(enemy.get("hit")):
			out.append("enemy %s: hp must be 1 or more, ammo 0 or more, hit a pair" % id)
		if not LAYERS.has(enemy.get("layer", "")):
			out.append("enemy %s: layer must be one of %s" % [id, ", ".join(LAYERS)])
	for id: String in paths:
		out.append_array(SimPath.problems(id, paths[id]))
	out.append_array(SimPattern.problems(patterns))
	if not hulls.has(hull_id):
		out.append("no hull %s" % hull_id)
		return out
	var hull: Dictionary = hulls[hull_id]
	if int(hull.get("shields", -1)) < 0 or int(hull.get("invulnerable_ticks", -1)) < 0:
		out.append("hull %s: shields and invulnerable_ticks must be 0 or more" % hull_id)
	var forms: Array[String] = forms_of(hull_id)
	if forms.is_empty():
		out.append("hull %s: carries no gun, so nothing in the stage can be hurt" % hull_id)
	for form: String in (hull.get("guns", {}) as Dictionary):
		if not FORMS.has(form):
			out.append("hull %s: no form %s" % [hull_id, form])
	for form: String in forms:
		var role: Dictionary = (roles.get(form, {}) as Dictionary).get(mode, {})
		if float(role.get("speed", 0)) <= 0.0 or not _pair(role.get("hit")):
			out.append("form %s: needs a %s role with a speed above zero and a hit pair" % [form, mode])
		for gun_id: String in (hull["guns"][form] as Array):
			if not guns.has(gun_id):
				out.append("hull %s: no gun %s" % [hull_id, gun_id])
				continue
			var gun: Dictionary = guns[gun_id]
			if gun.get("form", "") != form:
				out.append("gun %s: belongs to %s, not %s" % [gun_id, gun.get("form", ""), form])
			var block: Dictionary = gun.get(mode, {})
			var bullets: Array = block.get("bullets", [])
			if int(block.get("every", 0)) < 1 or int(block.get("cap", 0)) < 1 or bullets.is_empty():
				out.append("gun %s: needs a %s block with every and cap of 1 or more and at least one bullet" % [gun_id, mode])
			for bullet: Dictionary in bullets:
				if not _pair(bullet.get("from")) or not _pair(bullet.get("velocity")) or not _pair(bullet.get("hit")) or int(bullet.get("damage", 0)) < 1:
					out.append("gun %s: a bullet needs from, velocity and hit pairs and damage of 1 or more" % gun_id)
	return out
