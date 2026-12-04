class_name SoundPlayer
extends Node
## Plays the gun's sound when the ship fired and the sounds of play events (a kill, a hit, a plate broken, a
## change of form, failure). It reads; it never changes play.

const VOICES: int = 6

var _streams: Dictionary = {}
var _players: Array[AudioStreamPlayer] = []
var _next: int = 0


func setup(map: Dictionary) -> void:
	for id: String in (map.get("gun_sound", {}) as Dictionary):
		_streams["gun:" + id] = load("res://" + String(map["gun_sound"][id]))
	for id: String in (map.get("event_sound", {}) as Dictionary):
		_streams["event:" + id] = load("res://" + String(map["event_sound"][id]))
	for i: int in VOICES:
		var player: AudioStreamPlayer = AudioStreamPlayer.new()
		add_child(player)
		_players.append(player)


func play(key: String) -> void:
	var stream: AudioStream = _streams.get(key) as AudioStream
	if stream == null or _players.is_empty():
		return
	_players[_next].stream = stream
	_players[_next].play()
	_next = (_next + 1) % _players.size()


## After a tick: the gun, then each new event that has a sound.
func after_tick(sim: Simulation, gun: String, new_lines: PackedStringArray) -> void:
	if sim.ship.fired:
		play("gun:" + gun)
	if not sim.struck.is_empty():
		play("event:struck")
	if sim.ship.special_denied:
		play("event:denied")
	for line: String in new_lines:
		var parts: PackedStringArray = line.split(" ")
		if parts[1] == "kill" or parts[1] == "hit" or parts[1] == "form" or parts[1] == "armor" or parts[1] == "special":
			play("event:" + parts[1])
		elif parts[1] == "stage_end" and parts[2] == "failed":
			play("event:failed")
