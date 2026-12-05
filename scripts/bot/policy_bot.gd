class_name PolicyBot
extends RefCounted
## A simple player that sees only what a player could: the ship, the targets and the bullets. It steps away from
## whatever will touch it soon, otherwise lines up on the nearest target ahead, and holds fire. One tick in eight
## it repeats its last input, as a hand would. It changes form by the role table: Battloid for a heavy target,
## Guardian for a crowd, otherwise Fighter. Down to its last shield with a hit coming, it uses the special. Its numbers are compared between builds, never read as
## a person's.

const LOOK_AHEAD: int = 30
const GROW: float = 3.0
const HOME_FORWARD: float = 28.0
const SLOPPY_ONE_IN: int = 8
## The role table as the bot reads it: this many targets on the field are a crowd; a target that started with
## this many hit points is heavy, however hurt it is.
const CROWD: int = 3
const HEAVY_HP: int = 16
## Ticks it stays in a form before it will change again.
const DWELL: int = 45
## It uses the special when a hit is coming and it has this many shields or fewer.
const SPECIAL_AT: int = 1
## As a Battloid it closes to this far below a heavy target, and no further up the field than the limit.
const CLOSE: float = 70.0
const CLOSE_LIMIT: float = 120.0

var rng: SimRng
var last: int = 0
var _since_change: int = DWELL


func _init(start: int = 1) -> void:
	rng = SimRng.new(start)


## The input for the simulation's next tick.
func next(sim: Simulation) -> int:
	if rng.below(SLOPPY_ONE_IN) == 0:
		return last
	var ship: SimShip = sim.ship
	var out: int = SimInput.FIRE
	var dodge: int = _dodge(sim)
	if dodge != 0:
		out |= SimInput.RIGHT if dodge > 0 else SimInput.LEFT
	elif not sim.pickups.is_empty() and ship.shields < sim.shields_max and absf(sim.pickups[0].x - ship.x) > 2.0:
		# An item that would give a shield back: go under it and let it come down.
		out |= SimInput.RIGHT if sim.pickups[0].x > ship.x else SimInput.LEFT
	else:
		var target: SimTarget = _nearest_ahead(sim)
		if target != null and target.x - ship.x > 2.0:
			out |= SimInput.RIGHT
		elif target != null and target.x - ship.x < -2.0:
			out |= SimInput.LEFT
	var home: float = home_row(sim)
	if ship.y > home + 2.0:
		out |= SimInput.DOWN
	elif ship.y < home - 2.0:
		out |= SimInput.UP
	if dodge != 0 and ship.shields <= SPECIAL_AT and ship.specials > 0 and not SimInput.held(last, SimInput.SPECIAL):
		out |= SimInput.SPECIAL
	_since_change += 1
	var want: String = wanted_form(sim)
	if want != ship.form and ship.forms.has(want) and _since_change >= DWELL and not SimInput.held(last, SimInput.TRANSFORM):
		out |= SimInput.TRANSFORM
		if ship.next_form() == want:
			_since_change = 0
	last = out
	return out


## The row the bot holds: its home row, or as a Battloid closing to CLOSE below a heavy target, since the Battloid's
## job is focused fire and one of its guns is short-ranged.
static func home_row(sim: Simulation) -> float:
	var back: bool = sim.ship.facing < 0
	var home: float = HOME_FORWARD
	if sim.ship.form == "battloid":
		for target: SimTarget in sim.targets.items:
			var ahead: float = SimTopDown.FORWARD - target.y if back else target.y
			if target.hp_max >= HEAVY_HP and ahead <= SimTopDown.FORWARD:
				home = clampf(ahead - CLOSE, HOME_FORWARD, CLOSE_LIMIT)
				break
	# Flying back over a hull it faces down the field, so its row is as far from the top as it was from the foot.
	return SimTopDown.FORWARD - home if back else home


## The form the role table calls for with what is on the field now.
static func wanted_form(sim: Simulation) -> String:
	var on_field: int = 0
	var heavy: bool = false
	for target: SimTarget in sim.targets.items:
		if target.y > SimTopDown.FORWARD:
			continue
		on_field += 1
		heavy = heavy or target.hp_max >= HEAVY_HP
	if heavy:
		return "battloid"
	return "guardian" if on_field >= CROWD else "fighter"


## Ticks until a box moving at a steady speed touches the ship's box grown by GROW (the ship standing still);
## -1 if it will not within LOOK_AHEAD.
static func ticks_to_touch(ship: SimShip, x: float, y: float, vx: float, vy: float, hw: float, hh: float) -> int:
	for k: int in range(1, LOOK_AHEAD + 1):
		if SimCollide.boxes(x + vx * k, y + vy * k, hw, hh, ship.x, ship.y, ship.hw + GROW, ship.hh + GROW):
			return k
	return -1


## Which way to step across: -1 left, 1 right, 0 when nothing threatens.
func _dodge(sim: Simulation) -> int:
	var ship: SimShip = sim.ship
	var soonest: int = LOOK_AHEAD + 1
	var from_x: float = 0.0
	for bullet: SimBullet in sim.enemy_bullets.items:
		var k: int = ticks_to_touch(ship, bullet.x, bullet.y, bullet.vx, bullet.vy, bullet.hw, bullet.hh)
		if k >= 0 and k < soonest:
			soonest = k
			from_x = bullet.x + bullet.vx * k
	for target: SimTarget in sim.targets.items:
		if target.part != "":
			continue
		var vx: float = SimPath.across(target.path, target.age + 1) - SimPath.across(target.path, target.age)
		var vy: float = SimPath.forward(target.path, target.age + 1) - SimPath.forward(target.path, target.age)
		var k: int = ticks_to_touch(ship, target.x, target.y, vx, vy, target.hw, target.hh)
		if k >= 0 and k < soonest:
			soonest = k
			from_x = target.x + vx * k
	if soonest > LOOK_AHEAD:
		return 0
	var away: int = -1 if from_x >= ship.x else 1
	if ship.x < 24.0:
		away = 1
	elif ship.x > SimTopDown.ACROSS - 24.0:
		away = -1
	return away


func _nearest_ahead(sim: Simulation) -> SimTarget:
	var best: SimTarget = null
	var best_distance: float = INF
	for target: SimTarget in sim.targets.items:
		if (target.y - sim.ship.y) * sim.ship.facing <= 0.0 or target.protected:
			continue
		var distance: float = absf(target.x - sim.ship.x) + absf(target.y - sim.ship.y) * 0.5
		if distance < best_distance:
			best = target
			best_distance = distance
	return best
