class_name ReplayBot
extends RefCounted
## Feeds a recording's input to the simulation: the byte for each tick, then zeros.

var inputs: PackedByteArray = PackedByteArray()


func _init(p_inputs: PackedByteArray = PackedByteArray()) -> void:
	inputs = p_inputs


## The input for the simulation's next tick.
func next(sim: Simulation) -> int:
	return inputs[sim.tick] if sim.tick < inputs.size() else 0
