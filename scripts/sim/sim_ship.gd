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
## A gun that charges: the ticks it has charged since fire started it (0: not charging), and the ticks it needs.
var charge: int = 0
var charge_full: int = 0
var alive: bool = true
## Uses of the special left, the ticks until it may be used again, and whether a press was refused this tick.
var specials: int = 0
var special_wait: int = 0
var special_denied: bool = false
## Which way it faces and fires: 1 up the field, -1 down it (flying back over a boss's hull).
var facing: int = 1
## Coming about: the ticks left (0 when it is not) and the ticks the whole turn takes. While it comes about it
## stays where it is up the field, and cannot fire or change form.
var turn: int = 0
var turn_whole: int = 1


## It starts to come about, taking `ticks`.
func come_about(ticks: int) -> void:
	turn = maxi(1, ticks)
	turn_whole = turn


## One tick of coming about. On the last tick it faces the other way.
func turn_step() -> void:
	turn -= 1
	if turn == 0:
		facing = -facing


## The form before this one, or this one when the hull has no other.
func prev_form() -> String:
	var at: int = forms.find(form)
	if at < 0 or forms.size() < 2:
		return form
	return forms[(at + forms.size() - 1) % forms.size()]


## The form after this one, or this one when the hull has no other.
func next_form() -> String:
	var at: int = forms.find(form)
	if at < 0 or forms.size() < 2:
		return form
	return forms[(at + 1) % forms.size()]
