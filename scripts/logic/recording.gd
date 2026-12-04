class_name Recording
extends RefCounted
## A recording: the journal version, the seed, the stage, the starting ship, the gun of each form, and one input
## byte a tick. As text, six header lines and then one two-digit hex number per line:
##   journal 3 / seed 1 / stage fixture_min / ship chimera fighter 3 / guns twin spread laser / boss -
## The guns are the Fighter's, the Guardian's and the Battloid's, `-` for a form the hull has no gun for. The boss
## is the one the flight was flown with, `-` for none (a stage without one, or flown without it).

const HEADER: int = 6

var journal: int = 0
var seed_value: int = 1
var stage: String = ""
var hull: String = ""
var form: String = ""
var shields: int = 0
## The gun flown in each form, in SimData.FORMS order; "-" for none.
var guns: PackedStringArray = PackedStringArray(["-", "-", "-"])
## The boss the flight was flown with; "-" for none.
var boss: String = "-"
var inputs: PackedByteArray = PackedByteArray()
## What was wrong with the text this was parsed from, as sentences.
var faults: PackedStringArray = PackedStringArray()


func to_text() -> String:
	var lines: PackedStringArray = PackedStringArray(["journal %d" % journal, "seed %d" % seed_value, "stage %s" % stage,
			"ship %s %s %d" % [hull, form, shields], "guns " + " ".join(guns), "boss " + boss])
	for record: int in inputs:
		lines.append("%02x" % record)
	return "\n".join(lines) + "\n"


## The loadout as the simulation takes it: form -> gun id, without the forms that have none.
func picks() -> Dictionary:
	var out: Dictionary = {}
	for i: int in mini(guns.size(), SimData.FORMS.size()):
		if guns[i] != "-" and guns[i] != "":
			out[SimData.FORMS[i]] = guns[i]
	return out


## Fills the starting ship and its guns from a simulation that has not yet stepped.
func take_start(sim: Simulation) -> void:
	hull = sim.ship.hull
	form = sim.ship.form
	shields = sim.ship.shields
	guns = PackedStringArray()
	for each: String in SimData.FORMS:
		guns.append(sim.gun_of(each) if sim.gun_of(each) != "" else "-")
	boss = sim.boss_id if sim.boss_id != "" else "-"


static func parse(text: String) -> Recording:
	var out: Recording = Recording.new()
	var lines: PackedStringArray = text.replace("\r", "").strip_edges().split("\n")
	if lines.size() < HEADER:
		out.faults.append("a recording has six header lines")
		return out
	var head: Array[PackedStringArray] = []
	for i: int in HEADER:
		head.append(lines[i].split(" "))
	if head[0].size() != 2 or head[0][0] != "journal" or not head[0][1].is_valid_int():
		out.faults.append("line 1 must be: journal <version>")
	else:
		out.journal = head[0][1].to_int()
	if head[1].size() != 2 or head[1][0] != "seed" or not head[1][1].is_valid_int():
		out.faults.append("line 2 must be: seed <number>")
	else:
		out.seed_value = head[1][1].to_int()
	if head[2].size() != 2 or head[2][0] != "stage":
		out.faults.append("line 3 must be: stage <id>")
	else:
		out.stage = head[2][1]
	if head[3].size() != 4 or head[3][0] != "ship" or not head[3][3].is_valid_int():
		out.faults.append("line 4 must be: ship <hull> <form> <shields>")
	else:
		out.hull = head[3][1]
		out.form = head[3][2]
		out.shields = head[3][3].to_int()
	if head[4].size() != 1 + SimData.FORMS.size() or head[4][0] != "guns":
		out.faults.append("line 5 must be: guns <fighter's> <guardian's> <battloid's>")
	else:
		out.guns = head[4].slice(1)
	if head[5].size() != 2 or head[5][0] != "boss":
		out.faults.append("line 6 must be: boss <id or ->")
	else:
		out.boss = head[5][1]
	for i: int in range(HEADER, lines.size()):
		var line: String = lines[i]
		if line.length() != 2 or not line.is_valid_hex_number() or line.hex_to_int() > SimInput.ALL:
			out.faults.append("line %d is not an input record: %s" % [i + 1, line])
			break
		out.inputs.append(line.hex_to_int())
	return out
