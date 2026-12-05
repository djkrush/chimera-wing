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
var spawned: int = 0
var most_bullets: int = 0
var form_ticks: Dictionary = {"fighter": 0, "guardian": 0, "battloid": 0}

## The gun each form is flown with on this flight: form -> gun id.
var loadout: Dictionary = {}
## For the drawing: where a blast went off this tick, each [across, forward, radius]; and where something was
## hurt and not destroyed, each [across, forward].
var blasts: Array = []
var struck: Array = []
## Where a shot stopped on a protected boss part this tick, each [across, forward].
var blocked: Array = []
## Points of everything destroyed by a gun or the special.
var score: int = 0
## The stage's boss once it has started; null before, and always when the flight is without it.
var boss: SimBoss = null
## The boss this flight is flown with: its id, or "" for none.
var boss_id: String = ""
## Pixels a tick the ground goes back (a side-view stage's `scroll`; 0 where there is none).
var scroll: float = 0.0

## The rule set this flight is flown by (the stage's `mode`).
var mode: SimMode = SimMode.new()

var _mode: String = ""
var _hull: Dictionary = {}
var _before: int = 0
var _special: Dictionary = {}
## Places in the target pool kept for the boss's parts.
## Items on the field, left by destroyed groups; and the shields the flight started with, the most it can hold.
var pickups: Array[SimPickup] = []
var shields_max: int = 0
## Planes destroyed so far in each group that pays a bonus, by its timeline entry.
var _group_kills: Dictionary = {}
var _reserve: int = 0


## `p_data` must have no problems for `hull_id` (SimData.problems). `shields` of 0 or more overrides the hull's.
## `picks` names a gun for any form (form -> gun id); a form without a pick the hull lists flies its first gun.
## A stage with a boss is flown with it unless `with_boss` is false.
func _init(p_data: SimData, p_rng: SimRng, hull_id: String = "chimera", shields: int = -1, picks: Dictionary = {}, with_boss: bool = true) -> void:
	data = p_data
	rng = p_rng
	stage = SimStage.new(data.stage)
	_mode = data.stage.get("mode", "")
	mode = SimMode.of(_mode)
	scroll = float(data.stage.get("scroll", 0))
	_hull = data.hulls.get(hull_id, {})
	var caps: Dictionary = data.stage.get("caps", {})
	player_bullets = SimPool.new(int(caps.get("player", 0)))
	enemy_bullets = SimPool.new(int(caps.get("enemy", 0)))
	targets = SimPool.new(int(caps.get("targets", 0)))
	ship.hull = hull_id
	ship.forms = data.forms_of(hull_id)
	ship.x = mode.start_x
	ship.y = mode.start_y
	ship.shields = shields if shields >= 0 else int(_hull.get("shields", 0))
	shields_max = ship.shields
	loadout = data.loadout(hull_id, picks)
	_special = _hull.get("special", {})
	ship.specials = int(_special.get("uses", 0))
	_take_form(ship.forms[0] if not ship.forms.is_empty() else "")
	boss_id = data.boss_id() if with_boss else ""
	_reserve = (data.boss_def().get("parts", {}) as Dictionary).size() if boss_id != "" else 0
	events.add(0, "stage_start", [data.stage_id, _mode, rng.state, hull_id, _gun_or_dash("fighter"),
			_gun_or_dash("guardian"), _gun_or_dash("battloid"), ship.shields, boss_id if boss_id != "" else "-"])


## The gun a form is flown with on this flight; "" when the hull has none for it.
func gun_of(form: String) -> String:
	return loadout.get(form, "")


func _gun_or_dash(form: String) -> String:
	var gun: String = gun_of(form)
	return gun if gun != "" else "-"


func _take_form(form: String) -> void:
	ship.form = form
	ship.charge = 0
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
	blocked.clear()
	var now: int = SimInput.clean(record)
	_spawn()
	_fly_ship(now)
	_fly_targets()
	_fly_bullets()
	_hits()
	if not pickups.is_empty():
		_fly_pickups()
	player_bullets.sweep()
	enemy_bullets.sweep()
	targets.sweep()
	most_bullets = maxi(most_bullets, player_bullets.size() + enemy_bullets.size())
	if not ended and boss_id == "" and stage.cleared(tick, targets.size()):
		_end("cleared")
	if not ended and boss != null and boss.done:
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
	events.add(tick, "stage_end", [how, tick, hits, kills, spawned, score])


func _spawn() -> void:
	for due: Dictionary in stage.spawns_at(tick):
		_add_target(due)
	if boss_id != "" and boss == null and stage.cleared(tick, targets.size()):
		_start_boss()


## One new plane from a spawn record ({type, x, y, path, pattern, mirror, group, launch}). A full pool refuses it.
func _add_target(due: Dictionary) -> void:
	# A boss's parts always have room: nothing else may fill the places kept for them.
	if not targets.has_room(1 + _reserve):
		targets.refused += 1
		return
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
	target.flip = -1.0 if due.get("mirror", false) else 1.0
	target.group = int(due.get("group", -1))
	target.launch = due.get("launch", {})
	var curve: String = target.path.get("curve", "line")
	if curve == "ground":
		target.y = mode.ground + target.hh
	elif curve == "seek":
		var heading: Array = target.path["heading"]
		var length: float = sqrt(float(heading[0]) * float(heading[0]) + float(heading[1]) * float(heading[1]))
		target.vx = float(heading[0]) / length * float(target.path["speed"])
		target.vy = float(heading[1]) / length * float(target.path["speed"])
	if due["pattern"] != "":
		target.pattern = data.patterns["patterns"][due["pattern"]]
		target.first_fire = SimPattern.first_fire(target.pattern, rng)
	if targets.add(target):
		spawned += 1
		events.add(tick, "spawn", [target.type, roundi(target.x), roundi(target.y)])


## The boss starts flying in; its parts take their places in the target list, protected until it arrives.
func _start_boss() -> void:
	boss = SimBoss.new(boss_id, data.boss_def(), mode)
	var programs: Dictionary = data.bosses.get("programs", {})
	var parts: Dictionary = boss.def.get("parts", {})
	for part_id: String in parts:
		var part: Dictionary = parts[part_id]
		var target: SimTarget = SimTarget.new()
		target.type = boss_id
		target.part = part_id
		target.start_x = float(part["at"][0])
		target.start_y = float(part["at"][1])
		target.x = boss.x + target.start_x
		target.y = boss.y + target.start_y
		target.hp = int(part["hp"])
		target.hp_max = target.hp
		target.hw = float(part["hit"][0])
		target.hh = float(part["hit"][1])
		target.points = int(part.get("points", 0))
		target.program = programs.get(part.get("program", ""), {})
		target.offset = int(part.get("offset", 0))
		for other: Variant in (part.get("waits_on", []) as Array):
			target.waits_on.append(String(other))
		target.optional = bool(part.get("optional", false))
		target.bonus = part.get("bonus", {})
		target.launch = part.get("launch", {})
		target.protected = true
		targets.add(target)
		boss.parts.append(target)
	events.add(tick, "boss_start", [boss_id])


## The boss flies; each part that can fires the steps its program has on this tick. While it breaks up nothing
## fires, and when that is over the stage is cleared.
func _fly_boss() -> void:
	if boss.dying >= 0:
		boss.dying -= 1
		if boss.dying < 0:
			boss.done = true
		elif boss.flown():
			boss.move()
		return
	boss.move()
	if boss.turn_began:
		# The hull's end has gone by: the field is cleared of its fire and the ship comes about to fly back over it.
		for bullet: SimBullet in enemy_bullets.items:
			bullet.alive = false
		ship.come_about(int((boss.def["pass"] as Dictionary)["turn_ticks"]))
	if boss.pass_began:
		events.add(tick, "boss_pass", [boss.id, boss.passes])
	if not boss.holding():
		return
	for part: SimTarget in boss.parts:
		# A part that launches (a lift): by the boss's clock, and only while few enough planes are up.
		if part.alive and not part.protected and not part.launch.is_empty():
			var since: int = boss.clock - int(part.launch.get("first", 0))
			if since >= 0 and since % maxi(1, int(part.launch.get("every", 1))) == 0 and _planes_up() < int(part.launch.get("max_up", 99)):
				_launch(part)
		if not part.alive or part.protected or part.program.is_empty():
			continue
		for due: Array in SimBoss.steps_due(part.program, part.offset, boss.clock):
			var step: Dictionary = due[0]
			if not boss.may_fire(part, step, mode.along(ship.x, ship.y), ship.facing):
				continue
			var kind: Dictionary = data.patterns["kinds"][step["kind"]]
			for velocity: Array in SimBoss.volley_along(mode.axis, step, part.x, part.y, ship.x, ship.y, due[1]):
				var bullet: SimBullet = SimBullet.new()
				bullet.kind = step["kind"]
				bullet.x = part.x
				bullet.y = part.y
				bullet.vx = velocity[0]
				bullet.vy = velocity[1]
				bullet.hw = float(kind["hit"][0])
				bullet.hh = float(kind["hit"][1])
				enemy_bullets.add(bullet)


## The last part is gone: every enemy bullet is removed and the boss breaks up; the ship cannot be hit meanwhile.
func _boss_beaten() -> void:
	events.add(tick, "boss_end", [boss.id, boss.clock])
	var par: Dictionary = boss.def.get("passes_bonus", {})
	if not par.is_empty() and boss.passes <= int(par.get("par", 0)):
		score += int(par.get("points", 0))
		events.add(tick, "bonus", ["PASSES", int(par.get("points", 0))])
	for bullet: SimBullet in enemy_bullets.items:
		bullet.alive = false
	# What is left goes with it: a part that was not needed, and any plane it launched.
	for target: SimTarget in targets.items:
		if target.alive and (target.part == "" or target.optional):
			target.alive = false
	boss.dying = int(boss.def.get("dying_ticks", 0))
	if ship.facing < 0 and ship.turn == 0:
		# Beaten on a pass flown back: the ship comes about once more, to leave the way it came.
		ship.come_about(mini(int((boss.def.get("pass", {}) as Dictionary).get("turn_ticks", 1)), maxi(1, boss.dying)))
	ship.invulnerable = maxi(ship.invulnerable, boss.dying + 1)


func _fly_ship(now: int) -> void:
	ship.fired = false
	if ship.invulnerable > 0:
		ship.invulnerable -= 1
	if ship.wait > 0:
		ship.wait -= 1
	if ship.turn > 0:
		# Coming about: it can still slide on the axis it does not face along; everything else waits.
		form_ticks[ship.form] = int(form_ticks.get(ship.form, 0)) + 1
		ship.special_denied = false
		var slid: Array[float] = mode.move(ship.x, ship.y, now, ship.speed)
		if mode.axis == 1:
			ship.x = slid[0]
		else:
			ship.y = slid[1]
		ship.moved_across = SimInput.across(now)
		ship.turn_step()
		ship.charge = 0
		return
	# R takes the form after this one (Fighter, Guardian, Battloid), L the one before; R wins when both go down.
	var to: String = ship.form
	if SimInput.pressed(now, _before, SimInput.TRANSFORM):
		to = ship.next_form()
	elif SimInput.pressed(now, _before, SimInput.TRANSFORM_BACK):
		to = ship.prev_form()
	if to != ship.form:
		_take_form(to)
		events.add(tick, "form", [ship.form])
	form_ticks[ship.form] = int(form_ticks.get(ship.form, 0)) + 1
	ship.special_denied = false
	if ship.special_wait > 0:
		ship.special_wait -= 1
	if SimInput.pressed(now, _before, SimInput.SPECIAL) and ship.special_wait == 0 and not _special.is_empty():
		_use_special()
	var at: Array[float] = mode.move(ship.x, ship.y, now, ship.speed)
	ship.x = at[0]
	ship.y = at[1]
	ship.moved_across = SimInput.across(now)
	# A gun with `charge`: fire starts it charging, and it then charges by itself and fires when full, held or not;
	# with fire held it starts again at once, so it fires every `charge` ticks. Other guns fire as soon as their
	# wait is over.
	ship.charge_full = _charge_ticks()
	if ship.charge_full == 0:
		ship.charge = 0
		if SimInput.held(now, SimInput.FIRE) and ship.wait == 0:
			_fire_gun()
		return
	if ship.charge > 0:
		ship.charge = mini(ship.charge + 1, ship.charge_full)
	elif SimInput.held(now, SimInput.FIRE):
		ship.charge = 1
	if ship.charge >= ship.charge_full and ship.wait == 0:
		_fire_gun()
		ship.charge = 0


## The ticks the gun in hand must charge before it fires; 0 for a gun that does not charge.
func _charge_ticks() -> int:
	var gun_id: String = gun_of(ship.form)
	return int((data.guns[gun_id][_mode] as Dictionary).get("charge", 0)) if gun_id != "" else 0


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
		if target.alive and not target.protected and not mode.off_field(target.x, target.y, 0.0):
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
		# A gun's pairs are in the mode's own space; facing turns them about the axis the ship faces along.
		var face_x: float = float(ship.facing) if mode.axis == 0 else 1.0
		var face_y: float = float(ship.facing) if mode.axis == 1 else 1.0
		bullet.x = ship.x + float(shot["from"][0]) * face_x
		bullet.y = ship.y + float(shot["from"][1]) * face_y
		bullet.vx = float(shot["velocity"][0]) * face_x
		bullet.vy = float(shot["velocity"][1]) * face_y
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
	if boss != null:
		_fly_boss()
	var launching: Array[SimTarget] = []
	for target: SimTarget in targets.items:
		target.age += 1
		if target.part != "":
			continue
		var curve: String = target.path.get("curve", "line")
		if curve == "ground":
			# A machine on the ground goes back with the scroll, less what it drives forward.
			target.x = target.start_x - (scroll - float(target.path.get("drive", 0))) * target.age
			target.y = mode.ground + target.hh
		elif curve == "seek":
			_seek(target)
		elif mode.axis == 1:
			target.x = target.start_x + target.flip * SimPath.across(target.path, target.age)
			target.y = target.start_y + SimPath.forward(target.path, target.age)
		else:
			# Side view: a path's pair is (forward, up), and a mirrored path is flipped top to bottom.
			var weave: float = SimPath.sway(target.path, target.age)
			target.x = target.start_x + SimPath.across(target.path, target.age) - weave
			target.y = target.start_y + target.flip * (SimPath.forward(target.path, target.age) + weave)
		if mode.off_field(target.x, target.y, SimMode.TARGET_PAST):
			target.alive = false
			continue
		if target.ammo > 0 and SimPattern.due(target.pattern, target.first_fire, target.age):
			_fire_pattern(target)
		if not target.launch.is_empty() and _launch_due(target):
			launching.append(target)
	for target: SimTarget in launching:
		_launch(target)


## A missile that seeks: for its first ticks it turns toward the ship, by no more than its turn a tick; then straight.
func _seek(target: SimTarget) -> void:
	if target.age <= int(target.path.get("ticks", 0)):
		var want: float = atan2(ship.y - target.y, ship.x - target.x)
		var now: float = atan2(target.vy, target.vx)
		var turn: float = clampf(wrapf(want - now, -PI, PI), -float(target.path["turn"]), float(target.path["turn"]))
		var speed: float = float(target.path["speed"])
		target.vx = cos(now + turn) * speed
		target.vy = sin(now + turn) * speed
	target.x += target.vx
	target.y += target.vy
	if mode.grounded(target.y):
		target.alive = false


func _launch_due(target: SimTarget) -> bool:
	var since: int = target.age - int(target.launch.get("first", 0))
	if since < 0 or since % maxi(1, int(target.launch.get("every", 1))) != 0 or target.launched >= int(target.launch.get("limit", 0)):
		return false
	return not target.launch.has("max_up") or _planes_up() < int(target.launch["max_up"])


## How many targets that are not a boss's parts are on the field.
func _planes_up() -> int:
	var out: int = 0
	for other: SimTarget in targets.items:
		if other.alive and other.part == "":
			out += 1
	return out


## A plane launches its planes: `count` of them from where it is, `spread` pixels apart, every other one mirrored.
func _launch(target: SimTarget) -> void:
	var count: int = int(target.launch.get("count", 1))
	for i: int in count:
		if target.launched >= int(target.launch.get("limit", 0)):
			return
		target.launched += 1
		_add_target({"type": target.launch["spawn"], "x": target.x + (float(i) - float(count - 1) / 2.0) * float(target.launch.get("spread", 0)),
				"y": target.y, "path": target.launch["path"], "pattern": target.launch.get("pattern", ""), "mirror": i % 2 == 1})


func _fire_pattern(target: SimTarget) -> void:
	for shot: Dictionary in SimPattern.volley(target.pattern, target.first_fire, target.age):
		if target.ammo <= 0:
			return
		var kind: Dictionary = data.patterns["kinds"][shot["kind"]]
		# `side` starts a shot to one side of the target: across in top-down, up in side view.
		var from_x: float = target.x + (float(shot.get("side", 0)) if mode.axis == 1 else 0.0)
		var from_y: float = target.y + (float(shot.get("side", 0)) if mode.axis == 0 else 0.0)
		var velocity: Array[float] = SimPattern.turned(SimPattern.velocity_along(mode.axis, kind["flight"], float(shot["speed"]), from_x, from_y,
				ship.x, ship.y), float(shot.get("turn", 0)))
		var bullet: SimBullet = SimBullet.new()
		bullet.kind = shot["kind"]
		bullet.x = from_x
		bullet.y = from_y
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
			if mode.off_field(bullet.x, bullet.y, SimMode.BULLET_PAST):
				bullet.alive = false
			elif mode.grounded(bullet.y):
				# The ground stops a shot of either side; a blast goes off there.
				_end_bullet(bullet)
			elif bullet.spent():
				_end_bullet(bullet)


## Damage to a target at a point: a kill is an event; a target that survives is marked for the drawing.
## A protected boss part takes nothing: the shot is marked as stopped there. A part destroyed is a `boss_part`
## event, not a kill, and the last one beats the boss.
func _hurt(target: SimTarget, amount: int, by: String, x: float, y: float) -> void:
	if target.protected:
		blocked.append([x, y])
		return
	if not target.take(amount):
		struck.append([x, y])
		target.hurt_at = tick
		return
	score += target.points
	if target.part == "":
		kills += 1
		events.add(tick, "kill", [target.type, by])
		if target.group >= 0:
			_group_kill(target.group, target.x, target.y)
		return
	events.add(tick, "boss_part", [target.type, target.part, by])
	if not target.bonus.is_empty() and boss != null and boss.all_gone(target.bonus.get("after", [])):
		score += int(target.bonus.get("points", 0))
		events.add(tick, "bonus", [target.bonus.get("name", "bonus"), int(target.bonus.get("points", 0))])
	if boss != null and boss.left() == 0 and not boss.beaten():
		_boss_beaten()


## A plane of a group that pays a bonus was destroyed: the bonus is paid when every plane of the group has been.
func _group_kill(group: int, x: float, y: float) -> void:
	_group_kills[group] = int(_group_kills.get(group, 0)) + 1
	var entry: Dictionary = stage.timeline[group]
	if int(_group_kills[group]) == int(entry.get("count", 1)):
		var bonus: Dictionary = entry["bonus"]
		score += int(bonus.get("points", 0))
		events.add(tick, "bonus", [bonus.get("name", "bonus"), int(bonus.get("points", 0))])
		if bonus.has("drop"):
			var pickup: SimPickup = SimPickup.new()
			pickup.kind = bonus["drop"]
			pickup.x = x
			pickup.y = y
			pickups.append(pickup)
			events.add(tick, "drop", [pickup.kind, roundi(x), roundi(y)])


## Items drift back along the axis the ship faces; the ship takes one by touching it.
func _fly_pickups() -> void:
	var kept: Array[SimPickup] = []
	for pickup: SimPickup in pickups:
		if mode.axis == 1:
			pickup.y -= SimPickup.FALL
		else:
			pickup.x -= SimPickup.FALL
		if ship.alive and SimCollide.boxes(pickup.x, pickup.y, SimPickup.HALF, SimPickup.HALF, ship.x, ship.y, ship.hw, ship.hh):
			if pickup.kind == "shield":
				ship.shields = mini(ship.shields + 1, shields_max)
			events.add(tick, "pickup", [pickup.kind, ship.shields])
		elif not mode.off_field(pickup.x, pickup.y, SimMode.TARGET_PAST):
			kept.append(pickup)
	pickups = kept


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
	# The busiest loop of a tick (100 bullets against 40 targets): the box test of SimCollide.boxes is written out
	# here, and a bullet's list of targets already hurt is asked only when it has any. The rule is unchanged.
	var target_items: Array = targets.items
	for bullet: SimBullet in player_bullets.items:
		if not bullet.alive:
			continue
		var bx: float = bullet.x
		var by: float = bullet.y
		var bw: float = bullet.hw
		var bh: float = bullet.hh
		var pierced: bool = not bullet.hurt.is_empty()
		for target: SimTarget in target_items:
			if not target.alive:
				continue
			if absf(bx - target.x) < bw + target.hw and absf(by - target.y) < bh + target.hh:
				if pierced and bullet.hurt.has(target):
					continue
				_hurt(target, bullet.damage, bullet.gun, bx, clampf(by, target.y - target.hh, target.y + target.hh))
				bullet.pierce -= 1
				if bullet.pierce <= 0:
					_end_bullet(bullet)
					break
				bullet.hurt.append(target)
				pierced = true
	if ship.invulnerable > 0:
		return
	for bullet: SimBullet in enemy_bullets.items:
		if bullet.alive and SimCollide.boxes(bullet.x, bullet.y, bullet.hw, bullet.hh, ship.x, ship.y, ship.hw, ship.hh):
			bullet.alive = false
			_ship_hit(bullet.kind)
			return
	for target: SimTarget in targets.items:
		# The ship flies over a boss: its parts do not ram.
		if target.alive and target.part == "" and SimCollide.boxes(target.x, target.y, target.hw, target.hh, ship.x, ship.y, ship.hw, ship.hh):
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
