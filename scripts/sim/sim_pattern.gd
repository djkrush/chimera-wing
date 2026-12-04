class_name SimPattern
extends RefCounted
## When a firing pattern fires, and how each enemy bullet kind flies.
##   aimed     at the moment of firing, toward where the ship is; then straight
##   straight  back down the field

const FLIGHTS: Array[String] = ["aimed", "straight"]


## The age at which a pattern first fires, drawn from its `first` range (both ends included).
static func first_fire(pattern: Dictionary, rng: SimRng) -> int:
	var first: Array = pattern.get("first", [0, 0])
	return rng.between(int(first[0]), int(first[1]))


## True on the ticks a target of this age fires.
static func due(pattern: Dictionary, first: int, age: int) -> bool:
	var every: int = int(pattern.get("every", 0))
	if first < 0 or age < first:
		return false
	if every <= 0:
		return age == first
	return (age - first) % every == 0


## A new bullet's velocity as [across, forward].
static func velocity(flight: String, speed: float, from_x: float, from_y: float, ship_x: float, ship_y: float) -> Array[float]:
	if flight == "aimed":
		var dx: float = ship_x - from_x
		var dy: float = ship_y - from_y
		var distance: float = sqrt(dx * dx + dy * dy)
		if distance > 0.001:
			return [dx / distance * speed, dy / distance * speed]
	return [0.0, -speed]


## What is wrong with the pattern file's data, as sentences.
static func problems(doc: Dictionary) -> PackedStringArray:
	var out: PackedStringArray = PackedStringArray()
	var kinds: Dictionary = doc.get("kinds", {})
	for id: String in kinds:
		var kind: Dictionary = kinds[id]
		if not FLIGHTS.has(kind.get("flight", "")):
			out.append("bullet kind %s: flight must be one of %s" % [id, ", ".join(FLIGHTS)])
		if not (kind.get("hit") is Array and (kind["hit"] as Array).size() == 2):
			out.append("bullet kind %s: hit must be a pair" % id)
	var patterns: Dictionary = doc.get("patterns", {})
	for id: String in patterns:
		var pattern: Dictionary = patterns[id]
		var first: Variant = pattern.get("first")
		if not (first is Array and (first as Array).size() == 2 and int((first as Array)[0]) <= int((first as Array)[1]) and int((first as Array)[0]) >= 0):
			out.append("pattern %s: first must be a range, low then high" % id)
		if int(pattern.get("every", -1)) < 0:
			out.append("pattern %s: every must be zero or more" % id)
		var bullets: Array = pattern.get("bullets", [])
		if bullets.is_empty():
			out.append("pattern %s: has no bullets" % id)
		for bullet: Dictionary in bullets:
			if not kinds.has(bullet.get("kind", "")):
				out.append("pattern %s: no bullet kind %s" % [id, bullet.get("kind", "")])
			if float(bullet.get("speed", 0)) <= 0.0:
				out.append("pattern %s: a bullet's speed must be above zero" % id)
	return out
