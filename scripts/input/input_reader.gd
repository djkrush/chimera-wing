class_name InputReader
extends RefCounted
## The keyboard and the pad as one input record a tick. It has the bots' interface, so the runner does not care
## who is flying.

const BITS: Dictionary = {"move_left": SimInput.LEFT, "move_right": SimInput.RIGHT, "move_up": SimInput.UP,
		"move_down": SimInput.DOWN, "fire": SimInput.FIRE, "special": SimInput.SPECIAL, "transform": SimInput.TRANSFORM,
		"transform_back": SimInput.TRANSFORM_BACK}


## The input for the simulation's next tick.
func next(_sim: Simulation) -> int:
	var out: int = 0
	for action: String in BITS:
		if Input.is_action_pressed(action):
			out |= BITS[action]
	return out
