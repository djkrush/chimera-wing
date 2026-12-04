class_name StageView
extends Node2D
## Draws the simulation's state after each tick. It reads state and events and never changes them. Shots, bursts
## and the backdrop have no art yet: they are plain blocks and dots drawn here until their phases make them.

const SCREEN: Vector2 = Vector2(256, 224)
const STARS: int = 40
const BURST_TICKS: int = 12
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
const ENEMY_SHOT_CORE: Color = Color8(255, 239, 239)
const ENEMY_SHOT_EDGE: Color = Color8(247, 58, 82)
const BURST: Array[Color] = [Color8(255, 255, 255), Color8(255, 214, 66), Color8(247, 115, 33), Color8(165, 41, 16)]

var sim: Simulation = null
var _ship: Dictionary = {}
var _enemy: Dictionary = {}
var _stars: Array[Vector3] = []
var _bursts: Array[Vector3] = []
## Blasts still showing, each [x, y, radius, ticks left].
var _blasts: Array = []
## gun id -> its form's shot color.
var _shot_edge: Dictionary = {}
var _seen: Dictionary = {}
var _tilt: int = 0


func setup(p_sim: Simulation, map: Dictionary, looks: SimRng) -> void:
	sim = p_sim
	var mode: String = sim.data.stage.get("mode", "")
	for form: String in sim.ship.forms:
		var pictures: Dictionary = AssetMap.ship(map, sim.ship.hull, form, mode)
		_ship[form] = {"level": _texture(pictures.get("level", "")), "left": _textures(pictures.get("bank_left", [])),
				"right": _textures(pictures.get("bank_right", []))}
	for entry: Dictionary in (sim.data.stage.get("timeline", []) as Array):
		var type: String = entry.get("spawn", "")
		if not _enemy.has(type):
			_enemy[type] = _textures(AssetMap.enemy(map, type, mode))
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


## Called by the runner after each tick.
func after_tick() -> void:
	var now: Dictionary = {}
	for target: SimTarget in sim.targets.items:
		now[target.get_instance_id()] = project(target.x, target.y)
	for id: int in _seen:
		var at: Vector2 = _seen[id]
		if not now.has(id) and Rect2(Vector2.ZERO, SCREEN).has_point(at):
			_bursts.append(Vector3(at.x, at.y, BURST_TICKS))
	_seen = now
	var live: Array[Vector3] = []
	for burst: Vector3 in _bursts:
		if burst.z > 1:
			live.append(Vector3(burst.x, burst.y, burst.z - 1))
	_bursts = live
	var showing: Array = []
	for blast: Array in _blasts:
		if blast[3] > 1:
			showing.append([blast[0], blast[1], blast[2], blast[3] - 1])
	for blast: Array in sim.blasts:
		var at: Vector2 = project(blast[0], blast[1])
		showing.append([at.x, at.y, roundi(blast[2]), BLAST_TICKS])
	_blasts = showing
	_tilt = move_toward(_tilt, sim.ship.moved_across * BANK_STEPS, 1) as int
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, SCREEN), SPACE)
	if sim == null:
		return
	for star: Vector3 in _stars:
		var y: int = (int(star.y) + sim.tick * int(star.z) / 2) % int(SCREEN.y)
		draw_rect(Rect2(star.x, y, 1, 1), STAR_BRIGHT if star.z > 2 else STAR_DIM)
	for layer: String in ["ground", "air"]:        # what stands on the ground is drawn under what flies
		for target: SimTarget in sim.targets.items:
			var frames: Array[Texture2D] = _enemy.get(target.type, [] as Array[Texture2D])
			if target.layer == layer and not frames.is_empty():
				_sprite(frames[(sim.tick / 4) % frames.size()], project(target.x, target.y), true)
	for bullet: SimBullet in sim.player_bullets.items:
		var at: Vector2 = project(bullet.x, bullet.y)
		var half: Vector2 = Vector2(maxi(1, roundi(bullet.hw)), maxi(1, roundi(bullet.hh)))
		draw_rect(Rect2(at - half, half * 2), _shot_edge.get(bullet.gun, SHOT_EDGE["fighter"]))
		draw_rect(Rect2(at.x - half.x, at.y - half.y + 1, half.x * 2, maxi(1, int(half.y))), SHOT_CORE)
	for bullet: SimBullet in sim.enemy_bullets.items:
		var at: Vector2 = project(bullet.x, bullet.y)
		draw_rect(Rect2(at.x - 2, at.y - 2, 4, 4), ENEMY_SHOT_EDGE)
		draw_rect(Rect2(at.x - 1, at.y - 1, 2, 2), ENEMY_SHOT_CORE)
	for burst: Vector3 in _bursts:
		var age: int = BURST_TICKS - int(burst.z)
		var half: int = 2 + age
		draw_rect(Rect2(burst.x - half, burst.y - half, half * 2, half * 2), BURST[mini(age / 3, BURST.size() - 1)], age < 6)
	for blast: Array in _blasts:
		var reach: int = int(blast[2]) * (BLAST_TICKS + 1 - int(blast[3])) / BLAST_TICKS
		draw_rect(Rect2(blast[0] - reach, blast[1] - reach, reach * 2, reach * 2), BLAST, false)
	if sim.ship.alive and (sim.ship.invulnerable == 0 or (sim.tick / 2) % 2 == 0):
		_sprite(_ship_picture(), project(sim.ship.x, sim.ship.y), false)


func _ship_picture() -> Texture2D:
	var pictures: Dictionary = _ship.get(sim.ship.form, {})
	var steps: int = absi(_tilt)
	var side: Array[Texture2D] = pictures.get("left" if _tilt < 0 else "right", [] as Array[Texture2D])
	if steps >= 3 and not side.is_empty():
		return side[mini(1 if steps >= 6 else 0, side.size() - 1)]
	return pictures.get("level") as Texture2D


func _sprite(picture: Texture2D, at: Vector2, facing_down: bool) -> void:
	if picture == null:
		return
	var size: Vector2 = picture.get_size()
	var corner: Vector2 = at - Vector2(int(size.x) / 2, int(size.y) / 2)
	draw_texture_rect(picture, Rect2(corner, Vector2(size.x, -size.y if facing_down else size.y)), false)
