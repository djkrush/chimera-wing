class_name Hud
extends Node2D
## The HUD (docs/designs/phase-f.md section 6): a top row with the score and, while a boss lives, its bar; a
## bottom row with the shields, the three forms, the Battloid's plate and the special's uses; and the PAUSE,
## FAILED and CLEAR panels with their choices. It reads the simulation and never changes it. Its marks are plain
## blocks and letters until the HUD's art is approved.

const SCORE: String = "SCORE %07d"
const PAUSE: String = "PAUSE"
const CLEARED: String = "STAGE CLEAR"
const FAILED: String = "MISSION FAILED"
const FAULT: String = "DATA FAULT: SEE THE LOG"
const SAVED: String = "RECORDING SAVED"
const TIME: String = "TIME %d:%02d"
const HITS: String = "HITS TAKEN %d"
const DOWN: String = "SHOT DOWN %d OF %d"
const PERCENT: String = "SHOT DOWN %d%%"
const SHAKE_OFF: String = "SHAKE OFF"
const BONUS: String = "%s BONUS %d"
const BONUS_TICKS: int = 120
const BONUS_Y: int = 36
const FORMS: Dictionary = {"fighter": "FIGHTER", "guardian": "GUARDIAN", "battloid": "BATTLOID"}
const LETTERS: Dictionary = {"fighter": "F", "guardian": "G", "battloid": "B"}
## A panel's choices, as [what it does, the words shown].
const PANELS: Dictionary = {
	"pause": [["resume", "RESUME"], ["restart", "RESTART"], ["music", "MUSIC %d"], ["sound", "SOUND %d"], ["shake", "SHAKE ON"], ["list", "STAGE LIST"]],
	"failed": [["restart", "RETRY"], ["list", "STAGE LIST"]],
	"clear": [["restart", "AGAIN"], ["list", "STAGE LIST"]],
}
## Every text the HUD can show, for the test that each fits the screen and the font.
const TEXTS: Array[String] = [SCORE, PAUSE, CLEARED, FAILED, FAULT, SAVED, TIME, HITS, DOWN, PERCENT, "FIGHTER", "GUARDIAN",
		"BATTLOID", "RESUME", "RESTART", "STAGE LIST", "RETRY", "AGAIN", "F", "G", "B", "SHAKE ON", SHAKE_OFF, "SQUADRON BONUS 1000",
		"< MUSIC 10 >", "< SOUND 10 >"]

## The layout, in screen pixels.
const TOP_Y: int = 3
const BOTTOM_Y: int = 211
const BOSS_BAR: Rect2i = Rect2i(136, 5, 112, 6)
const BOSS_NAME_TICKS: int = 150
const SHIELD_AT: Vector2i = Vector2i(8, 212)
const SHIELD_SIZE: Vector2i = Vector2i(6, 8)
const MARK_STEP: int = 9
const FORM_X: Array[int] = [100, 124, 148]
const PLATE_AT: Vector2i = Vector2i(160, 213)
const SPECIAL_RIGHT: int = 248
const GUN_LINE_Y: int = 198
const GUN_LINE_TICKS: int = 90
const PANEL: Rect2i = Rect2i(40, 56, 176, 112)
## 15-bit colors.
const INK: Color = Color8(255, 255, 255)
const DIM: Color = Color8(132, 132, 132)
const SHIELD: Color = Color8(66, 230, 189)
const BOMB: Color = Color8(255, 181, 66)
const BAR: Color = Color8(247, 58, 82)
const BAR_BACK: Color = Color8(49, 16, 33)
const PANEL_BACK: Color = Color8(0, 0, 33)

var text: BitmapText = BitmapText.new()
var sim: Simulation = null
var fault: bool = false
## The open panel: "", "pause", "failed" or "clear"; and which of its choices is picked.
var panel: String = ""
var pick: int = 0
## The build's stamp (Settings.build_stamp) and whether the game runs from source; shown on the PAUSE panel.
var stamp: Dictionary = {}
var from_source: bool = false
## gun id -> the name shown.
var gun_names: Dictionary = {}
## The boss's name as shown.
var boss_name: String = ""
## The shields the flight started with.
var shields_max: int = 0
## Whether the CLEAR panel shows the shot-down percent (the stage's `shot_down_percent`).
var show_percent: bool = false
## Ticks left to show the "saved" note, and the form's gun line.
var note_ticks: int = 0
## Whether the shake is on, for the PAUSE panel's line.
var shake_on: bool = true
## The volumes, 0 to 10, for the PAUSE panel's MUSIC and SOUND lines (left and right change the picked one).
var music_volume: int = 10
var sound_volume: int = 10
## A bonus just paid, as shown, and the ticks left to show it.
var bonus_line: String = ""
var bonus_ticks: int = 0
var _line_ticks: int = GUN_LINE_TICKS
var _form: String = ""


## The build number as shown: "BUILD A05068D 2026-12-04 05:41", with a + after the commit when the build was made
## from uncommitted changes. From source there is no build.
static func build_line(build: Dictionary, source: bool) -> String:
	if source or String(build.get("commit", "")) == "":
		return "BUILD: FROM SOURCE" if source else "BUILD: NO STAMP"
	return "BUILD %s%s %s" % [String(build["commit"]).to_upper(), "+" if build.get("dirty", false) else "", String(build.get("date", ""))]


## "FIGHTER: TWIN CANNON".
static func form_line(form: String, gun: String, names: Dictionary) -> String:
	return "%s: %s" % [FORMS.get(form, form.to_upper()), names.get(gun, gun.to_upper())]


## "TIME 4:07" from ticks.
static func time_line(ticks: int) -> String:
	return TIME % [ticks / 3600, (ticks / 60) % 60]


## Planes shot down out of planes that came, as a whole percent rounded down; 100 when none came.
static func percent(kills: int, spawned: int) -> int:
	return 100 if spawned <= 0 else kills * 100 / spawned


## The boss bar: how many of `width` pixels are filled (the live parts' hit points over all the parts' at the
## start, never 0 while a part lives), and the x of a notch between each part and the next.
static func boss_bar(parts: Array[SimTarget], width: int) -> Dictionary:
	var left: int = 0
	var whole: int = 0
	var notches: Array[int] = []
	for part: SimTarget in parts:
		left += maxi(part.hp, 0) if part.alive else 0
		whole += part.hp_max
	var run: int = 0
	for i: int in parts.size() - 1:
		run += parts[i].hp_max
		notches.append(run * width / maxi(whole, 1))
	var filled: int = left * width / maxi(whole, 1)
	return {"filled": maxi(filled, 1) if left > 0 else 0, "notches": notches}


## The lines of a panel under its title, for the flight as it stands.
func panel_lines() -> Array[String]:
	var out: Array[String] = []
	if sim == null or panel == "pause" or panel == "":
		return out
	if panel == "clear":
		out.append(SCORE % sim.score)
	out.append(time_line(sim.tick))
	if panel == "clear":
		out.append(HITS % sim.hits)
		if show_percent:
			out.append(PERCENT % percent(sim.kills, sim.spawned))
	else:
		out.append(DOWN % [sim.kills, sim.spawned])
	return out


func open(which: String) -> void:
	panel = which
	pick = 0
	queue_redraw()


## Moves the pick up or down the open panel's choices, going round.
func move(by: int) -> void:
	if PANELS.has(panel):
		pick = posmod(pick + by, (PANELS[panel] as Array).size())
		queue_redraw()


## A group's bonus was paid: its line shows for a while.
func bonus(name: String, points: int) -> void:
	bonus_line = BONUS % [name, points]
	bonus_ticks = BONUS_TICKS


## The words of one of a panel's choices as they stand now.
func words_of(entry: Array) -> String:
	if entry[0] == "music" or entry[0] == "sound":
		return "< " + String(entry[1]) % (music_volume if entry[0] == "music" else sound_volume) + " >"
	return SHAKE_OFF if entry[0] == "shake" and not shake_on else String(entry[1])


## What the picked choice does: "resume", "restart", "music", "sound", "shake" or "list"; "" with no panel open.
func choice() -> String:
	return String(PANELS[panel][pick][0]) if PANELS.has(panel) else ""


## Called by the runner after each tick.
func after_tick() -> void:
	if sim == null:
		return
	if sim.ship.form != _form:
		_form = sim.ship.form
		_line_ticks = GUN_LINE_TICKS
	elif _line_ticks > 0:
		_line_ticks -= 1
	if note_ticks > 0:
		note_ticks -= 1
	if bonus_ticks > 0:
		bonus_ticks -= 1
	queue_redraw()


func _draw() -> void:
	if fault:
		text.draw_centered(self, FAULT, 128, 100)
		return
	if sim == null:
		return
	text.draw(self, SCORE % sim.score, 8, TOP_Y)
	_draw_boss()
	for i: int in shields_max:
		var box: Rect2 = Rect2(SHIELD_AT.x + i * MARK_STEP, SHIELD_AT.y, SHIELD_SIZE.x, SHIELD_SIZE.y)
		draw_rect(box, SHIELD, i < sim.ship.shields)
	for i: int in sim.ship.forms.size():
		var form: String = sim.ship.forms[i]
		var flown: bool = form == sim.ship.form
		text.draw(self, LETTERS.get(form, "?"), FORM_X[i], BOTTOM_Y, INK if flown else DIM)
		if flown:
			draw_rect(Rect2(FORM_X[i] - 3, BOTTOM_Y - 2, 13, 13), INK, false)
	if sim.ship.plates_max > 0:
		draw_rect(Rect2(PLATE_AT.x, PLATE_AT.y, 5, 6), BOMB, sim.ship.plates > 0)
	for i: int in sim.ship.specials:
		draw_rect(Rect2(SPECIAL_RIGHT - 6 - i * MARK_STEP, SHIELD_AT.y, 6, 8), BOMB)
	if _line_ticks > 0 and panel == "":
		text.draw(self, form_line(sim.ship.form, sim.gun_of(sim.ship.form), gun_names), 8, GUN_LINE_Y)
	if note_ticks > 0:
		text.draw_centered(self, SAVED, 128, 184)
	if bonus_ticks > 0 and panel == "":
		text.draw_centered(self, bonus_line, 128, BONUS_Y, BOMB)
	if panel != "":
		_draw_panel()


func _draw_boss() -> void:
	if sim.boss == null or sim.boss.done:
		return
	var bar: Dictionary = boss_bar(sim.boss.parts, BOSS_BAR.size.x)
	draw_rect(Rect2(BOSS_BAR), BAR_BACK)
	draw_rect(Rect2(BOSS_BAR.position.x, BOSS_BAR.position.y, int(bar["filled"]), BOSS_BAR.size.y), BAR)
	for notch: int in (bar["notches"] as Array[int]):
		draw_rect(Rect2(BOSS_BAR.position.x + notch, BOSS_BAR.position.y, 1, BOSS_BAR.size.y), PANEL_BACK)
	draw_rect(Rect2(BOSS_BAR.position.x - 1, BOSS_BAR.position.y - 1, BOSS_BAR.size.x + 2, BOSS_BAR.size.y + 2), INK, false)
	if sim.boss.age < BOSS_NAME_TICKS and panel == "":
		text.draw_centered(self, boss_name, 128, 20)
	elif sim.boss.turning >= 0 and panel == "":
		# It comes about: the pass that is coming is named.
		text.draw_centered(self, "PASS %d" % (sim.boss.passes + 1), 128, 20)


func _draw_panel() -> void:
	draw_rect(Rect2(PANEL), PANEL_BACK)
	draw_rect(Rect2(PANEL), INK, false)
	var y: int = PANEL.position.y + 8
	text.draw_centered(self, {"pause": PAUSE, "failed": FAILED, "clear": CLEARED}.get(panel, ""), 128, y)
	y += 16
	for line: String in panel_lines():
		text.draw_centered(self, line, 128, y)
		y += 11
	y = PANEL.end.y - 12 - (PANELS[panel] as Array).size() * 12 - (12 if panel == "pause" else 0)
	for i: int in (PANELS[panel] as Array).size():
		var words: String = words_of(PANELS[panel][i])
		text.draw_centered(self, words, 128, y, INK if i == pick else DIM)
		if i == pick:
			text.draw(self, ">", 128 - text.width(words) / 2 - 12, y)
		y += 12
	if panel == "pause":
		text.draw_centered(self, build_line(stamp, from_source), 128, PANEL.end.y + 6)
