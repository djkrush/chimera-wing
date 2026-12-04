class_name Hud
extends Node2D
## The HUD: shields, the form with its gun, the Battloid's armor plate, and the words for pause, clear and failure.
## It reads the simulation and never changes it. Its layout is Phase F's to settle; this is the plain text.

const SHIELDS: String = "SHIELDS %d"
const PAUSE: String = "PAUSE"
const CLEARED: String = "STAGE CLEAR"
const FAILED: String = "MISSION FAILED"
const AGAIN: String = "PRESS FIRE"
const FAULT: String = "DATA FAULT: SEE THE LOG"
const SAVED: String = "RECORDING SAVED"
const ARMOR: String = "ARMOR"
const SPECIAL: String = "SPECIAL %d"
const MENDING: String = "ARMOR IN %d"
const FORMS: Dictionary = {"fighter": "FIGHTER", "guardian": "GUARDIAN", "battloid": "BATTLOID"}
## Every text the HUD can show, for the test that each fits the screen and the font.
const TEXTS: Array[String] = [SHIELDS, PAUSE, CLEARED, FAILED, AGAIN, FAULT, SAVED, ARMOR, MENDING, SPECIAL, "FIGHTER", "GUARDIAN", "BATTLOID"]

var text: BitmapText = BitmapText.new()
var sim: Simulation = null
var paused: bool = false
var fault: bool = false
## The build's stamp (Settings.build_stamp) and whether the game runs from source; shown while paused.
var stamp: Dictionary = {}
var from_source: bool = false
## gun id -> the name shown.
var gun_names: Dictionary = {}
## Ticks left to show the "saved" note.
var note_ticks: int = 0


## The build number as shown: "BUILD A05068D 2026-12-04 05:41", with a + after the commit when the build was made
## from uncommitted changes. From source there is no build.
static func build_line(build: Dictionary, source: bool) -> String:
	if source or String(build.get("commit", "")) == "":
		return "BUILD: FROM SOURCE" if source else "BUILD: NO STAMP"
	return "BUILD %s%s %s" % [String(build["commit"]).to_upper(), "+" if build.get("dirty", false) else "", String(build.get("date", ""))]


## "FIGHTER: TWIN CANNON".
static func form_line(form: String, gun: String, names: Dictionary) -> String:
	return "%s: %s" % [FORMS.get(form, form.to_upper()), names.get(gun, gun.to_upper())]


## The plate: whole, or the seconds until it is; nothing for a hull with no armor.
static func armor_line(ship: SimShip) -> String:
	if ship.plates_max <= 0:
		return ""
	if ship.plates > 0:
		return ARMOR
	return MENDING % ceili(ship.mend / 60.0)


func _draw() -> void:
	if fault:
		text.draw_centered(self, FAULT, 128, 100)
		return
	if sim == null:
		return
	text.draw(self, SHIELDS % sim.ship.shields, 8, 6)
	text.draw(self, form_line(sim.ship.form, sim.gun_of(sim.ship.form), gun_names), 8, 210)
	var plate: String = armor_line(sim.ship)
	text.draw(self, plate, 248 - text.width(plate), 6)
	text.draw(self, SPECIAL % sim.ship.specials, 8, 18)
	if note_ticks > 0:
		text.draw_centered(self, SAVED, 128, 206)
	if sim.ended:
		text.draw_centered(self, CLEARED if sim.result == "cleared" else FAILED, 128, 92)
		text.draw_centered(self, AGAIN, 128, 112)
	elif paused:
		text.draw_centered(self, PAUSE, 128, 100)
		text.draw_centered(self, build_line(stamp, from_source), 128, 120)
