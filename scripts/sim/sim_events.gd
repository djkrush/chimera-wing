class_name SimEvents
extends RefCounted
## The ordered list of play events: what a replay is checked against. One line an event: the tick, a name, then
## fields that are whole numbers or ids, separated by single spaces. No clock time, no build number.

## Every event's fields, in order. The journal uses the names; a replay compares the text.
const FIELDS: Dictionary = {
	"stage_start": ["stage", "mode", "seed", "hull", "gun_fighter", "gun_guardian", "gun_battloid", "shields", "boss"],
	"spawn": ["type", "across", "forward"],
	"form": ["form"],
	"hit": ["by", "form", "shields"],
	"armor": ["by", "form", "plates"],
	"kill": ["type", "by"],
	"special": ["left", "bullets_cleared", "targets_hurt"],
	"state": ["rng", "across", "forward", "player_bullets", "enemy_bullets", "targets"],
	"sum": ["ticks_fighter", "ticks_guardian", "ticks_battloid", "shots", "kills", "hits", "most_bullets"],
	"stage_end": ["result", "ticks", "hits", "kills", "spawned", "score"],
	"bonus": ["name", "points"],
	"drop": ["kind", "across", "forward"],
	"pickup": ["kind", "shields"],
	"boss_start": ["boss"],
	"boss_part": ["boss", "part", "by"],
	"boss_pass": ["boss", "pass"],
	"boss_end": ["boss", "ticks"],
}

var lines: PackedStringArray = PackedStringArray()
## Events added with an unknown name or the wrong number of fields, as sentences. Always empty in a sound build.
var faults: PackedStringArray = PackedStringArray()


func add(tick: int, name: String, fields: Array) -> void:
	if not FIELDS.has(name):
		faults.append("unknown event %s at tick %d" % [name, tick])
		return
	var names: Array = FIELDS[name]
	if fields.size() != names.size():
		faults.append("%s at tick %d has %d fields, not %d" % [name, tick, fields.size(), names.size()])
		return
	var parts: PackedStringArray = PackedStringArray([str(tick), name])
	for value: Variant in fields:
		parts.append(str(value))
	lines.append(" ".join(parts))


func size() -> int:
	return lines.size()


## The whole list as the text a recording's event file holds.
func text() -> String:
	return "\n".join(lines) + "\n" if lines.size() > 0 else ""


## One line as { "tick": int, "name": String, "fields": { field name: text } }; empty when it is not an event.
static func parse_line(line: String) -> Dictionary:
	var parts: PackedStringArray = line.strip_edges().split(" ")
	if parts.size() < 2 or not parts[0].is_valid_int() or not FIELDS.has(parts[1]):
		return {}
	var names: Array = FIELDS[parts[1]]
	if parts.size() != names.size() + 2:
		return {}
	var named: Dictionary = {}
	for i: int in names.size():
		named[names[i]] = parts[i + 2]
	return {"tick": parts[0].to_int(), "name": parts[1], "fields": named}
