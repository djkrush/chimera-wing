class_name LoadoutScreen
extends Node2D
## Which gun each form flies with, chosen before a stage: up and down pick a form, left and right its gun, fire
## starts. It stands in for the hangar until that exists (Phase J); Phase F's stage list takes its place. It only
## chooses among the guns the hull lists, all owned from the start.

signal chosen(picks: Dictionary)

const TITLE: String = "LOADOUT"
const HELP: String = "D-PAD: CHOOSE   FIRE: FLY"
const ONLY: String = "ONLY GUN"
const TEXTS: Array[String] = [TITLE, HELP, ONLY]
const ROW_Y: int = 64
const ROW_STEP: int = 34
## Ticks before fire is read, so the press that ended the last stage does not start the next.
const SETTLE: int = 20

var text: BitmapText = BitmapText.new()
## The forms in changing order, each form's guns, each gun's shown name, and the pick for each form.
var forms: Array[String] = []
var guns: Dictionary = {}
var names: Dictionary = {}
var picks: Dictionary = {}
var row: int = 0
var _age: int = 0


## `before` is the last flight's picks, kept when the hull still lists them.
func setup(data: SimData, hull: String, before: Dictionary = {}) -> void:
	forms = data.forms_of(hull)
	picks = data.loadout(hull, before)
	for form: String in forms:
		guns[form] = data.guns_of(hull, form)
	names = StageRunner.gun_names(data)
	queue_redraw()


## Moves the pick up or down a form, going round.
func move(by: int) -> void:
	if not forms.is_empty():
		row = posmod(row + by, forms.size())
		queue_redraw()


## Steps the picked form's gun, going round; nothing when the form has one gun.
func change(by: int) -> void:
	if forms.is_empty():
		return
	var list: Array[String] = guns[forms[row]]
	picks[forms[row]] = list[posmod(list.find(picks[forms[row]]) + by, list.size())]
	queue_redraw()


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
		chosen.emit(picks.duplicate())


## A row's two lines: the form, and its gun between arrows (or the note that it has no other).
func row_text(at: int) -> Array[String]:
	var form: String = forms[at]
	var gun: String = String(names.get(picks[form], String(picks[form]).to_upper()))
	var several: bool = (guns[form] as Array).size() > 1
	return [Hud.FORMS.get(form, form.to_upper()), ("< %s >" % gun) if several else "%s (%s)" % [gun, ONLY]]


func _draw() -> void:
	draw_rect(Rect2(0, 0, 256, 224), StageView.SPACE)
	text.draw_centered(self, TITLE, 128, 24)
	for i: int in forms.size():
		var lines: Array[String] = row_text(i)
		var y: int = ROW_Y + i * ROW_STEP
		if i == row:
			draw_rect(Rect2(12, y - 4, 232, 28), StageView.STAR_DIM, false)
		text.draw(self, lines[0], 24, y)
		text.draw(self, lines[1], 40, y + 12)
	text.draw_centered(self, HELP, 128, 190)
	text.draw_centered(self, Hud.build_line(Settings.build_stamp(), Settings.from_source()), 128, 208)
