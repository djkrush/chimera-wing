class_name SimData
extends RefCounted
## Everything a simulation is built from, as plain dictionaries (the data files, already read by something
## outside the simulation), and every fault in them as a sentence. The formats are docs/designs/phase-d.md, and
## the gun's and the armor's docs/designs/phase-e.md section 5.

const FORMS: Array[String] = ["fighter", "guardian", "battloid"]
const MODES: Array[String] = ["top_down", "side_view"]
const LAYERS: Array[String] = ["air", "ground"]
const BULLET_FIELDS: Array[String] = ["from", "velocity", "damage", "hit", "scatter", "pierce", "life", "blast", "sway"]

var hulls: Dictionary = {}
var roles: Dictionary = {}
var guns: Dictionary = {}
var enemies: Dictionary = {}
var paths: Dictionary = {}
## The pattern file: { "kinds": {...}, "patterns": {...} }.
var patterns: Dictionary = {}
## The boss file: { "programs": {...}, "bosses": {...} }.
var bosses: Dictionary = {}
var stage: Dictionary = {}
var stage_id: String = ""


static func _pair(value: Variant) -> bool:
	return value is Array and (value as Array).size() == 2


## The stage's boss id; "" for a stage with none.
func boss_id() -> String:
	return stage.get("boss", "")


## The stage's boss as data; empty for a stage with none.
func boss_def() -> Dictionary:
	return (bosses.get("bosses", {}) as Dictionary).get(boss_id(), {})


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


## Every gun a hull lists for a form, first gun first.
func guns_of(hull_id: String, form: String) -> Array[String]:
	var out: Array[String] = []
	var carried: Dictionary = (hulls.get(hull_id, {}) as Dictionary).get("guns", {})
	for gun: Variant in (carried.get(form, []) as Array):
		out.append(String(gun))
	return out


## One gun for each form the hull has: the pick for that form if the hull lists it, otherwise the first gun.
func loadout(hull_id: String, picks: Dictionary = {}) -> Dictionary:
	var out: Dictionary = {}
	for form: String in forms_of(hull_id):
		var listed: Array[String] = guns_of(hull_id, form)
		var pick: String = picks.get(form, "")
		out[form] = pick if listed.has(pick) else listed[0]
	return out


## What is wrong with one bullet of a gun, as sentences.
static func bullet_problems(gun_id: String, bullet: Dictionary) -> PackedStringArray:
	var out: PackedStringArray = PackedStringArray()
	if not _pair(bullet.get("from")) or not _pair(bullet.get("velocity")) or not _pair(bullet.get("hit")) or int(bullet.get("damage", 0)) < 1:
		out.append("gun %s: a bullet needs from, velocity and hit pairs and damage of 1 or more" % gun_id)
	for key: String in bullet:
		if not BULLET_FIELDS.has(key):
			out.append("gun %s: a bullet has no field %s" % [gun_id, key])
	if int(bullet.get("life", 1)) < 1 or int(bullet.get("pierce", 1)) < 1:
		out.append("gun %s: life and pierce must be 1 or more" % gun_id)
	if bullet.has("scatter") and float(bullet["scatter"]) <= 0.0:
		out.append("gun %s: scatter is radians either side, above zero" % gun_id)
	if bullet.has("blast"):
		var blast: Variant = bullet["blast"]
		if not (blast is Dictionary) or float((blast as Dictionary).get("radius", 0)) <= 0.0 or int((blast as Dictionary).get("damage", 0)) < 1:
			out.append("gun %s: a blast needs a radius above zero and damage of 1 or more" % gun_id)
	if bullet.has("sway"):
		var sway: Variant = bullet["sway"]
		if not (sway is Array) or (sway as Array).size() != 3 or int((sway as Array)[1]) < 1:
			out.append("gun %s: sway is [pixels, ticks of one turn (1 or more), start of the turn]" % gun_id)
		elif _pair(bullet.get("velocity")) and float(bullet["velocity"][0]) == 0.0 and float(bullet["velocity"][1]) == 0.0:
			out.append("gun %s: a swaying bullet must move" % gun_id)
	return out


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
		if entry.has("bonus") and (not (entry["bonus"] is Dictionary) or int(entry["bonus"].get("points", 0)) < 1 or String(entry["bonus"].get("name", "")).contains(" ") or String(entry["bonus"].get("name", "")) == ""):
			out.append("%s: bonus needs a one-word name and points of 1 or more" % who)
		elif entry.has("bonus") and (entry["bonus"] as Dictionary).has("drop") and not SimPickup.KINDS.has(entry["bonus"]["drop"]):
			out.append("%s: a bonus can drop one of %s" % [who, ", ".join(SimPickup.KINDS)])
		if entry.has("launch"):
			var launch: Dictionary = entry["launch"]
			if not enemies.has(launch.get("spawn", "")) or not paths.has(launch.get("path", "")):
				out.append("%s: launch needs an enemy and a path that exist" % who)
			if launch.get("pattern", "") != "" and not (patterns.get("patterns", {}) as Dictionary).has(launch["pattern"]):
				out.append("%s: launch has no pattern %s" % [who, launch["pattern"]])
			if int(launch.get("count", 0)) < 1 or int(launch.get("every", 0)) < 1 or int(launch.get("limit", 0)) < 1 or int(launch.get("first", -1)) < 0:
				out.append("%s: launch needs count, every and limit of 1 or more and first of 0 or more" % who)
	for id: String in enemies:
		var enemy: Dictionary = enemies[id]
		if int(enemy.get("hp", 0)) < 1 or int(enemy.get("ammo", -1)) < 0 or not _pair(enemy.get("hit")):
			out.append("enemy %s: hp must be 1 or more, ammo 0 or more, hit a pair" % id)
		if not LAYERS.has(enemy.get("layer", "")):
			out.append("enemy %s: layer must be one of %s" % [id, ", ".join(LAYERS)])
	for id: String in paths:
		out.append_array(SimPath.problems(id, paths[id]))
	out.append_array(SimPattern.problems(patterns))
	out.append_array(SimBoss.problems(bosses, patterns.get("kinds", {})))
	var boss: String = boss_id()
	if boss != "" and boss_def().is_empty():
		out.append("stage %s: no boss %s" % [stage_id, boss])
	if (boss != "") != (stage.get("ends", "") == "boss_beaten"):
		out.append("stage %s: ends is boss_beaten exactly when the stage names a boss" % stage_id)
	for part_id: String in (boss_def().get("parts", {}) as Dictionary):
		var launch: Dictionary = (boss_def()["parts"][part_id] as Dictionary).get("launch", {})
		if not launch.is_empty() and (not enemies.has(launch.get("spawn", "")) or not paths.has(launch.get("path", "")) or int(launch.get("every", 0)) < 1 or int(launch.get("limit", 0)) < 1
				or (launch.get("pattern", "") != "" and not (patterns.get("patterns", {}) as Dictionary).has(launch["pattern"]))):
			out.append("boss %s, part %s: launch needs an enemy, a path and a pattern that exist, and every and limit of 1 or more" % [boss, part_id])
	if (boss_def().get("parts", {}) as Dictionary).size() >= maxi(1, int(caps.get("targets", 0))):
		out.append("stage %s: the boss's parts must leave room in the target pool" % stage_id)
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
				out.append_array(bullet_problems(gun_id, bullet))
	if hull.has("special"):
		var special: Dictionary = hull["special"]
		if special.get("kind", "") != "bomb" or int(special.get("uses", -1)) < 0 or int(special.get("damage", 0)) < 1 or int(special.get("safe_ticks", -1)) < 0 or int(special.get("wait_ticks", -1)) < 0:
			out.append("hull %s: the special is a bomb with damage of 1 or more, and uses, safe_ticks and wait_ticks of 0 or more" % hull_id)
	# The owner's rule (2026-12-04): nothing in a top-down stage that a form cannot shoot, so no ground enemies.
	var told: Dictionary = {}
	for entry: Dictionary in timeline:
		var type: String = entry.get("spawn", "")
		if mode == "top_down" and (enemies.get(type, {}) as Dictionary).get("layer", "") == "ground" and not told.has(type):
			told[type] = true
			out.append("stage %s: the ground enemy %s cannot be in a top-down stage" % [stage_id, type])
		# A machine on the ground rides the stage's scroll, and only such a machine does.
		var on_ground: bool = (enemies.get(type, {}) as Dictionary).get("layer", "") == "ground"
		var ground_path: bool = (paths.get(entry.get("path", ""), {}) as Dictionary).get("curve", "") == "ground"
		if mode == "side_view" and on_ground != ground_path and not told.has(type + "/path"):
			told[type + "/path"] = true
			out.append("stage %s: %s: a ground enemy flies a ground path, and nothing else does" % [stage_id, type])
		if ground_path and float(stage.get("scroll", 0)) <= 0.0 and not told.has("/scroll"):
			told["/scroll"] = true
			out.append("stage %s: a stage with ground enemies needs a scroll above zero" % stage_id)
	if stage.has("scroll") and (mode != "side_view" or float(stage["scroll"]) <= 0.0):
		out.append("stage %s: scroll belongs to a side-view stage and is above zero" % stage_id)
	return out
