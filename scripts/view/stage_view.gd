class_name StageView
extends Node2D
## Draws the simulation's state after each tick. It reads state and events and never changes them. Shots, bursts
## and the backdrop have no art yet: they are plain blocks and dots drawn here until their phases make them.

const SCREEN: Vector2 = Vector2(256, 224)
const STARS: int = 40
## An explosion: its frames are held this many ticks each. Something this wide or wider (half its hit box, in
## pixels) or a boss's part blows up large. With no frames in the asset map it is a plain block, as before.
const BURST_TICKS: int = 12
const BURST_FRAME_TICKS: int = 3
const BURST_LARGE_FROM: float = 9.0
## A plane moving across at this many pixels a tick or more shows its banked picture. A shot's frames are each
## held SHOT_FRAME_TICKS; an item's ITEM_FRAME_TICKS.
const BANK_FROM: float = 0.45
const SHOT_FRAME_TICKS: int = 2
const ITEM_FRAME_TICKS: int = 12
const BANK_STEPS: int = 8
## 15-bit colors.
const SPACE: Color = Color8(0, 0, 16)
const STAR_DIM: Color = Color8(82, 90, 132)
const STAR_BRIGHT: Color = Color8(189, 197, 230)
const SHOT_CORE: Color = Color8(255, 255, 255)
## A shot's edge color by the form whose gun fired it: plain blocks until the shots have art.
const SHOT_EDGE: Dictionary = {"fighter": Color8(255, 214, 66), "guardian": Color8(66, 230, 189), "battloid": Color8(255, 132, 49)}
const BLAST_TICKS: int = 8
const BLAST: Color = Color8(255, 181, 66)
## A spark where a shot hurt something that lived; the special's flash and ring; the ticks a change of form takes
## to show. All plain blocks and squashes by code until the effects and the change have art.
const SPARK_TICKS: int = 5
const SPARK: Color = Color8(255, 255, 255)
const FLASH_TICKS: int = 16
const FLASH: Color = Color8(255, 255, 255)
const RING: Color = Color8(255, 214, 66)
const MORPH_TICKS: int = 12
const ENEMY_SHOT_CORE: Color = Color8(255, 239, 239)
## An enemy shot's edge color by its kind, so the two are told apart: aimed shots red, straight shots blue.
const ENEMY_SHOT_EDGE: Dictionary = {"aim": Color8(247, 58, 82), "straight": Color8(66, 148, 255)}
## The field shakes this many ticks, by up to this many pixels at the ship and less with distance, when a boss part
## or a plane worth this many points or more blows up.
const SHAKE_TICKS: int = 14
const SHAKE_MOST: int = 3
const SHAKE_REACH: float = 260.0
const SHAKE_POINTS: int = 300
## After a hit the ship blinks slowly, then fast for the last third of its safe time: [ticks shown and hidden].
const BLINK_SLOW: int = 6
const BLINK_FAST: int = 2
## The boss seen far below before it is fought (the stage's `sighting`): a small dark hull crossing the backdrop.
const FAR_HULL: Color = Color8(24, 33, 58)
const FAR_LIGHT: Color = Color8(82, 90, 132)
## The boss's hull sighted far below: its size and its darkening there.
const FAR_SCALE: float = 0.125
const FAR_TINT: Color = Color(0.45, 0.5, 0.7)
## A part that cannot be hurt yet is drawn darker.
const PART_SHUT: Color = Color(0.55, 0.55, 0.7)
## A charging gun's glow: where it sits from the ship's middle (the right-hand gun, ahead), its two colors, and
## the most it grows to.
const CHARGE_AT: Vector2 = Vector2(11, -6)
const CHARGE: Array[Color] = [Color8(255, 132, 49), Color8(248, 224, 96)]
const CHARGE_MOST: int = 3
## A boss's part that took a hit is drawn washed to white for this many ticks (the owner, 2026-12-05: "something
## simple like a flash").
const PART_HIT: Color = Color(4.0, 4.0, 4.0)
const PART_HIT_TICKS: int = 4
const PICKUP: Color = Color8(66, 230, 189)
const WRECK: Color = Color8(33, 24, 33)
const FIRE: Array[Color] = [Color8(255, 214, 66), Color8(247, 115, 33)]
## A boss with no art yet: a plain hull under its parts, each part a block the size of its hit box, darker while
## it is protected; a dull spark where a shot stopped on a protected part.
const BOSS_HULL: Color = Color8(41, 49, 74)
const BOSS_PART: Color = Color8(165, 173, 189)
const BOSS_SHUT: Color = Color8(82, 90, 132)
const BLOCKED: Color = Color8(132, 132, 132)
const BURST: Array[Color] = [Color8(255, 255, 255), Color8(255, 214, 66), Color8(247, 115, 33), Color8(165, 41, 16)]

var sim: Simulation = null
var _ship: Dictionary = {}
var _enemy: Dictionary = {}
var _stars: Array[Vector3] = []
var _bursts: Array[Vector3] = []
## The explosion's frames by size ("small", "large"), and each showing explosion's size, in step with _bursts.
var _burst_frames: Dictionary = {}
var _burst_sizes: Array[String] = []
var _seen_size: Dictionary = {}
## Blasts still showing, each [x, y, radius, ticks left].
var _blasts: Array = []
## Sparks still showing, each (x, y, ticks left).
var _sparks: Array[Vector3] = []
## Dull sparks still showing, where a shot stopped on a protected part.
var _dull: Array[Vector3] = []
var _flash: int = 0
## The change of form being shown: ticks left, and the form it started from.
## The in-between frames of each change that has them, by "<from>><to>".
var _change: Dictionary = {}
var _morph: int = 0
var shake_on: bool = true
var _shake: int = 0
var _shake_size: int = 0
## Pictures from the asset map's effects: each gun's shot and each enemy shot kind (frames), the bomb, the items.
## A thing with no picture is drawn as a plain block, as before any art.
var _shot: Dictionary = {}
var _enemy_shot: Dictionary = {}
var _bomb: Array[Texture2D] = []
var _item: Dictionary = {}
## Each enemy's banked pictures ({"left", "right"}), and which way each plane on the field is moving across (-1, 0, 1).
var _enemy_bank: Dictionary = {}
var _moving: Dictionary = {}
## The boss's hull and its parts' pictures by look ({"whole", "wreck"}); none for a boss drawn as plain blocks.
var _boss_hull: Texture2D = null
var _boss_parts: Dictionary = {}
## A flown hull's engine flames, a group for each size of nozzle: { "frames": the pictures, "ticks": the ticks a
## frame is held, "at": each nozzle's mouth in the hull picture's pixels } (the asset map's boss `engines`). A flame
## stands on its nozzle and points astern, up the picture.
var _engines: Array[Dictionary] = []
var _safe_ticks: int = 1
## How far the stars have run, in ticks of flying up the field; and each form's frames of coming about.
var _scroll: float = 0.0
var _flip: Dictionary = {}
var _morph_from: String = ""
var _form: String = ""
## gun id -> its form's shot color.
var _shot_edge: Dictionary = {}
var _seen: Dictionary = {}
var _tilt: int = 0
var _last_gone: Vector2 = Vector2.ZERO


func setup(p_sim: Simulation, map: Dictionary, looks: SimRng) -> void:
	sim = p_sim
	var mode: String = sim.data.stage.get("mode", "")
	for form: String in sim.ship.forms:
		var pictures: Dictionary = AssetMap.ship(map, sim.ship.hull, form, mode)
		_ship[form] = {"level": _texture(pictures.get("level", "")), "left": _textures(pictures.get("bank_left", [])),
				"right": _textures(pictures.get("bank_right", []))}
		_flip[form] = _textures(pictures.get("flip", []))
		var change: Dictionary = pictures.get("change_to", {})
		for to: String in change:
			_change[form + ">" + to] = _textures(change[to])
	_change = with_reverses(_change)
	for entry: Dictionary in (sim.data.stage.get("timeline", []) as Array):
		var type: String = entry.get("spawn", "")
		for kind: String in [type, String((entry.get("launch", {}) as Dictionary).get("spawn", type))]:
			if not _enemy.has(kind):
				_enemy[kind] = _textures(AssetMap.enemy(map, kind, mode))
				var bank: Dictionary = AssetMap.enemy_bank(map, kind, mode)
				if not bank.is_empty():
					_enemy_bank[kind] = {"left": _texture(bank.get("left", "")), "right": _texture(bank.get("right", ""))}
	var boss_art: Dictionary = AssetMap.boss(map, sim.boss_id)
	_boss_hull = _texture(boss_art.get("hull", ""))
	for group: Dictionary in (boss_art.get("engines", []) as Array):
		var frames: Array[Texture2D] = []
		for path: String in (group.get("frames", []) as Array):
			frames.append(_texture(path))
		var mouths: Array[Vector2] = []
		for at: Array in (group.get("at", []) as Array):
			mouths.append(Vector2(float(at[0]), float(at[1])))
		if not frames.is_empty():
			_engines.append({"frames": frames, "ticks": maxi(1, int(group.get("ticks", 1))), "at": mouths})
	for look: String in (boss_art.get("parts", {}) as Dictionary):
		_boss_parts[look] = {"whole": _texture(boss_art["parts"][look]["whole"]), "wreck": _texture(boss_art["parts"][look]["wreck"])}
	var effect: Dictionary = map.get("effect", {})
	for gun: String in sim.data.guns:
		_shot[gun] = _textures(effect.get("shot_" + gun, []))
	for kind: String in (sim.data.patterns.get("kinds", {}) as Dictionary):
		_enemy_shot[kind] = _textures(effect.get("enemy_shot_" + kind, []))
	_bomb = _textures(effect.get("bomb", []))
	for kind: String in SimPickup.KINDS:
		_item[kind] = _textures(effect.get("item_" + kind, []))
	for size: String in ["small", "large"]:
		_burst_frames[size] = _textures((map.get("effect", {}) as Dictionary).get("explosion_" + size, []))
	_safe_ticks = maxi(1, int((sim.data.hulls.get(sim.ship.hull, {}) as Dictionary).get("invulnerable_ticks", 1)))
	for gun: String in sim.data.guns:
		_shot_edge[gun] = SHOT_EDGE.get((sim.data.guns[gun] as Dictionary).get("form", ""), SHOT_EDGE["fighter"])
	for i: int in STARS:
		_stars.append(Vector3(looks.below(256), looks.below(224), 1 + looks.below(3)))


static func _texture(path: String) -> Texture2D:
	return load("res://" + path) as Texture2D if path != "" else null


static func _textures(paths: Array) -> Array[Texture2D]:
	var out: Array[Texture2D] = []
	for path: String in paths:
		out.append(_texture(path))
	return out


## Where a play-space point lands on screen: across is x, forward runs up the screen.
static func project(across: float, forward: float) -> Vector2:
	return Vector2(roundi(across), roundi(SCREEN.y - forward))


## Whether the ship is drawn on this tick with `left` ticks of its safe time to go, of `whole`: it blinks slowly
## for the first two thirds and fast for the last, so the time can be seen running out.
static func blink_shows(left: int, whole: int, tick: int) -> bool:
	if left <= 0:
		return true
	var pace: int = BLINK_FAST if left * 3 <= whole else BLINK_SLOW
	return (tick / pace) % 2 == 0


## How many pixels the field shakes for a blast this far from the ship: the most beside it, none past the reach.
static func shake_size(distance: float) -> int:
	return roundi(SHAKE_MOST * clampf(1.0 - distance / SHAKE_REACH, 0.0, 1.0))


## Where the boss seen far below is on screen `since` ticks into a sighting of `ticks`: it crosses left to right.
static func sighting_x(since: int, ticks: int) -> int:
	return -40 + (int(SCREEN.x) + 80) * since / maxi(1, ticks)


## Which of the frames of coming about shows with `left` ticks of `whole` to go. The frames run from facing up
## the field to facing down it; a ship turning back to face up the field (`facing` -1 as it starts) plays them backward.
static func flip_frame(left: int, whole: int, frames: int, facing: int) -> int:
	var at: int = clampi((whole - left) * frames / maxi(1, whole), 0, frames - 1)
	return at if facing > 0 else frames - 1 - at


## The frames between forms with each change's way back added: the same frames in reverse (the owner,
## 2026-12-05: going back through the forms "should simply play the former animation in reverse"). A way back that
## has frames of its own keeps them.
static func with_reverses(changes: Dictionary) -> Dictionary:
	var out: Dictionary = changes.duplicate()
	for key: String in changes:
		var back: String = key.get_slice(">", 1) + ">" + key.get_slice(">", 0)
		if not out.has(back):
			var frames: Array = (changes[key] as Array).duplicate()
			frames.reverse()
			out[back] = frames
	return out


## Whether a boss's part hit on `hurt_at` still shows its flash on `tick`.
static func part_flashes(tick: int, hurt_at: int) -> bool:
	return hurt_at >= 0 and tick - hurt_at < PART_HIT_TICKS


## Which frame of an engine's flame shows on `tick`, each held `ticks`.
static func engine_frame(tick: int, ticks: int, frames: int) -> int:
	return (tick / maxi(1, ticks)) % maxi(1, frames)


## Where a flame's picture goes, from the hull picture's corner, so that its foot stands on the nozzle's mouth.
static func engine_corner(mouth: Vector2, size: Vector2) -> Vector2:
	return Vector2(mouth.x - floorf(size.x / 2.0), mouth.y - size.y + 1.0)


## How large a charging gun's glow is with `charge` of `full` ticks charged: 0 at first, CHARGE_MOST when full.
static func charge_size(charge: int, full: int) -> int:
	return clampi(charge * (CHARGE_MOST + 1) / maxi(1, full), 0, CHARGE_MOST)


## How fast the stars run, as a share of their speed: 1 flying up the field, -1 flying back down it, and through
## nothing in between while the ship comes about.
static func star_pace(facing: int, turn: int, whole: int) -> float:
	return float(facing) if turn <= 0 else float(facing) * (2.0 * float(turn) / float(maxi(1, whole)) - 1.0)


## Which way a plane is moving across from how far it moved this tick: -1 left, 1 right, 0 when it is slower than
## BANK_FROM pixels a tick. A plane banks while it moves across.
static func moving_across(moved: float) -> int:
	return 0 if absf(moved) < BANK_FROM else (1 if moved > 0.0 else -1)


## How many ticks an explosion of a size shows: its frames' worth, or the plain block's when it has none.
func burst_ticks(size: String) -> int:
	var frames: int = (_burst_frames.get(size, []) as Array).size()
	return frames * BURST_FRAME_TICKS if frames > 0 else BURST_TICKS


## Which of an explosion's frames shows with `left` ticks to go.
static func burst_frame(left: int, frames: int) -> int:
	return clampi(frames - 1 - (left - 1) / BURST_FRAME_TICKS, 0, frames - 1)


## Called by the runner after each tick with the tick's new event lines.
func after_tick(new_lines: PackedStringArray = PackedStringArray()) -> void:
	_scroll += star_pace(sim.ship.facing, sim.ship.turn, sim.ship.turn_whole)
	_shake = maxi(_shake - 1, 0)
	for line: String in new_lines:
		var parts: PackedStringArray = line.split(" ")
		var big: bool = parts[1] == "boss_part" or parts[1] == "boss_end"
		if parts[1] == "kill" and int((sim.data.enemies.get(parts[2], {}) as Dictionary).get("points", 0)) >= SHAKE_POINTS:
			big = true
		if big:
			var at: Vector2 = _last_gone if parts[1] == "kill" else project(sim.boss.x, sim.boss.y) if sim.boss != null else Vector2.ZERO
			_shake = SHAKE_TICKS
			_shake_size = shake_size(at.distance_to(project(sim.ship.x, sim.ship.y)))
	var now: Dictionary = {}
	for target: SimTarget in sim.targets.items:
		now[target.get_instance_id()] = project(target.x, target.y)
		if _seen.has(target.get_instance_id()):
			_moving[target.get_instance_id()] = moving_across((now[target.get_instance_id()] as Vector2).x - (_seen[target.get_instance_id()] as Vector2).x)
		_seen_size[target.get_instance_id()] = "large" if target.hw >= BURST_LARGE_FROM or target.part != "" else "small"
	for id: int in _seen:
		var at: Vector2 = _seen[id]
		if not now.has(id) and Rect2(Vector2.ZERO, SCREEN).has_point(at):
			_bursts.append(Vector3(at.x, at.y, burst_ticks(_seen_size.get(id, "small"))))
			_burst_sizes.append(_seen_size.get(id, "small"))
			_last_gone = at
	_seen = now
	var live: Array[Vector3] = []
	var live_sizes: Array[String] = []
	for i: int in _bursts.size():
		var burst: Vector3 = _bursts[i]
		if burst.z > 1:
			live.append(Vector3(burst.x, burst.y, burst.z - 1))
			live_sizes.append(_burst_sizes[i])
	_bursts = live
	_burst_sizes = live_sizes
	for id: int in _seen_size.keys():
		if not now.has(id):
			_seen_size.erase(id)
			_moving.erase(id)
	var showing: Array = []
	for blast: Array in _blasts:
		if blast[3] > 1:
			showing.append([blast[0], blast[1], blast[2], blast[3] - 1])
	for blast: Array in sim.blasts:
		var at: Vector2 = project(blast[0], blast[1])
		showing.append([at.x, at.y, roundi(blast[2]), BLAST_TICKS])
	_blasts = showing
	var sparks: Array[Vector3] = []
	for spark: Vector3 in _sparks:
		if spark.z > 1:
			sparks.append(Vector3(spark.x, spark.y, spark.z - 1))
	for hit: Array in sim.struck:
		var at: Vector2 = project(hit[0], hit[1])
		sparks.append(Vector3(at.x, at.y, SPARK_TICKS))
	_sparks = sparks
	var dull: Array[Vector3] = []
	for spark: Vector3 in _dull:
		if spark.z > 1:
			dull.append(Vector3(spark.x, spark.y, spark.z - 1))
	for hit: Array in sim.blocked:
		var at: Vector2 = project(hit[0], hit[1])
		dull.append(Vector3(at.x, at.y, SPARK_TICKS))
	_dull = dull
	_flash = maxi(_flash - 1, 0)
	if _special_now():
		_flash = FLASH_TICKS
	_morph = maxi(_morph - 1, 0)
	if _form != "" and sim.ship.form != _form:
		_morph_from = _form
		_morph = MORPH_TICKS
	_form = sim.ship.form
	_tilt = move_toward(_tilt, sim.ship.moved_across * BANK_STEPS, 1) as int
	queue_redraw()


## True when the special went off on the simulation's present tick.
func _special_now() -> bool:
	var head: String = "%d special " % sim.tick
	for i: int in range(sim.events.lines.size() - 1, -1, -1):
		var line: String = sim.events.lines[i]
		if line.begins_with(head):
			return true
		if not line.begins_with("%d " % sim.tick):
			return false
	return false


## For a change that has no in-between frames: how wide the ship is drawn, as a share of its width, and of which
## form. The old picture closes to a line, then the new one opens.
static func morph_step(left: int, from: String, to: String) -> Array:
	var half: int = MORPH_TICKS / 2
	if left > half:
		return [from, float(left - half) / half]
	return [to, 1.0 - float(left) / half]


## Which in-between frame shows with `left` ticks of the change to go: each frame is held the same number of ticks.
static func morph_frame(left: int, frames: int) -> int:
	return clampi((MORPH_TICKS - left) * frames / MORPH_TICKS, 0, frames - 1)


func _draw() -> void:
	draw_set_transform(Vector2.ZERO)
	draw_rect(Rect2(-8, -8, SCREEN.x + 16, SCREEN.y + 16), SPACE)
	if sim == null:
		return
	var shift: Vector2 = Vector2.ZERO
	if shake_on and _shake > 0 and _shake_size > 0:
		# The shake dies away, and its direction is fixed by the tick: nothing random, so a capture is the same twice.
		var size: int = maxi(1, _shake_size * _shake / SHAKE_TICKS)
		shift = Vector2(size if (sim.tick / 2) % 2 == 0 else -size, size if (sim.tick / 3) % 2 == 0 else -size)
		draw_set_transform(shift)
	for star: Vector3 in _stars:
		var y: int = posmod(int(star.y) + int(_scroll * star.z / 2.0), int(SCREEN.y))
		draw_rect(Rect2(star.x, y, 1, 1), STAR_BRIGHT if star.z > 2 else STAR_DIM)
	var sighting: Dictionary = sim.data.stage.get("sighting", {})
	var since: int = sim.tick - int(sighting.get("from", 0))
	if not sighting.is_empty() and sim.boss_id != "" and since >= 0 and since < int(sighting.get("ticks", 0)):
		var far_x: int = sighting_x(since, int(sighting["ticks"]))
		if _boss_hull != null:
			# The real hull, small and far below, bow to the right.
			draw_set_transform(shift + Vector2(far_x, 153), -PI / 2.0, Vector2(FAR_SCALE, FAR_SCALE))
			draw_texture(_boss_hull, -_boss_hull.get_size() / 2.0, FAR_TINT)
			draw_set_transform(shift)
			far_x = -1000
		draw_rect(Rect2(far_x - 16, 150, 32, 6), FAR_HULL)
		draw_rect(Rect2(far_x + 16, 151, 5, 4), FAR_HULL)
		draw_rect(Rect2(far_x - 6, 148, 8, 2), FAR_HULL)
		draw_rect(Rect2(far_x - 9, 152, 1, 1), FAR_LIGHT)
		draw_rect(Rect2(far_x + 7, 152, 1, 1), FAR_LIGHT)
	if sim.boss != null and not sim.boss.done and sim.boss.flown() and _boss_hull != null:
		# A hull flown over: its picture under the ship, running down the field and, on every second pass, back up it.
		var corner: Vector2 = project(sim.boss.x, sim.boss.y) - Vector2(Vector2i(_boss_hull.get_size() / 2.0))
		draw_texture(_boss_hull, corner)
		for group: Dictionary in _engines:
			var frames: Array[Texture2D] = group["frames"]
			var flame: Texture2D = frames[engine_frame(sim.tick, int(group["ticks"]), frames.size())]
			for mouth: Vector2 in (group["at"] as Array[Vector2]):
				draw_texture(flame, corner + engine_corner(mouth, flame.get_size()))
		for part: SimTarget in sim.boss.parts:
			var look: Dictionary = _boss_parts.get(part.part.get_slice("_", 0), {})
			var at: Vector2 = project(part.x, part.y)
			if look.is_empty():
				continue
			if part.alive:
				var picture: Texture2D = look["whole"] as Texture2D
				var shut: bool = part.protected and at.y > 0.0 and at.y < SCREEN.y
				var tint: Color = PART_HIT if part_flashes(sim.tick, part.hurt_at) else (PART_SHUT if shut else Color.WHITE)
				draw_texture(picture, at - Vector2(Vector2i(picture.get_size() / 2.0)), tint)
				continue
			# A destroyed part stays on the hull as a burning wreck.
			_sprite(look["wreck"] as Texture2D, at, false)
			draw_rect(Rect2(at.x - 3 + (sim.tick / 5) % 3, at.y - 3, 4, 4), FIRE[(sim.tick / 4) % 2])
			draw_rect(Rect2(at.x + 1 - (sim.tick / 7) % 3, at.y + 1, 3, 3), FIRE[(sim.tick / 6) % 2])
	elif sim.boss != null and not sim.boss.done:
		# A boss with no art: a long plain hull, bow down the screen, running off the top; its parts sit on it.
		var middle: Vector2 = project(sim.boss.x, sim.boss.y)
		draw_rect(Rect2(middle.x - 48, middle.y - 240, 96, 262), BOSS_HULL)
		draw_colored_polygon(PackedVector2Array([Vector2(middle.x - 48, middle.y + 22), Vector2(middle.x + 48, middle.y + 22),
				Vector2(middle.x + 14, middle.y + 50), Vector2(middle.x - 14, middle.y + 50)]), BOSS_HULL)
		draw_rect(Rect2(middle.x - 3, middle.y - 240, 6, 250), BOSS_SHUT)
		for part: SimTarget in sim.boss.parts:
			if not part.alive:
				# A destroyed part stays on the hull as a burning wreck.
				var at: Vector2 = project(part.x, part.y)
				var half: Vector2 = Vector2(roundi(part.hw), roundi(part.hh))
				draw_rect(Rect2(at - half, half * 2), WRECK)
				draw_rect(Rect2(at.x - 3 + (sim.tick / 5) % 3, at.y - 3, 4, 4), FIRE[(sim.tick / 4) % 2])
				draw_rect(Rect2(at.x + 1 - (sim.tick / 7) % 3, at.y + 1, 3, 3), FIRE[(sim.tick / 6) % 2])
	for target: SimTarget in sim.targets.items:
		if target.part != "" and not _boss_parts.is_empty():
			continue
		if target.part != "":
			var at: Vector2 = project(target.x, target.y)
			var half: Vector2 = Vector2(roundi(target.hw), roundi(target.hh))
			draw_rect(Rect2(at - half, half * 2), BOSS_SHUT if target.protected else BOSS_PART)
			draw_rect(Rect2(at - half, half * 2), SHOT_CORE if not target.protected else BOSS_PART, false)
			continue
		var frames: Array[Texture2D] = _enemy.get(target.type, [] as Array[Texture2D])
		var way: int = _moving.get(target.get_instance_id(), 0)
		var banked: Texture2D = (_enemy_bank.get(target.type, {}) as Dictionary).get("left" if way < 0 else "right") as Texture2D if way != 0 else null
		if banked != null:
			_sprite(banked, project(target.x, target.y), true)
		elif not frames.is_empty():
			_sprite(frames[(sim.tick / 4) % frames.size()], project(target.x, target.y), true)
	for pickup: SimPickup in sim.pickups:
		var pictures: Array[Texture2D] = _item.get(pickup.kind, [] as Array[Texture2D])
		if not pictures.is_empty():
			_sprite(pictures[(sim.tick / ITEM_FRAME_TICKS) % pictures.size()], project(pickup.x, pickup.y), false)
			continue
		# A plain mark until the item has art: the shield's color, blinking, with a white middle.
		var at: Vector2 = project(pickup.x, pickup.y)
		draw_rect(Rect2(at.x - 5, at.y - 5, 10, 10), PICKUP if (sim.tick / 6) % 2 == 0 else SHOT_CORE, false)
		draw_rect(Rect2(at.x - 3, at.y - 3, 6, 6), PICKUP)
		draw_rect(Rect2(at.x - 1, at.y - 1, 2, 2), SHOT_CORE)
	for bullet: SimBullet in sim.player_bullets.items:
		var at: Vector2 = project(bullet.x, bullet.y)
		var shot: Array[Texture2D] = _shot.get(bullet.gun, [] as Array[Texture2D])
		if not shot.is_empty():
			_sprite(shot[(bullet.age / SHOT_FRAME_TICKS) % shot.size()], at, false)
			continue
		var half: Vector2 = Vector2(maxi(1, roundi(bullet.hw)), maxi(1, roundi(bullet.hh)))
		draw_rect(Rect2(at - half, half * 2), _shot_edge.get(bullet.gun, SHOT_EDGE["fighter"]))
		draw_rect(Rect2(at.x - half.x, at.y - half.y + 1, half.x * 2, maxi(1, int(half.y))), SHOT_CORE)
	for bullet: SimBullet in sim.enemy_bullets.items:
		var at: Vector2 = project(bullet.x, bullet.y)
		var shot: Array[Texture2D] = _enemy_shot.get(bullet.kind, [] as Array[Texture2D])
		if not shot.is_empty():
			_sprite(shot[(bullet.age / (SHOT_FRAME_TICKS * 2)) % shot.size()], at, true)
			continue
		draw_rect(Rect2(at.x - 2, at.y - 2, 4, 4), ENEMY_SHOT_EDGE.get(bullet.kind, ENEMY_SHOT_EDGE["aim"]))
		draw_rect(Rect2(at.x - 1, at.y - 1, 2, 2), ENEMY_SHOT_CORE)
	for i: int in _bursts.size():
		var burst: Vector3 = _bursts[i]
		var frames: Array[Texture2D] = _burst_frames.get(_burst_sizes[i], [] as Array[Texture2D])
		if not frames.is_empty():
			_sprite(frames[burst_frame(int(burst.z), frames.size())], Vector2(burst.x, burst.y), false)
			continue
		var age: int = BURST_TICKS - int(burst.z)
		var half: int = 2 + age
		draw_rect(Rect2(burst.x - half, burst.y - half, half * 2, half * 2), BURST[mini(age / 3, BURST.size() - 1)], age < 6)
	for blast: Array in _blasts:
		var reach: int = int(blast[2]) * (BLAST_TICKS + 1 - int(blast[3])) / BLAST_TICKS
		draw_rect(Rect2(blast[0] - reach, blast[1] - reach, reach * 2, reach * 2), BLAST, false)
	for spark: Vector3 in _dull:
		draw_rect(Rect2(spark.x - 1, spark.y - 1, 3, 3), BLOCKED)
	for spark: Vector3 in _sparks:
		var size: int = 1 + int(spark.z) / 2
		draw_rect(Rect2(spark.x - size, spark.y - size, size * 2, size * 2), SPARK, spark.z > 2)
	if sim.ship.alive and blink_shows(sim.ship.invulnerable, _safe_ticks, sim.tick):
		var between: Array[Texture2D] = _change.get(_morph_from + ">" + sim.ship.form, [] as Array[Texture2D])
		var about: Array[Texture2D] = _flip.get(sim.ship.form, [] as Array[Texture2D])
		# Flying back down the field it faces down the screen: its pictures are drawn the other way up.
		var back: bool = sim.ship.facing < 0
		if sim.ship.turn > 0 and not about.is_empty():
			_sprite(about[flip_frame(sim.ship.turn, sim.ship.turn_whole, about.size(), sim.ship.facing)], project(sim.ship.x, sim.ship.y), false)
		elif sim.ship.turn > 0:
			_sprite(_ship_picture(), project(sim.ship.x, sim.ship.y), back != (sim.ship.turn * 2 < sim.ship.turn_whole))
		elif _morph > 0 and not between.is_empty():
			_sprite(between[morph_frame(_morph, between.size())], project(sim.ship.x, sim.ship.y), back)
		elif _morph > 0:
			var step: Array = morph_step(_morph, _morph_from, sim.ship.form)
			_sprite((_ship.get(step[0], {}) as Dictionary).get("level") as Texture2D, project(sim.ship.x, sim.ship.y), back, step[1])
		else:
			_sprite(_ship_picture(), project(sim.ship.x, sim.ship.y), back)
	if sim.ship.alive and sim.ship.charge > 0 and sim.ship.charge_full > 0:
		# The gun charging: a glow at the right-hand gun that grows and brightens until it fires.
		var glow: Vector2 = project(sim.ship.x, sim.ship.y) + Vector2(CHARGE_AT.x, CHARGE_AT.y * sim.ship.facing)
		var size: int = charge_size(sim.ship.charge, sim.ship.charge_full)
		draw_rect(Rect2(glow.x - size, glow.y - size, size * 2 + 1, size * 2 + 1), CHARGE[(sim.tick / 2) % 2])
		draw_rect(Rect2(glow.x - size + 1, glow.y - size + 1, maxi(1, size * 2 - 1), maxi(1, size * 2 - 1)), SHOT_CORE)
	draw_set_transform(Vector2.ZERO)
	if _flash > 0 and not _bomb.is_empty():
		_sprite(_bomb[clampi((FLASH_TICKS - _flash) * _bomb.size() / FLASH_TICKS, 0, _bomb.size() - 1)], project(sim.ship.x, sim.ship.y), false)
	elif _flash > FLASH_TICKS - 3:
		draw_rect(Rect2(Vector2.ZERO, SCREEN), FLASH)
	elif _flash > 0:
		var reach: int = (FLASH_TICKS - _flash) * 20
		var middle: Vector2 = project(sim.ship.x, sim.ship.y)
		draw_rect(Rect2(middle.x - reach, middle.y - reach, reach * 2, reach * 2), RING, false, 3.0)


func _ship_picture() -> Texture2D:
	var pictures: Dictionary = _ship.get(sim.ship.form, {})
	var steps: int = absi(_tilt)
	var side: Array[Texture2D] = pictures.get("left" if _tilt < 0 else "right", [] as Array[Texture2D])
	if steps >= 3 and not side.is_empty():
		return side[mini(1 if steps >= 6 else 0, side.size() - 1)]
	return pictures.get("level") as Texture2D


## `wide` is the share of its width it is drawn at (a change of form squashes it).
func _sprite(picture: Texture2D, at: Vector2, facing_down: bool, wide: float = 1.0) -> void:
	if picture == null:
		return
	var size: Vector2 = picture.get_size()
	var width: int = maxi(1, roundi(size.x * wide))
	var corner: Vector2 = at - Vector2(width / 2, int(size.y) / 2)
	draw_texture_rect(picture, Rect2(corner, Vector2(width, -size.y if facing_down else size.y)), false)
