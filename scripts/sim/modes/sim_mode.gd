class_name SimMode
extends RefCounted
## The rule set a flight is flown by, picked from the stage's `mode`. The simulation and a boss ask this object and
## never a rule set by name, so a mode is added here and nowhere else. The simulation's two numbers are `x` and
## `y`: (across, forward) in top-down, (forward, up) in side view.

## How far past the field a bullet or a target may go before it is removed, in every mode.
const BULLET_PAST: float = 8.0
const TARGET_PAST: float = 16.0
const MODES: Array[String] = [SimTopDown.MODE, SimSideView.MODE]

var name: String = SimTopDown.MODE
## The axis the ship faces and fires along, and a flown boss runs along: 0 for `x`, 1 for `y`.
var axis: int = 1
## The field's length on that axis.
var span: float = SimTopDown.FORWARD
## Where the ship starts.
var start_x: float = SimTopDown.START_ACROSS
var start_y: float = SimTopDown.START_FORWARD
## The height of the ground line; meaningless in a mode without one (`has_ground`).
var ground: float = 0.0
var has_ground: bool = false


## The rule set of a mode by its name; top-down for a name it does not know (SimData reports that as a fault).
static func of(mode: String) -> SimMode:
	var out: SimMode = SimMode.new()
	if mode == SimSideView.MODE:
		out.name = mode
		out.axis = 0
		out.span = SimSideView.FORWARD
		out.start_x = SimSideView.START_FORWARD
		out.start_y = SimSideView.START_UP
		out.ground = SimSideView.GROUND
		out.has_ground = true
	return out


func move(x: float, y: float, record: int, speed: float) -> Array[float]:
	if axis == 0:
		return SimSideView.move(x, y, record, speed)
	return SimTopDown.move(x, y, record, speed)


func off_field(x: float, y: float, past: float) -> bool:
	if axis == 0:
		return SimSideView.off_field(x, y, past)
	return SimTopDown.off_field(x, y, past)


## True when a bullet at this height has reached the ground.
func grounded(y: float) -> bool:
	return has_ground and SimSideView.grounded(y)


## A point's place along the axis the ship faces.
func along(x: float, y: float) -> float:
	return x if axis == 0 else y
