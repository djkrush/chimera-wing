class_name PolicyBot
extends RefCounted
## A simple player that sees only what a player could: the ship, the targets and the bullets. It steps away from
## whatever will touch it soon, otherwise lines up on the nearest target ahead, and holds fire. One tick in eight
## it repeats its last input, as a hand would. It changes form by the role table: Guardian for a ground target or
## a crowd, Battloid for a heavy target, otherwise Fighter. Its numbers are compared between builds, never read as
## a person's.

const LOOK_AHEAD: int = 30
const GROW: float = 3.0
const HOME_FORWARD: float = 28.0
const SLOPPY_ONE_IN: int = 8
## The role table as the bot reads it: this many targets on the field are a crowd; this many hit points are heavy.
const CROWD: int = 3
const HEAVY_HP: int = 16
## Ticks it stays in a form before it will change again.
const DWELL: int = 45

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
	else:
		var target: SimTarget = _nearest_ahead(sim)
		if target != null and target.x - ship.x > 2.0:
			out |= SimInput.RIGHT
		elif target != null and target.x - ship.x < -2.0:
			out |= SimInput.LEFT
	if ship.y > HOME_FORWARD + 2.0:
		out |= SimInput.DOWN
	elif ship.y < HOME_FORWARD - 2.0:
		out |= SimInput.UP
	_since_change += 1
	var want: String = wanted_form(sim)
	if want != ship.form and ship.forms.has(want) and _since_change >= DWELL and not SimInput.held(last, SimInput.TRANSFORM):
		out |= SimInput.TRANSFORM
		if ship.next_form() == want:
			_since_change = 0
	last = out
	return out


## The form the role table calls for with what is on the field now.
static func wanted_form(sim: Simulation) -> String:
	var on_field: int = 0
	var heavy: bool = false
	for target: SimTarget in sim.targets.items:
		if target.y > SimTopDown.FORWARD:
			continue
		if target.layer == "ground":
			return "guardian"
		on_field += 1
		heavy = heavy or target.hp >= HEAVY_HP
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
		if target.y <= sim.ship.y:
			continue
		var distance: float = absf(target.x - sim.ship.x) + (target.y - sim.ship.y) * 0.5
		if distance < best_distance:
			best = target
			best_distance = distance
	return best
