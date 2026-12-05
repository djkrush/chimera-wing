class_name StageList
extends Node2D
## The stage list: the screen stages are started from, with the switches a sign-off needs. Rows: the stage, its
## boss on or off (only for a stage that has one), each form's gun, and START. Up and down pick a row, left and
## right change it, fire on START flies. D-pad and fire only. It took the loadout screen's place in Phase F; the
## hangar (Phase J) will take over the guns.

signal chosen(stage_id: String, picks: Dictionary, with_boss: bool)

const TITLE: String = "STAGE LIST"
const HELP: String = "D-PAD: CHOOSE   FIRE: START"
const STAGE: String = "STAGE"
const BOSS: String = "BOSS"
const ON: String = "ON"
const OFF: String = "OFF"
const START: String = "START"
const ONLY: String = "ONLY GUN"
const TEXTS: Array[String] = [TITLE, HELP, STAGE, BOSS, ON, OFF, START, ONLY]
const ROW_Y: int = 44
const ROW_STEP: int = 26
## Ticks before fire is read, so the press that ended the last flight does not start the next.
const SETTLE: int = 20

var text: BitmapText = BitmapText.new()
var hull: String = "chimera"
## Every stage offered, in order: [{ "id", "name", "boss" }]; and which is picked.
var stages: Array[Dictionary] = []
var stage: int = 0
var with_boss: bool = true
## The forms in changing order, each form's guns, each gun's shown name, and the pick for each form.
var forms: Array[String] = []
var guns: Dictionary = {}
var names: Dictionary = {}
var picks: Dictionary = {}
var row: int = 0
var _age: int = 0


## `offered` is each stage as { "id", "name", "boss" }; `data` any stage's data (the hull and guns are the same for
## all). `stage_id`, `before` and `boss_on` are the last flight's choices, kept where they still hold.
func setup(offered: Array[Dictionary], data: SimData, p_hull: String, stage_id: String = "", before: Dictionary = {}, boss_on: bool = true) -> void:
	stages = offered
	hull = p_hull
	for i: int in stages.size():
		if stages[i]["id"] == stage_id:
			stage = i
	with_boss = boss_on
	forms = data.forms_of(hull)
	picks = data.loadout(hull, before)
	for form: String in forms:
		guns[form] = data.guns_of(hull, form)
	names = StageRunner.gun_names(data)
	queue_redraw()


## The stages a list offers, from each stage's data: those with a `name`, proving stages (name starting
## "PROVING") last, each group by name. Without `proving` the proving stages are left out: they are test stages
## drawn as blocks, and a build's list shows only real ones (the owner twice took PROVING: BOSS for the boss).
static func offered_from(all: Dictionary, proving: bool = true) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for id: String in all:
		var name: String = (all[id] as Dictionary).get("name", "")
		if name != "" and (proving or not name.begins_with("PROVING")):
			out.append({"id": id, "name": name, "boss": String((all[id] as Dictionary).get("boss", ""))})
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var a_last: bool = String(a["name"]).begins_with("PROVING")
		var b_last: bool = String(b["name"]).begins_with("PROVING")
		return String(a["name"]) < String(b["name"]) if a_last == b_last else b_last)
	return out


## The rows as shown now: "stage", "boss" when the picked stage has one, each form, then "start".
func rows() -> Array[String]:
	var out: Array[String] = ["stage"]
	if not stages.is_empty() and stages[stage]["boss"] != "":
		out.append("boss")
	out.append_array(forms)
	out.append("start")
	return out


## Moves the pick up or down a row, going round.
func move(by: int) -> void:
	row = posmod(row + by, rows().size())
	queue_redraw()


## Changes the picked row: the next stage, the boss on or off, the form's next gun. Nothing on START.
func change(by: int) -> void:
	var what: String = rows()[row]
	if what == "stage" and not stages.is_empty():
		stage = posmod(stage + by, stages.size())
	elif what == "boss":
		with_boss = not with_boss
	elif forms.has(what):
		var list: Array[String] = guns[what]
		picks[what] = list[posmod(list.find(picks[what]) + by, list.size())]
	row = mini(row, rows().size() - 1)
	queue_redraw()


## Fire: on START the flight is chosen; on any other row it steps that row.
func press() -> void:
	if rows()[row] != "start":
		change(1)
	elif not stages.is_empty():
		chosen.emit(String(stages[stage]["id"]), picks.duplicate(), with_boss and stages[stage]["boss"] != "")


func _physics_process(_delta: float) -> void:
	_age += 1
	if Input.is_action_just_pressed("move_up"):
		move(-1)
	if Input.is_action_just_pressed("move_down"):
		move(1)
	if Input.is_action_just_pressed("move_left"):
		change(-1)
	if Input.is_action_just_pressed("move_right"):
		change(1)
	if _age > SETTLE and Input.is_action_just_pressed("fire"):
		press()


## A row's label and its value as shown.
func row_text(what: String) -> Array[String]:
	if what == "stage":
		return [STAGE, "< %s >" % stages[stage]["name"] if not stages.is_empty() else ""]
	if what == "boss":
		return [BOSS, "< %s >" % (ON if with_boss else OFF)]
	if what == "start":
		return [START, ""]
	var gun: String = String(names.get(picks[what], String(picks[what]).to_upper()))
	return [Hud.FORMS.get(what, what.to_upper()), ("< %s >" % gun) if (guns[what] as Array).size() > 1 else "%s (%s)" % [gun, ONLY]]


func _draw() -> void:
	draw_rect(Rect2(0, 0, 256, 224), StageView.SPACE)
	text.draw_centered(self, TITLE, 128, 14)
	var shown: Array[String] = rows()
	for i: int in shown.size():
		var lines: Array[String] = row_text(shown[i])
		var y: int = ROW_Y + i * ROW_STEP
		if i == row:
			draw_rect(Rect2(8, y - 3, 240, 25 if lines[1] != "" else 15), StageView.STAR_DIM, false)
		if lines[1] == "":
			text.draw_centered(self, lines[0], 128, y)
		else:
			text.draw(self, lines[0], 16, y)
			text.draw(self, lines[1], 32, y + 11)
	text.draw_centered(self, HELP, 128, 198)
	text.draw_centered(self, Hud.build_line(Settings.build_stamp(), Settings.from_source()), 128, 210)
