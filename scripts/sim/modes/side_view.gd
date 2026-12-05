class_name SimSideView
extends RefCounted
## The side-view rule set. Play space is (forward, up): forward 0 to 256 is screen x, up 0 to 224 runs up the
## screen, and the ground is a line at up 24. Enemies come from forward. The ship moves along both axes and cannot
## go down to the ground; a bullet that reaches the ground ends there. docs/designs/phase-g.md section 2.

const MODE: String = "side_view"
const FORWARD: float = 256.0
const UP: float = 224.0
const GROUND: float = 24.0
## Where the ship starts, how close to the field's edge its center may come, and how close to the ground.
const START_FORWARD: float = 48.0
const START_UP: float = 124.0
const EDGE: float = 8.0
const CLEARANCE: float = 10.0


## The ship's position after one tick of a cleaned input record, as [forward, up]. Left and right are back and
## forward; up and down are up and down. A diagonal is not slowed.
static func move(x: float, y: float, record: int, speed: float) -> Array[float]:
	var nx: float = clampf(x + SimInput.across(record) * speed, EDGE, FORWARD - EDGE)
	var ny: float = clampf(y + SimInput.forward(record) * speed, GROUND + CLEARANCE, UP - EDGE)
	return [nx, ny]


## True when a point is past the field by more than `past`. Below the ground counts as past it.
static func off_field(x: float, y: float, past: float) -> bool:
	return x < -past or x > FORWARD + past or y < GROUND - past or y > UP + past


## True when a height is at the ground or under it.
static func grounded(y: float) -> bool:
	return y <= GROUND
