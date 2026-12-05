class_name SimPattern
extends RefCounted
## When a firing pattern fires, and how each enemy bullet kind flies.
##   aimed     at the moment of firing, toward where the ship is; then straight
##   straight  back down the field
## A pattern's bullet may be turned off that line (`turn`, radians) and start to one side of the target (`side`,
## pixels across), which writes a fan and a curtain.

##   rise      straight up the screen (flak from the ground, in side view)
const FLIGHTS: Array[String] = ["aimed", "straight", "rise"]


## The age at which a pattern first fires, drawn from its `first` range (both ends included).
static func first_fire(pattern: Dictionary, rng: SimRng) -> int:
	var first: Array = pattern.get("first", [0, 0])
	return rng.between(int(first[0]), int(first[1]))


## True on the ticks a target of this age fires: at `first`, then every `every` ticks (never again when that is 0).
## With `burst` [count, gap] each of those firings is `count` volleys, `gap` ticks apart.
static func due(pattern: Dictionary, first: int, age: int) -> bool:
	var every: int = int(pattern.get("every", 0))
	if first < 0 or age < first:
		return false
	var since: int = age - first if every <= 0 else (age - first) % every
	var burst: Array = pattern.get("burst", [1, 1])
	var gap: int = maxi(1, int(burst[1]))
	return since % gap == 0 and since / gap < int(burst[0])


## The bullets a target of this age fires: `bullets`, or with `volleys` each firing takes the next list in turn.
static func volley(pattern: Dictionary, first: int, age: int) -> Array:
	if not pattern.has("volleys"):
		return pattern.get("bullets", [])
	var volleys: Array = pattern["volleys"]
	var every: int = int(pattern.get("every", 0))
	var firing: int = (age - first) / every if every > 0 else 0
	return volleys[firing % volleys.size()]


## A velocity turned by `turn` radians, toward larger across for a shot flying down the field.
static func turned(velocity: Array[float], turn: float) -> Array[float]:
	if turn == 0.0:
		return velocity
	var c: float = cos(turn)
	var s: float = sin(turn)
	return [velocity[0] * c - velocity[1] * s, velocity[0] * s + velocity[1] * c]


## A new bullet's velocity as [across, forward].
static func velocity(flight: String, speed: float, from_x: float, from_y: float, ship_x: float, ship_y: float) -> Array[float]:
	if flight == "aimed":
		var dx: float = ship_x - from_x
		var dy: float = ship_y - from_y
		var distance: float = sqrt(dx * dx + dy * dy)
		if distance > 0.001:
			return [dx / distance * speed, dy / distance * speed]
	if flight == "rise":
		return [0.0, speed]
	return [0.0, -speed]


## The same in a mode's own space: on the `x` axis (side view) a straight shot flies back along forward.
static func velocity_along(axis: int, flight: String, speed: float, from_x: float, from_y: float, ship_x: float, ship_y: float) -> Array[float]:
	if axis == 0 and flight == "straight":
		return [-speed, 0.0]
	return velocity(flight, speed, from_x, from_y, ship_x, ship_y)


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
		var lists: Array = pattern.get("volleys", [pattern.get("bullets", [])])
		if lists.is_empty() or pattern.has("volleys") == pattern.has("bullets"):
			out.append("pattern %s: needs bullets, or volleys, and not both" % id)
		if pattern.has("burst"):
			var burst: Variant = pattern["burst"]
			if not (burst is Array and (burst as Array).size() == 2 and int((burst as Array)[0]) >= 1 and int((burst as Array)[1]) >= 1):
				out.append("pattern %s: burst is [count, gap], each 1 or more" % id)
			elif int(pattern.get("every", 0)) > 0 and int((burst as Array)[0]) * int((burst as Array)[1]) > int(pattern["every"]):
				out.append("pattern %s: a burst must end before the next begins" % id)
		for bullets: Variant in lists:
			if not (bullets is Array) or (bullets as Array).is_empty():
				out.append("pattern %s: has no bullets" % id)
				continue
			for bullet: Dictionary in (bullets as Array):
				if not kinds.has(bullet.get("kind", "")):
					out.append("pattern %s: no bullet kind %s" % [id, bullet.get("kind", "")])
				if float(bullet.get("speed", 0)) <= 0.0:
					out.append("pattern %s: a bullet's speed must be above zero" % id)
	return out
