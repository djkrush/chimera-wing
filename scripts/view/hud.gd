class_name Hud
extends Node2D
## The HUD: shields, and the words for pause, clear and failure. It reads the simulation and never changes it.

const SHIELDS: String = "SHIELDS %d"
const PAUSE: String = "PAUSE"
const CLEARED: String = "STAGE CLEAR"
const FAILED: String = "MISSION FAILED"
const AGAIN: String = "PRESS FIRE"
const FAULT: String = "DATA FAULT: SEE THE LOG"
const SAVED: String = "RECORDING SAVED"
## Every text the HUD can show, for the test that each fits the screen and the font.
const TEXTS: Array[String] = [SHIELDS, PAUSE, CLEARED, FAILED, AGAIN, FAULT, SAVED]

var text: BitmapText = BitmapText.new()
var sim: Simulation = null
var paused: bool = false
var fault: bool = false
## Ticks left to show the "saved" note.
var note_ticks: int = 0


func _draw() -> void:
	if fault:
		text.draw_centered(self, FAULT, 128, 100)
		return
	if sim == null:
		return
	text.draw(self, SHIELDS % sim.ship.shields, 8, 6)
	if note_ticks > 0:
		text.draw_centered(self, SAVED, 128, 206)
	if sim.ended:
		text.draw_centered(self, CLEARED if sim.result == "cleared" else FAILED, 128, 92)
		text.draw_centered(self, AGAIN, 128, 112)
	elif paused:
		text.draw_centered(self, PAUSE, 128, 100)
