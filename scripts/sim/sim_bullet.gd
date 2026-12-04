class_name SimBullet
extends RefCounted
## One bullet, the player's or an enemy's. Positions are (across, forward) in play space.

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


func move() -> void:
	x += vx
	y += vy
