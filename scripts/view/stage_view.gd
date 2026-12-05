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
## The special's flash and ring; the ticks a change of form takes to show.
const FLASH_TICKS: int = 16
const FLASH: Color = Color8(255, 255, 255)
const RING: Color = Color8(255, 214, 66)
const MORPH_TICKS: int = 12
const ENEMY_SHOT_CORE: Color = Color8(255, 239, 239)
## An enemy shot's edge color by its kind, so the two are told apart: aimed shots red, straight shots blue.
const ENEMY_SHOT_EDGE: Dictionary = {"aim": Color8(247, 58, 82), "straight": Color8(66, 148, 255), "flak": Color8(255, 181, 66)}
## Side view, until its backdrop is approved: three bands of sky, far hills, the ground and its marks. The ground
## line is where the simulation's is.
const SKY: Array[Color] = [Color8(33, 58, 132), Color8(58, 99, 173), Color8(107, 148, 206)]
const SKY_BANDS: Array[int] = [0, 70, 130]
const HILL: Color = Color8(49, 74, 99)
const GROUND: Color = Color8(74, 66, 49)
const GROUND_MARK: Color = Color8(107, 99, 74)
const GROUND_TOP: Color = Color8(132, 123, 90)
## An enemy with no picture yet is a plain block the size of its hit box: a machine on the ground, or one in the air.
const BLOCK_GROUND: Color = Color8(165, 132, 82)
const BLOCK_AIR: Color = Color8(189, 99, 115)
## A fortress's part that is destroyed sinks into its rubble over this many ticks.
const TOPPLE_TICKS: int = 36
## The field shakes this many ticks, by up to this many pixels at the ship and less with distance, when a boss part
## or a plane worth this many points or more blows up.
const SHAKE_TICKS: int = 14
const SHAKE_MOST: int = 3
const SHAKE_REACH: float = 260.0
const SHAKE_POINTS: int = 300
## After a hit the ship blinks slowly, then fast for the last third of its safe time: [ticks shown and hidden].
const BLINK_SLOW: int = 6
const BLINK_FAST: int = 2
## The boss seen far below before it is fought (the stage's `sighting`): a small dark hull running up the backdrop.
const FAR_HULL: Color = Color8(24, 33, 58)
const FAR_LIGHT: Color = Color8(82, 90, 132)
## The boss's hull sighted far below: its size and its darkening there.
const FAR_SCALE: float = 0.125
const FAR_X: int = 128
const FAR_TINT: Color = Color(0.45, 0.5, 0.7)
## A part that cannot be hurt yet is drawn darker.
const PART_SHUT: Color = Color(0.55, 0.55, 0.7)
## A charging gun's glow: where it sits from the ship's middle (the right-hand gun, ahead), its two colors, and
## the most it grows to.
const CHARGE_AT: Vector2 = Vector2(11, -6)
const CHARGE_SIDE: Vector2 = Vector2(14, 2)
const CHARGE: Array[Color] = [Color8(255, 132, 49), Color8(248, 224, 96)]
const CHARGE_MOST: int = 3
## Anything that took a hit and lived (a plane, a boss's part) is drawn washed to white for this many ticks (the
## owner, 2026-12-05: "something simple like a flash"). There is no spark: a white square where the shot landed
## read to him as a hit-box marker left in by mistake.
const PART_HIT: Color = Color(4.0, 4.0, 4.0)
const PART_HIT_TICKS: int = 4
const PICKUP: Color = Color8(66, 230, 189)
const WRECK: Color = Color8(33, 24, 33)
const FIRE: Array[Color] = [Color8(255, 214, 66), Color8(247, 115, 33)]
## A boss with no art yet: a plain hull under its parts, each part a block the size of its hit box, darker while
## it is protected.
const BOSS_HULL: Color = Color8(41, 49, 74)
const BOSS_PART: Color = Color8(165, 173, 189)
const BOSS_SHUT: Color = Color8(82, 90, 132)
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
## Side view: true for a stage flown from the side; how far the ground has run; the ship's height a tick ago; the
## far hills' heights; the pixels of a fortress's picture that lie under the ground line; when each part was destroyed.
var _side: bool = false
var _ground_run: float = 0.0
var _ship_was_y: float = 0.0
var _hills: Array[int] = []
var _boss_sink: int = 0
var _part_gone: Dictionary = {}
## A side-view stage's backdrop, from its file (data/art/backdrops/<id>.json): bands of sky, layers that run at a
## share of the ground's pace, and the ground's colors. Empty for the plain stand-in. `backdrop_override` names
## another one for a capture (a page of takes); each layer's heights are drawn once from its own seed.
static var backdrop_override: String = ""
## A drift layer's things are drawn this far past each edge of the screen, so none pops in or out.
const DRIFT_MARGIN: int = 80
## Ticks a frame of dust and of smoke is held.
const DUST_TICKS: int = 5
const SMOKE_TICKS: int = 7
var _backdrop: Dictionary = {}
var _layer_heights: Array = []
## A layer that is a picture (`kind` "picture") and the ground's picture, loaded once.
var _layer_pictures: Array[Texture2D] = []
## A drift layer's own pictures and where each of its things floats ([x along its span, y on screen, which picture]).
var _layer_drift: Array = []
var _layer_places: Array = []
## The dust a driving ground machine throws up behind it and the smoke over a fortress's wrecked part: frames.
var _dust: Array[Texture2D] = []
var _smoke: Array[Texture2D] = []
var _ground_picture: Texture2D = null
var _last_gone: Vector2 = Vector2.ZERO


func setup(p_sim: Simulation, map: Dictionary, looks: SimRng) -> void:
	sim = p_sim
	var mode: String = sim.data.stage.get("mode", "")
	_side = sim.mode.axis == 0
	_ship_was_y = sim.ship.y
	for form: String in sim.ship.forms:
		var pictures: Dictionary = AssetMap.ship(map, sim.ship.hull, form, mode)
		# Side view tilts the nose down and up where top-down banks left and right.
		_ship[form] = {"level": _texture(pictures.get("level", "")), "left": _textures(pictures.get("pitch_down" if _side else "bank_left", [])),
				"right": _textures(pictures.get("pitch_up" if _side else "bank_right", []))}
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
	for kind: String in AssetMap.boss_launches(sim.data):
		if not _enemy.has(kind):
			_enemy[kind] = _textures(AssetMap.enemy(map, kind, mode))
	var boss_art: Dictionary = AssetMap.boss(map, sim.boss_id)
	_boss_hull = _texture(boss_art.get("hull", ""))
	_boss_sink = int(boss_art.get("sink", 0))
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
	# Every stage's effects, and over them those only this mode's stages draw.
	var effect: Dictionary = (map.get("effect", {}) as Dictionary).duplicate()
	effect.merge(map.get("effect_" + mode, {}), true)
	for gun: String in sim.data.guns:
		_shot[gun] = _textures(effect.get("shot_" + gun, []))
	for kind: String in (sim.data.patterns.get("kinds", {}) as Dictionary):
		_enemy_shot[kind] = _textures(effect.get("enemy_shot_" + kind, []))
	_bomb = _textures(effect.get("bomb", []))
	_dust = _textures(effect.get("dust", []))
	_smoke = _textures(effect.get("smoke", []))
	for kind: String in SimPickup.KINDS:
		_item[kind] = _textures(effect.get("item_" + kind, []))
	for size: String in ["small", "large"]:
		_burst_frames[size] = _textures((map.get("effect", {}) as Dictionary).get("explosion_" + size, []))
	_safe_ticks = maxi(1, int((sim.data.hulls.get(sim.ship.hull, {}) as Dictionary).get("invulnerable_ticks", 1)))
	for gun: String in sim.data.guns:
		_shot_edge[gun] = SHOT_EDGE.get((sim.data.guns[gun] as Dictionary).get("form", ""), SHOT_EDGE["fighter"])
	for i: int in STARS:
		_stars.append(Vector3(looks.below(256), looks.below(224), 1 + looks.below(3)))
	for i: int in 32:
		_hills.append(10 + looks.below(26))
	var backdrop_id: String = backdrop_override if backdrop_override != "" else String(sim.data.stage.get("backdrop", ""))
	var backdrop_file: String = (map.get("backdrop", {}) as Dictionary).get(backdrop_id, "")
	_backdrop = DataLoader.read("res://" + backdrop_file) if backdrop_file != "" else {}
	for layer: Dictionary in (_backdrop.get("layers", []) as Array):
		_layer_heights.append(layer_heights(layer))
		_layer_pictures.append(_texture(String(layer.get("file", ""))))
		_layer_drift.append(_textures(layer.get("files", [])))
		_layer_places.append(drift_places(layer))
	_ground_picture = _texture(String((_backdrop.get("ground", {}) as Dictionary).get("file", "")))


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


## Where down the screen the boss seen far below is `since` ticks into a sighting of `ticks`: it comes up from
## under the foot of the screen and leaves over the top, ahead of the ship, which later catches it up (the
## owner, 2026-12-05; it crossed left to right before).
static func sighting_y(since: int, ticks: int) -> int:
	return int(SCREEN.y) + 40 - (int(SCREEN.y) + 80) * since / maxi(1, ticks)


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


## Pixels a tick the ground runs back: the stage's scroll, or a fortress's own speed while it is flown over.
static func ground_speed(p_sim: Simulation) -> float:
	if p_sim.boss != null and p_sim.boss.flown() and not p_sim.boss.done:
		return float((p_sim.boss.def["pass"] as Dictionary)["speed"])
	return p_sim.scroll


## How much of a destroyed part's picture still stands `since` ticks after it was destroyed: all of it at 0, none
## from TOPPLE_TICKS on.
static func topple_share(since: int) -> float:
	return clampf(1.0 - float(since) / float(TOPPLE_TICKS), 0.0, 1.0)


## How far a shot's picture, which points up the screen, is turned to point along its flight in side view
## ([forward, up] a tick): a quarter turn for a shot flying level ahead.
static func shot_turn(vx: float, vy: float) -> float:
	return atan2(vx, vy)


## How many ticks an explosion of a size shows: its frames' worth, or the plain block's when it has none.
func burst_ticks(size: String) -> int:
	var frames: int = (_burst_frames.get(size, []) as Array).size()
	return frames * BURST_FRAME_TICKS if frames > 0 else BURST_TICKS


## Which of an explosion's frames shows with `left` ticks to go.
static func burst_frame(left: int, frames: int) -> int:
	return clampi(frames - 1 - (left - 1) / BURST_FRAME_TICKS, 0, frames - 1)


## Called by the runner after each tick with the tick's new event lines.
func after_tick(new_lines: PackedStringArray = PackedStringArray()) -> void:
	var pace: float = star_pace(sim.ship.facing, sim.ship.turn, sim.ship.turn_whole)
	_scroll += pace
	_ground_run += pace * ground_speed(sim)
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
	_flash = maxi(_flash - 1, 0)
	if _special_now():
		_flash = FLASH_TICKS
	_morph = maxi(_morph - 1, 0)
	if _form != "" and sim.ship.form != _form:
		_morph_from = _form
		_morph = MORPH_TICKS
	_form = sim.ship.form
	var leaning: int = sim.ship.moved_across
	if _side:
		# From the side the nose goes down (the `left` pictures) and up with the ship's height.
		leaning = signi(roundi((sim.ship.y - _ship_was_y) * 10.0))
		_ship_was_y = sim.ship.y
		if sim.boss != null:
			for part: SimTarget in sim.boss.parts:
				if not part.alive and not _part_gone.has(part.part):
					_part_gone[part.part] = sim.tick
	_tilt = move_toward(_tilt, leaning * BANK_STEPS, 1) as int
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
	if _side:
		_draw_land()
	else:
		for star: Vector3 in _stars:
			var y: int = posmod(int(star.y) + int(_scroll * star.z / 2.0), int(SCREEN.y))
			draw_rect(Rect2(star.x, y, 1, 1), STAR_BRIGHT if star.z > 2 else STAR_DIM)
	var sighting: Dictionary = sim.data.stage.get("sighting", {})
	var since: int = sim.tick - int(sighting.get("from", 0))
	if not sighting.is_empty() and sim.boss_id != "" and since >= 0 and since < int(sighting.get("ticks", 0)):
		var far_y: int = sighting_y(since, int(sighting["ticks"]))
		if _boss_hull != null:
			# The real hull, small and far below, bow up the screen: it flies the way the ship does.
			draw_set_transform(shift + Vector2(FAR_X, far_y), PI, Vector2(FAR_SCALE, FAR_SCALE))
			draw_texture(_boss_hull, -_boss_hull.get_size() / 2.0, FAR_TINT)
			draw_set_transform(shift)
		else:
			draw_rect(Rect2(FAR_X - 3, far_y - 16, 6, 32), FAR_HULL)
			draw_rect(Rect2(FAR_X - 2, far_y - 21, 4, 5), FAR_HULL)
			draw_rect(Rect2(FAR_X - 5, far_y - 2, 2, 8), FAR_HULL)
			draw_rect(Rect2(FAR_X + 3, far_y - 2, 2, 8), FAR_HULL)
			draw_rect(Rect2(FAR_X, far_y - 9, 1, 1), FAR_LIGHT)
			draw_rect(Rect2(FAR_X, far_y + 7, 1, 1), FAR_LIGHT)
	if _side and sim.boss != null and not sim.boss.done:
		_draw_fortress()
	elif sim.boss != null and not sim.boss.done and sim.boss.flown() and _boss_hull != null:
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
		if target.part != "" and (not _boss_parts.is_empty() or _side):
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
		# A plane that took a hit it lived through is washed to white for a few ticks, as a boss's part is.
		var hit_tint: Color = PART_HIT if part_flashes(sim.tick, target.hurt_at) else Color.WHITE
		if banked != null:
			_sprite(banked, project(target.x, target.y), true, 1.0, hit_tint)
		elif not frames.is_empty() and target.path.get("curve", "") == "seek":
			# A missile's picture points left; it is turned to its flight.
			var missile: Texture2D = frames[0]
			draw_set_transform(shift + project(target.x, target.y), Vector2(target.vx, -target.vy).angle() - PI)
			draw_texture(missile, -Vector2(Vector2i(missile.get_size() / 2.0)), hit_tint)
			draw_set_transform(shift)
		elif not frames.is_empty():
			# From above an enemy's picture points up and is drawn pointing down; from the side it already points left.
			# A machine on the ground stands with its picture's foot on the ground line, whatever its hit box.
			var frame: Texture2D = frames[(sim.tick / 4) % frames.size()]
			var where: Vector2 = project(target.x, target.y)
			if target.layer == "ground":
				where.y = SCREEN.y - SimSideView.GROUND - int(frame.get_size().y) / 2 + 1
				if not _dust.is_empty() and float(target.path.get("drive", 0)) != 0.0:
					# A machine that drives throws dust up behind it: at its rear foot, on the ground line.
					var puff: Texture2D = _dust[(sim.tick / DUST_TICKS) % _dust.size()]
					draw_texture(puff, Vector2(where.x + int(frame.get_size().x) / 2 - 3, SCREEN.y - SimSideView.GROUND - int(puff.get_size().y) + 1))
			_sprite(frame, where, not _side, 1.0, hit_tint)
		else:
			var at: Vector2 = project(target.x, target.y)
			var half: Vector2 = Vector2(roundi(target.hw), roundi(target.hh))
			draw_rect(Rect2(at - half, half * 2), SHOT_CORE if hit_tint != Color.WHITE else (BLOCK_GROUND if target.layer == "ground" else BLOCK_AIR))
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
		if not shot.is_empty() and _side:
			# A shot's picture points up the screen, as it flies in top-down: from the side it is turned to its flight.
			var picture: Texture2D = shot[(bullet.age / SHOT_FRAME_TICKS) % shot.size()]
			draw_set_transform(shift + at, shot_turn(bullet.vx, bullet.vy))
			draw_texture(picture, -Vector2(Vector2i(picture.get_size() / 2.0)))
			draw_set_transform(shift)
			continue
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
		var glow: Vector2 = project(sim.ship.x, sim.ship.y) + (Vector2(CHARGE_SIDE.x * sim.ship.facing, CHARGE_SIDE.y) if _side else Vector2(CHARGE_AT.x, CHARGE_AT.y * sim.ship.facing))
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
func _sprite(picture: Texture2D, at: Vector2, facing_down: bool, wide: float = 1.0, tint: Color = Color.WHITE) -> void:
	if picture == null:
		return
	var size: Vector2 = picture.get_size()
	var width: int = maxi(1, roundi(size.x * wide))
	var corner: Vector2 = at - Vector2(width / 2, int(size.y) / 2)
	if _side:
		# From the side a thing that is turned about is mirrored left to right, not top to bottom.
		draw_texture_rect(picture, Rect2(corner, Vector2(-width if facing_down else width, size.y)), false, tint)
		return
	draw_texture_rect(picture, Rect2(corner, Vector2(width, -size.y if facing_down else size.y)), false, tint)


## Where a drift layer's things float, drawn once from its seed: [x along the span, y on screen, which picture].
## They stand in `count` equal shares of the span, each somewhere in its share, so none bunch up.
static func drift_places(layer: Dictionary) -> Array[Vector3i]:
	var out: Array[Vector3i] = []
	var files: int = (layer.get("files", []) as Array).size()
	var count: int = int(layer.get("count", 0))
	if files == 0 or count <= 0:
		return out
	var rng: SimRng = SimRng.new(maxi(1, int(layer.get("seed", 1))))
	var share: int = maxi(1, int(layer.get("span", 512)) / count)
	var top: int = int(layer.get("top", 16))
	var foot: int = maxi(top, int(layer.get("bottom", 80)))
	for i: int in count:
		out.append(Vector3i(i * share + rng.below(share), top + rng.below(foot - top + 1), rng.below(files)))
	return out


## Where a thing of a drift layer is on screen after the layer has run `run` pixels: it comes round again every
## `span`, and `margin` (its own width or more) keeps it from popping in at an edge.
static func drift_x(place_x: int, run: int, span: int, margin: int) -> int:
	return posmod(place_x - run + margin, maxi(1, span)) - margin


## A backdrop layer's heights, one a column, drawn once from its seed: the same every flight.
static func layer_heights(layer: Dictionary) -> Array[int]:
	var out: Array[int] = []
	var rng: SimRng = SimRng.new(maxi(1, int(layer.get("seed", 1))))
	var low: int = int(layer.get("low", 0))
	var high: int = maxi(low, int(layer.get("high", low)))
	for i: int in 48:
		out.append(low + rng.below(high - low + 1))
	return out


## A side-view backdrop from its file: the sky's bands, each layer at its share of the ground's pace, the ground.
func _draw_backdrop(line: int) -> void:
	var sky: Array = _backdrop.get("sky", [])
	for i: int in sky.size():
		var top: int = int(sky[i][0])
		var foot: int = int(sky[i + 1][0]) if i + 1 < sky.size() else line
		draw_rect(Rect2(-8, top - (8 if i == 0 else 0), SCREEN.x + 16, foot - top + (8 if i == 0 else 0)), Color.html(sky[i][1]))
	var layers: Array = _backdrop.get("layers", [])
	for at: int in layers.size():
		var layer: Dictionary = layers[at]
		var heights: Array[int] = _layer_heights[at]
		var step: int = maxi(4, int(layer.get("step", 16)))
		var run: int = int(_ground_run * float(layer.get("pace", 0.25)))
		var color: Color = Color.html(layer.get("color", "#000000"))
		var shade: Color = Color.html(layer.get("shade", layer.get("color", "#000000")))
		var kind: String = layer.get("kind", "hills")
		if kind == "picture":
			if _layer_pictures[at] != null:
				_draw_strip(_layer_pictures[at], run, line - int(_layer_pictures[at].get_size().y) + int(layer.get("drop", 0)), bool(layer.get("mirror", false)))
			continue
		if kind == "drift":
			var span: int = maxi(int(SCREEN.x) + 2 * DRIFT_MARGIN, int(layer.get("span", 512)))
			for place: Vector3i in (_layer_places[at] as Array[Vector3i]):
				var cloud: Texture2D = (_layer_drift[at] as Array[Texture2D])[place.z]
				draw_texture(cloud, Vector2(drift_x(place.x, run, span, DRIFT_MARGIN), place.y))
			continue
		for column: int in range(-2, int(SCREEN.x) / step + 3):
			var index: int = posmod(column + run / step, heights.size())
			var x: int = column * step - posmod(run, step)
			var height: int = heights[index]
			var next_height: int = heights[posmod(index + 1, heights.size())]
			if kind == "hills":
				draw_colored_polygon(PackedVector2Array([Vector2(x, line), Vector2(x, line - height), Vector2(x + step, line - next_height), Vector2(x + step, line)]), color)
				if shade != color and next_height < height:
					# the slope that faces away from the light
					draw_colored_polygon(PackedVector2Array([Vector2(x, line - height), Vector2(x + step, line - next_height), Vector2(x + step, line), Vector2(x + step / 2, line)]), shade)
			elif kind == "mesas":
				if index % 2 == 0:
					draw_rect(Rect2(x, line - height, step + step / 2, height), color)
					draw_rect(Rect2(x + step, line - height, step / 2, height), shade)
					draw_rect(Rect2(x - 3, line - height / 3, step + step / 2 + 6, height / 3), color)
			elif kind == "skyline":
				draw_rect(Rect2(x, line - height, step - 2, height), color)
				var light: Color = Color.html(layer.get("light", "#ffffff"))
				for row: int in range(3, height - 2, 4):
					for window: int in range(2, step - 4, 3):
						if (index * 7 + row * 3 + window * 5) % 4 == 0:
							draw_rect(Rect2(x + window, line - height + row, 1, 2), light)
			elif kind == "clouds" and height > int(layer.get("low", 0)) + 2:
				var y: int = int(layer.get("y", 40))
				draw_rect(Rect2(x, y - height / 2, step + 6, height / 2 + 2), color)
				draw_rect(Rect2(x + 4, y - height / 2 - 3, step - 6, 3), color)
				draw_rect(Rect2(x, y, step + 6, 2), shade)
	var ground: Dictionary = _backdrop.get("ground", {})
	if _ground_picture != null:
		# The ground's picture runs at the ground's own pace, its top edge on the ground line.
		draw_rect(Rect2(-8, line, SCREEN.x + 16, SimSideView.GROUND + 8), Color.html(ground.get("fill", "#4a4231")))
		_draw_strip(_ground_picture, int(_ground_run), line - int(ground.get("rise", 0)), bool(ground.get("mirror", false)))
		return
	draw_rect(Rect2(-8, line, SCREEN.x + 16, SimSideView.GROUND + 8), Color.html(ground.get("fill", "#4a4231")))
	draw_rect(Rect2(-8, line, SCREEN.x + 16, 1), Color.html(ground.get("top", "#847b5a")))
	var marks: int = int(_ground_run)
	for mark: int in range(-1, 10):
		draw_rect(Rect2(mark * 32 - posmod(marks, 32), line + 4, 12, 2), Color.html(ground.get("mark", "#6b634a")))


## Which copy of a strip covers the screen's left edge after it has run `run` pixels, and where that copy's left
## edge is: [copy, x]. Copies repeat every `width`.
static func strip_at(run: int, width: int) -> Array[int]:
	var copy: int = floori(float(run) / float(maxi(1, width)))
	return [copy, copy * width - run]


## A picture repeated along the screen at height `y`, run back by `run` pixels. With `mirror` every second copy
## is drawn turned left to right, so each copy's edge meets its own reflection and no seam shows; nothing is
## painted on the picture.
func _draw_strip(picture: Texture2D, run: int, y: int, mirror: bool) -> void:
	var size: Vector2 = picture.get_size()
	var width: int = int(size.x)
	var first: Array[int] = strip_at(run, width)
	var copy: int = first[0]
	var x: int = first[1]
	while x < int(SCREEN.x) + 8:
		if mirror and posmod(copy, 2) == 1:
			draw_texture_rect(picture, Rect2(x, y, -width, size.y), false)
		else:
			draw_texture(picture, Vector2(x, y))
		x += width
		copy += 1


## Side view's backdrop: the stage's own (`_draw_backdrop`), or with none the plain stand-in: bands of sky, far
## hills that run at a quarter of the ground's pace, and the ground with marks that run at its pace.
func _draw_land() -> void:
	var line: int = int(SCREEN.y - SimSideView.GROUND)
	if not _backdrop.is_empty():
		_draw_backdrop(line)
		return
	for i: int in SKY.size():
		var top: int = SKY_BANDS[i]
		var foot: int = SKY_BANDS[i + 1] if i + 1 < SKY_BANDS.size() else line
		draw_rect(Rect2(-8, top - (8 if i == 0 else 0), SCREEN.x + 16, foot - top + (8 if i == 0 else 0)), SKY[i])
	var far: int = int(_ground_run / 4.0)
	for column: int in range(-1, 18):
		var index: int = posmod(column + far / 16, _hills.size())
		var x: int = column * 16 - posmod(far, 16)
		var next_height: int = _hills[posmod(index + 1, _hills.size())]
		draw_colored_polygon(PackedVector2Array([Vector2(x, line), Vector2(x, line - _hills[index]), Vector2(x + 16, line - next_height), Vector2(x + 16, line)]), HILL)
	draw_rect(Rect2(-8, line, SCREEN.x + 16, SimSideView.GROUND + 8), GROUND)
	draw_rect(Rect2(-8, line, SCREEN.x + 16, 1), GROUND_TOP)
	var run: int = int(_ground_run)
	for mark: int in range(-1, 10):
		draw_rect(Rect2(mark * 32 - posmod(run, 32), line + 4, 12, 2), GROUND_MARK)


## A fortress on the ground: its picture, or a plain wall when it has none; each part's picture or block, washed
## to white when hit; a destroyed part sinking into its wreck, which then burns.
func _draw_fortress() -> void:
	var line: float = SCREEN.y - SimSideView.GROUND
	var length: float = float((sim.boss.def["pass"] as Dictionary)["length"])
	var left: float = roundf(sim.boss.x - length / 2.0)
	if _boss_hull != null:
		draw_texture(_boss_hull, Vector2(left, line - _boss_hull.get_size().y + _boss_sink))
	else:
		draw_rect(Rect2(left, line - 34, length, 34), BOSS_HULL)
		draw_rect(Rect2(left, line - 34, length, 3), BOSS_SHUT)
		# With no picture of the walls, a plain shaft stands under each part that is above them.
		for part: SimTarget in sim.boss.parts:
			var foot: Vector2 = project(part.x, part.y - part.hh)
			if foot.y < line - 34:
				draw_rect(Rect2(foot.x - 7, foot.y, 14, line - 34 - foot.y), BOSS_HULL)
				draw_rect(Rect2(foot.x - 7, foot.y, 2, line - 34 - foot.y), BOSS_SHUT)
	for part: SimTarget in sim.boss.parts:
		var at: Vector2 = project(part.x, part.y)
		if at.x < -40.0 or at.x > SCREEN.x + 40.0:
			continue
		var look: Dictionary = _boss_parts.get(part.part.get_slice("_", 0), {})
		var half: Vector2 = Vector2(roundi(part.hw), roundi(part.hh))
		var hit: bool = part_flashes(sim.tick, part.hurt_at)
		var standing: float = 1.0 if part.alive else topple_share(sim.tick - int(_part_gone.get(part.part, sim.tick)))
		if look.is_empty():
			if part.alive:
				draw_rect(Rect2(at - half, half * 2), SHOT_CORE if hit else (BOSS_SHUT if part.protected else BOSS_PART))
				draw_rect(Rect2(at - half, half * 2), SHOT_CORE, false)
			else:
				draw_rect(Rect2(at.x - half.x, at.y + half.y - half.y * 2 * maxf(standing, 0.3), half.x * 2, half.y * 2 * maxf(standing, 0.3)), WRECK)
		else:
			var whole: Texture2D = look["whole"] as Texture2D
			var size: Vector2 = whole.get_size()
			var corner: Vector2 = at - Vector2(Vector2i(size / 2.0))
			if part.alive:
				draw_texture(whole, corner, PART_HIT if hit else Color.WHITE)
			else:
				var wreck: Texture2D = look["wreck"] as Texture2D
				if wreck != null:
					draw_texture(wreck, at + Vector2(-int(wreck.get_size().x) / 2, int(size.y) / 2 - int(wreck.get_size().y)))
				if standing > 0.0:
					# What still stands slides down into the rubble: the top of the picture, drawn lower.
					var shown: float = roundf(size.y * standing)
					draw_texture_rect_region(whole, Rect2(corner + Vector2(0, size.y - shown), Vector2(size.x, shown)), Rect2(0, 0, size.x, shown))
		if not part.alive:
			var foot: float = at.y + half.y
			if not _smoke.is_empty() and standing <= 0.0:
				# Smoke stands over a part once it is down, each wreck's column out of step with the next.
				var column: Texture2D = _smoke[posmod(sim.tick / SMOKE_TICKS + int(part.x), _smoke.size())]
				draw_texture(column, Vector2(at.x - int(column.get_size().x) / 2, foot - 8 - int(column.get_size().y)))
			draw_rect(Rect2(at.x - 3 + (sim.tick / 5) % 3, foot - 6, 4, 4), FIRE[(sim.tick / 4) % 2])
			draw_rect(Rect2(at.x + 1 - (sim.tick / 7) % 3, foot - 3, 3, 3), FIRE[(sim.tick / 6) % 2])
