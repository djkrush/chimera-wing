class_name SoundPlayer
extends Node
## Plays the gun's sound when the ship fired and the sounds of play events (a kill, a hit, a
## change of form, failure). It reads; it never changes play.

const VOICES: int = 6
## The fewest ticks between two plays of the gun's sound, so a fast gun does not play it twenty times a second.
const GUN_GAP: int = 6
## A plane worth this many points or more, and a boss's part, blow up with the heavy sound he chose for them.
const BIG_POINTS: int = 300

var _streams: Dictionary = {}
var _players: Array[AudioStreamPlayer] = []
var _next: int = 0
var _gun_at: int = -GUN_GAP


func setup(map: Dictionary) -> void:
	for id: String in (map.get("gun_sound", {}) as Dictionary):
		_streams["gun:" + id] = load("res://" + String(map["gun_sound"][id]))
	for id: String in (map.get("event_sound", {}) as Dictionary):
		_streams["event:" + id] = load("res://" + String(map["event_sound"][id]))
	for i: int in VOICES:
		var player: AudioStreamPlayer = AudioStreamPlayer.new()
		add_child(player)
		_players.append(player)


## How loud every sound plays, in decibels.
func set_volume(db: float) -> void:
	for player: AudioStreamPlayer in _players:
		player.volume_db = db


func play(key: String) -> void:
	var stream: AudioStream = _streams.get(key) as AudioStream
	if stream == null or _players.is_empty():
		return
	_players[_next].stream = stream
	_players[_next].play()
	_next = (_next + 1) % _players.size()


## After a tick: the gun, then each new event that has a sound.
func after_tick(sim: Simulation, gun: String, new_lines: PackedStringArray) -> void:
	if sim.ship.fired and sim.tick - _gun_at >= GUN_GAP:
		_gun_at = sim.tick
		play("gun:" + gun)
	if sim.ship.charge == 1:
		# A gun starts to charge.
		play("event:charge")
	if not sim.struck.is_empty():
		# A hit on a boss's part has the heavier sound he chose for it.
		play("event:boss_struck" if _part_struck(sim) and _streams.has("event:boss_struck") else "event:struck")
	if sim.ship.special_denied:
		play("event:denied")
	for line: String in new_lines:
		var parts: PackedStringArray = line.split(" ")
		if parts[1] == "kill" and int((sim.data.enemies.get(parts[2], {}) as Dictionary).get("points", 0)) >= BIG_POINTS:
			play("event:big" if _streams.has("event:big") else "event:kill")
		elif parts[1] == "kill" or parts[1] == "hit" or parts[1] == "form" or parts[1] == "special" or parts[1] == "pickup":
			play("event:" + parts[1])
		elif parts[1] == "boss_part":
			play("event:big" if _streams.has("event:big") else "event:kill")
		elif parts[1] == "boss_end":
			play("event:boss_end" if _streams.has("event:boss_end") else "event:kill")
		elif parts[1] == "stage_end" and parts[2] == "failed":
			play("event:failed")


## Whether a part of the boss took a hit it survived on this tick.
static func _part_struck(sim: Simulation) -> bool:
	if sim.boss == null:
		return false
	for part: SimTarget in sim.boss.parts:
		if part.alive and part.hurt_at == sim.tick:
			return true
	return false
