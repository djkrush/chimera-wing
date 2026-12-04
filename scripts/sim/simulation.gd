class_name Simulation
extends RefCounted
## The simulation: plain objects that advance one tick from one input record and nothing else. It never reads the
## keyboard, the clock, the screen or a file. The order of a tick is docs/designs/phase-d.md section 2.

const STATE_EVERY: int = 60
const SUM_EVERY: int = 900

var data: SimData
var rng: SimRng
var events: SimEvents = SimEvents.new()
var stage: SimStage
var ship: SimShip = SimShip.new()
var player_bullets: SimPool
var enemy_bullets: SimPool
var targets: SimPool
var tick: int = 0
var ended: bool = false
## "cleared" or "failed" once the stage has ended.
var result: String = ""
var shots: int = 0
var kills: int = 0
var hits: int = 0
var spawned: int = 0
var most_bullets: int = 0
var form_ticks: Dictionary = {"fighter": 0, "guardian": 0, "battloid": 0}

var _mode: String = ""
var _hull: Dictionary = {}
var _before: int = 0


## `p_data` must have no problems for `hull_id` (SimData.problems). `shields` of 0 or more overrides the hull's.
func _init(p_data: SimData, p_rng: SimRng, hull_id: String = "chimera", shields: int = -1) -> void:
	data = p_data
	rng = p_rng
	stage = SimStage.new(data.stage)
	_mode = data.stage.get("mode", "")
	_hull = data.hulls.get(hull_id, {})
	var caps: Dictionary = data.stage.get("caps", {})
	player_bullets = SimPool.new(int(caps.get("player", 0)))
	enemy_bullets = SimPool.new(int(caps.get("enemy", 0)))
	targets = SimPool.new(int(caps.get("targets", 0)))
	ship.hull = hull_id
	ship.forms = data.forms_of(hull_id)
	ship.x = SimTopDown.START_ACROSS
	ship.y = SimTopDown.START_FORWARD
	ship.shields = shields if shields >= 0 else int(_hull.get("shields", 0))
	_take_form(ship.forms[0] if not ship.forms.is_empty() else "")
	events.add(0, "stage_start", [data.stage_id, _mode, rng.state, hull_id, _gun_or_dash("fighter"),
			_gun_or_dash("guardian"), _gun_or_dash("battloid"), ship.shields])


func _gun_or_dash(form: String) -> String:
	var gun: String = data.gun_of(ship.hull, form)
	return gun if gun != "" else "-"


func _take_form(form: String) -> void:
	ship.form = form
	var role: Dictionary = (data.roles.get(form, {}) as Dictionary).get(_mode, {})
	var hit: Array = role.get("hit", [1, 1])
	ship.speed = float(role.get("speed", 0))
	ship.hw = float(hit[0])
	ship.hh = float(hit[1])


## Advances one tick from one input record. Does nothing once the stage has ended.
func step(record: int) -> void:
	if ended:
		return
	tick += 1
	var now: int = SimInput.clean(record)
	_spawn()
	_fly_ship(now)
	_fly_targets()
	_fly_bullets()
	_hits()
	player_bullets.sweep()
	enemy_bullets.sweep()
	targets.sweep()
	most_bullets = maxi(most_bullets, player_bullets.size() + enemy_bullets.size())
	if not ended and stage.cleared(tick, targets.size()):
		_end("cleared")
	if tick % STATE_EVERY == 0:
		events.add(tick, "state", [rng.state, roundi(ship.x), roundi(ship.y), player_bullets.size(),
				enemy_bullets.size(), targets.size()])
	if tick % SUM_EVERY == 0:
		events.add(tick, "sum", [form_ticks["fighter"], form_ticks["guardian"], form_ticks["battloid"], shots, kills,
				hits, most_bullets])
	_before = now


func _end(how: String) -> void:
	ended = true
	result = how
	events.add(tick, "stage_end", [how, tick, hits, kills, spawned])


func _spawn() -> void:
	for due: Dictionary in stage.spawns_at(tick):
		var enemy: Dictionary = data.enemies[due["type"]]
		var target: SimTarget = SimTarget.new()
		target.type = due["type"]
		target.start_x = due["x"]
		target.start_y = due["y"]
		target.x = target.start_x
		target.y = target.start_y
		target.hp = int(enemy["hp"])
		target.hw = float(enemy["hit"][0])
		target.hh = float(enemy["hit"][1])
		target.ammo = int(enemy["ammo"])
		target.points = int(enemy.get("points", 0))
		target.layer = enemy["layer"]
		target.path = data.paths[due["path"]]
		if due["pattern"] != "":
			target.pattern = data.patterns["patterns"][due["pattern"]]
			target.first_fire = SimPattern.first_fire(target.pattern, rng)
		if targets.add(target):
			spawned += 1
			events.add(tick, "spawn", [target.type, roundi(target.x), roundi(target.y)])


func _fly_ship(now: int) -> void:
	ship.fired = false
	if ship.invulnerable > 0:
		ship.invulnerable -= 1
	if ship.wait > 0:
		ship.wait -= 1
	if SimInput.pressed(now, _before, SimInput.TRANSFORM) and ship.next_form() != ship.form:
		_take_form(ship.next_form())
		events.add(tick, "form", [ship.form])
	form_ticks[ship.form] = int(form_ticks.get(ship.form, 0)) + 1
	var at: Array[float] = SimTopDown.move(ship.x, ship.y, now, ship.speed)
	ship.x = at[0]
	ship.y = at[1]
	ship.moved_across = SimInput.across(now)
	if SimInput.held(now, SimInput.FIRE) and ship.wait == 0:
		_fire_gun()


func _fire_gun() -> void:
	var gun_id: String = data.gun_of(ship.hull, ship.form)
	if gun_id == "":
		return
	var block: Dictionary = data.guns[gun_id][_mode]
	var live: int = 0
	for bullet: SimBullet in player_bullets.items:
		if bullet.gun == gun_id:
			live += 1
	if live >= int(block["cap"]):
		return
	for shot: Dictionary in (block["bullets"] as Array):
		var bullet: SimBullet = SimBullet.new()
		bullet.gun = gun_id
		bullet.x = ship.x + float(shot["from"][0])
		bullet.y = ship.y + float(shot["from"][1])
		bullet.vx = float(shot["velocity"][0])
		bullet.vy = float(shot["velocity"][1])
		bullet.hw = float(shot["hit"][0])
		bullet.hh = float(shot["hit"][1])
		bullet.damage = int(shot["damage"])
		if player_bullets.add(bullet):
			shots += 1
			ship.fired = true
	ship.wait = int(block["every"])


func _fly_targets() -> void:
	for target: SimTarget in targets.items:
		target.age += 1
		target.x = target.start_x + SimPath.across(target.path, target.age)
		target.y = target.start_y + SimPath.forward(target.path, target.age)
		if SimTopDown.off_field(target.x, target.y, SimTopDown.TARGET_PAST):
			target.alive = false
			continue
		if target.ammo > 0 and SimPattern.due(target.pattern, target.first_fire, target.age):
			_fire_pattern(target)


func _fire_pattern(target: SimTarget) -> void:
	for shot: Dictionary in (target.pattern["bullets"] as Array):
		if target.ammo <= 0:
			return
		var kind: Dictionary = data.patterns["kinds"][shot["kind"]]
		var velocity: Array[float] = SimPattern.velocity(kind["flight"], float(shot["speed"]), target.x, target.y, ship.x, ship.y)
		var bullet: SimBullet = SimBullet.new()
		bullet.kind = shot["kind"]
		bullet.x = target.x
		bullet.y = target.y
		bullet.vx = velocity[0]
		bullet.vy = velocity[1]
		bullet.hw = float(kind["hit"][0])
		bullet.hh = float(kind["hit"][1])
		if enemy_bullets.add(bullet):
			target.ammo -= 1


func _fly_bullets() -> void:
	for pool: SimPool in [player_bullets, enemy_bullets]:
		for bullet: SimBullet in pool.items:
			bullet.move()
			if SimTopDown.off_field(bullet.x, bullet.y, SimTopDown.BULLET_PAST):
				bullet.alive = false


func _hits() -> void:
	for bullet: SimBullet in player_bullets.items:
		if not bullet.alive:
			continue
		for target: SimTarget in targets.items:
			if target.alive and SimCollide.boxes(bullet.x, bullet.y, bullet.hw, bullet.hh, target.x, target.y, target.hw, target.hh):
				bullet.alive = false
				if target.take(bullet.damage):
					kills += 1
					events.add(tick, "kill", [target.type, bullet.gun])
				break
	if ship.invulnerable > 0:
		return
	for bullet: SimBullet in enemy_bullets.items:
		if bullet.alive and SimCollide.boxes(bullet.x, bullet.y, bullet.hw, bullet.hh, ship.x, ship.y, ship.hw, ship.hh):
			bullet.alive = false
			_ship_hit(bullet.kind)
			return
	for target: SimTarget in targets.items:
		if target.alive and SimCollide.boxes(target.x, target.y, target.hw, target.hh, ship.x, ship.y, ship.hw, ship.hh):
			target.alive = false
			kills += 1
			events.add(tick, "kill", [target.type, "ram"])
			_ship_hit(target.type)
			return


func _ship_hit(by: String) -> void:
	hits += 1
	if ship.shields <= 0:
		events.add(tick, "hit", [by, ship.form, 0])
		ship.alive = false
		_end("failed")
		return
	ship.shields -= 1
	ship.invulnerable = int(_hull.get("invulnerable_ticks", 0))
	events.add(tick, "hit", [by, ship.form, ship.shields])
