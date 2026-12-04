class_name Simulation
extends RefCounted
## The simulation: plain objects that advance one tick from one input record and nothing else. It never reads the
## keyboard, the clock, the screen or a file. The order of a tick is docs/designs/phase-d.md section 2; the ship's
## forms, guns and armor are docs/designs/phase-e.md.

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
## Hits a plate took in place of a shield; not counted in `hits`.
var armor_hits: int = 0
var spawned: int = 0
var most_bullets: int = 0
var form_ticks: Dictionary = {"fighter": 0, "guardian": 0, "battloid": 0}

## The gun each form is flown with on this flight: form -> gun id.
var loadout: Dictionary = {}
## For the drawing: where a blast went off this tick, each [across, forward, radius]; and where something was
## hurt and not destroyed, each [across, forward].
var blasts: Array = []
var struck: Array = []

var _mode: String = ""
var _hull: Dictionary = {}
var _before: int = 0
var _special: Dictionary = {}


## `p_data` must have no problems for `hull_id` (SimData.problems). `shields` of 0 or more overrides the hull's.
## `picks` names a gun for any form (form -> gun id); a form without a pick the hull lists flies its first gun.
func _init(p_data: SimData, p_rng: SimRng, hull_id: String = "chimera", shields: int = -1, picks: Dictionary = {}) -> void:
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
	ship.plates_max = int((_hull.get("armor", {}) as Dictionary).get("plates", 0))
	ship.plates = ship.plates_max
	loadout = data.loadout(hull_id, picks)
	_special = _hull.get("special", {})
	ship.specials = int(_special.get("uses", 0))
	_take_form(ship.forms[0] if not ship.forms.is_empty() else "")
	events.add(0, "stage_start", [data.stage_id, _mode, rng.state, hull_id, _gun_or_dash("fighter"),
			_gun_or_dash("guardian"), _gun_or_dash("battloid"), ship.shields])


## The gun a form is flown with on this flight; "" when the hull has none for it.
func gun_of(form: String) -> String:
	return loadout.get(form, "")


func _gun_or_dash(form: String) -> String:
	var gun: String = gun_of(form)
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
	blasts.clear()
	struck.clear()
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
		target.hp_max = target.hp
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
	if ship.mend > 0:
		ship.mend -= 1
		if ship.mend == 0 and ship.plates < ship.plates_max:
			ship.plates += 1
			if ship.plates < ship.plates_max:
				ship.mend = int((_hull.get("armor", {}) as Dictionary).get("mend_ticks", 0))
	if SimInput.pressed(now, _before, SimInput.TRANSFORM) and ship.next_form() != ship.form:
		_take_form(ship.next_form())
		events.add(tick, "form", [ship.form])
	form_ticks[ship.form] = int(form_ticks.get(ship.form, 0)) + 1
	ship.special_denied = false
	if ship.special_wait > 0:
		ship.special_wait -= 1
	if SimInput.pressed(now, _before, SimInput.SPECIAL) and ship.special_wait == 0 and not _special.is_empty():
		_use_special()
	var at: Array[float] = SimTopDown.move(ship.x, ship.y, now, ship.speed)
	ship.x = at[0]
	ship.y = at[1]
	ship.moved_across = SimInput.across(now)
	if SimInput.held(now, SimInput.FIRE) and ship.wait == 0:
		_fire_gun()


## The special, a bomb: every enemy bullet is removed, every target on the field takes its damage, and the ship
## cannot be hit for a while. With none left, the press is refused.
func _use_special() -> void:
	if ship.specials <= 0:
		ship.special_denied = true
		return
	ship.specials -= 1
	ship.special_wait = int(_special.get("wait_ticks", 0))
	ship.invulnerable = maxi(ship.invulnerable, int(_special.get("safe_ticks", 0)))
	var cleared: int = 0
	for bullet: SimBullet in enemy_bullets.items:
		if bullet.alive:
			bullet.alive = false
			cleared += 1
	var hurt: int = 0
	for target: SimTarget in targets.items:
		if target.alive and not SimTopDown.off_field(target.x, target.y, 0.0):
			hurt += 1
			_hurt(target, int(_special.get("damage", 0)), "special", target.x, target.y)
	events.add(tick, "special", [ship.specials, cleared, hurt])


func _fire_gun() -> void:
	var gun_id: String = gun_of(ship.form)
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
		bullet.life = int(shot.get("life", 0))
		bullet.pierce = int(shot.get("pierce", 1))
		var blast: Dictionary = shot.get("blast", {})
		bullet.blast_radius = float(blast.get("radius", 0))
		bullet.blast_damage = int(blast.get("damage", 0))
		var sway: Array = shot.get("sway", [])
		if sway.size() == 3:
			bullet.sway = float(sway[0])
			bullet.sway_ticks = int(sway[1])
			bullet.sway_start = float(sway[2])
		var scatter: float = float(shot.get("scatter", 0))
		if scatter > 0.0:
			# An angle either side of the bullet's line, in thousandths of the scatter, from the play random source.
			var angle: float = (rng.below(2001) - 1000) / 1000.0 * scatter
			var turned_x: float = bullet.vx * cos(angle) + bullet.vy * sin(angle)
			bullet.vy = bullet.vy * cos(angle) - bullet.vx * sin(angle)
			bullet.vx = turned_x
		bullet.launch()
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
			elif bullet.spent():
				_end_bullet(bullet)


## Damage to a target at a point: a kill is an event; a target that survives is marked for the drawing.
func _hurt(target: SimTarget, amount: int, by: String, x: float, y: float) -> void:
	if target.take(amount):
		kills += 1
		events.add(tick, "kill", [target.type, by])
	else:
		struck.append([x, y])


## A bullet that ends on a target or by its life: it is gone, and its blast, if it has one, goes off where it is.
func _end_bullet(bullet: SimBullet) -> void:
	bullet.alive = false
	if bullet.blast_radius <= 0.0:
		return
	blasts.append([bullet.x, bullet.y, bullet.blast_radius])
	for target: SimTarget in targets.items:
		if target.alive and SimCollide.within(bullet.x, bullet.y, bullet.blast_radius, target.x, target.y, target.hw, target.hh):
			_hurt(target, bullet.blast_damage, bullet.gun, target.x, target.y)


func _hits() -> void:
	for bullet: SimBullet in player_bullets.items:
		if not bullet.alive:
			continue
		for target: SimTarget in targets.items:
			if not target.alive or bullet.hurt.has(target):
				continue
			if SimCollide.boxes(bullet.x, bullet.y, bullet.hw, bullet.hh, target.x, target.y, target.hw, target.hh):
				_hurt(target, bullet.damage, bullet.gun, bullet.x, clampf(bullet.y, target.y - target.hh, target.y + target.hh))
				bullet.pierce -= 1
				if bullet.pierce <= 0:
					_end_bullet(bullet)
					break
				bullet.hurt.append(target)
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
	var armor: Dictionary = _hull.get("armor", {})
	if ship.plates > 0 and armor.get("form", "") == ship.form:
		ship.plates -= 1
		if ship.mend == 0:
			ship.mend = int(armor.get("mend_ticks", 0))
		ship.invulnerable = int(_hull.get("invulnerable_ticks", 0))
		armor_hits += 1
		events.add(tick, "armor", [by, ship.form, ship.plates])
		return
	hits += 1
	if ship.shields <= 0:
		events.add(tick, "hit", [by, ship.form, 0])
		ship.alive = false
		_end("failed")
		return
	ship.shields -= 1
	ship.invulnerable = int(_hull.get("invulnerable_ticks", 0))
	events.add(tick, "hit", [by, ship.form, ship.shields])
