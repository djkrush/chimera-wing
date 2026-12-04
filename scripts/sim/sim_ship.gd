class_name SimShip
extends RefCounted
## The player's ship. It is not a target: enemy bullets and bodies are tested against its box.

var hull: String = ""
var form: String = ""
## The forms this hull can take, in changing order.
var forms: Array[String] = []
var x: float = 0.0
var y: float = 0.0
var hw: float = 1.0
var hh: float = 1.0
var speed: float = 0.0
## Hits it can still survive; a hit at zero fails the mission.
var shields: int = 0
## Ticks of invulnerability left.
var invulnerable: int = 0
## Ticks until the gun may fire again.
var wait: int = 0
## For the drawing and the sound: which way it moved across this tick (-1, 0, 1) and whether it fired.
var moved_across: int = 0
var fired: bool = false
var alive: bool = true
## Armor plates: whole ones now, the most it carries, and the ticks until the next broken one is whole again.
var plates: int = 0
var plates_max: int = 0
var mend: int = 0
## Uses of the special left, the ticks until it may be used again, and whether a press was refused this tick.
var specials: int = 0
var special_wait: int = 0
var special_denied: bool = false


## The form after this one, or this one when the hull has no other.
func next_form() -> String:
	var at: int = forms.find(form)
	if at < 0 or forms.size() < 2:
		return form
	return forms[(at + 1) % forms.size()]
