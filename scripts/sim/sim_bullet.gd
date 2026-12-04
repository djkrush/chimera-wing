class_name SimBullet
extends RefCounted
## One bullet, the player's or an enemy's. Positions are (across, forward) in play space. What a player's bullet
## can do beyond flying straight comes from its gun's data (docs/designs/phase-e.md section 5).

var alive: bool = true
var x: float = 0.0
var y: float = 0.0
var vx: float = 0.0
var vy: float = 0.0
## Hit box half sizes.
var hw: float = 1.0
var hh: float = 1.0
var damage: int = 1
## An enemy bullet's kind (`aim`, `straight`); empty for the player's.
var kind: String = ""
## The gun a player's bullet came from; empty for an enemy's.
var gun: String = ""
var age: int = 0
## Ticks it lasts; 0 for as long as it is on the field.
var life: int = 0
## How many targets it can still hurt; it ends on the last. Each target is hurt once.
var pierce: int = 1
## The targets it has already hurt.
var hurt: Array[SimTarget] = []
## True when it can hit a ground target in top-down.
var ground: bool = false
## When it ends on a target or by its life, every target within the radius takes the blast's damage; 0 for none.
var blast_radius: float = 0.0
var blast_damage: int = 0
## A wave: pixels either side of its straight flight, the ticks of one full turn, and where in the turn it starts.
var sway: float = 0.0
var sway_ticks: int = 0
var sway_start: float = 0.0
## The straight flight a wave sways about, and the unit direction across it.
var _line_x: float = 0.0
var _line_y: float = 0.0
var _side_x: float = 0.0
var _side_y: float = 0.0


## Call once after the position and velocity are set, before the first move.
func launch() -> void:
	_line_x = x
	_line_y = y
	var speed: float = sqrt(vx * vx + vy * vy)
	if speed > 0.0:
		_side_x = vy / speed
		_side_y = -vx / speed
	if sway != 0.0 and sway_ticks > 0:
		_place()


func move() -> void:
	age += 1
	if sway == 0.0 or sway_ticks <= 0:
		x += vx
		y += vy
		return
	_line_x += vx
	_line_y += vy
	_place()


func _place() -> void:
	var off: float = sway * sin(TAU * (float(age) / float(sway_ticks) + sway_start))
	x = _line_x + _side_x * off
	y = _line_y + _side_y * off


## True on the tick its life runs out.
func spent() -> bool:
	return life > 0 and age >= life
