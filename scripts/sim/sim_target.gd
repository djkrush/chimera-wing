class_name SimTarget
extends RefCounted
## One thing the player can hit: a plane now; ground guns and boss parts later. One take-damage rule for all.

var alive: bool = true
var type: String = ""
var x: float = 0.0
var y: float = 0.0
## Where it spawned; its path is measured from here.
var start_x: float = 0.0
var start_y: float = 0.0
var age: int = 0
var hp: int = 1
## The hit points it spawned with.
var hp_max: int = 1
var hw: float = 1.0
var hh: float = 1.0
var ammo: int = 0
var points: int = 0
var layer: String = "air"
var path: Dictionary = {}
## 1, or -1 when its path is flown mirrored across.
var flip: float = 1.0
## The timeline entry it came from, for a group that pays a bonus when all of it is destroyed; -1 for none.
var group: int = -1
## Planes it launches while it lives ({spawn, count, first, every, limit, path, pattern, spread}), and how many
## it has launched.
var launch: Dictionary = {}
var launched: int = 0
## A steered path's velocity (a missile that seeks).
var vx: float = 0.0
var vy: float = 0.0
## A boss's part that need not be destroyed to beat the boss, and the bonus a part pays when it is destroyed after
## the parts it names ({name, points, after}).
var optional: bool = false
var bonus: Dictionary = {}
var pattern: Dictionary = {}
## The age at which its pattern first fires; -1 with no pattern.
var first_fire: int = -1
## A boss's part: its id within the boss ("" for anything else; then `type` is the boss's id), the program it
## fires by with its offset, and the parts it waits on. While `protected` it cannot be hurt and does not fire.
## For a part, start_x and start_y are its place relative to the boss.
var part: String = ""
var program: Dictionary = {}
var offset: int = 0
var waits_on: Array[String] = []
var protected: bool = false
## The tick it last took a hit it survived (-1: never), for the drawing's flash and the sound.
var hurt_at: int = -1


## Takes damage; true when that destroyed it.
func take(amount: int) -> bool:
	hp -= amount
	if hp <= 0:
		alive = false
	return not alive
