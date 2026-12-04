class_name SimTopDown
extends RefCounted
## The top-down rule set. Play space is (across, forward): across 0 to 256 is screen x, forward 0 to 224 runs up
## the screen. Enemies come from forward. The ship moves along both axes.

const MODE: String = "top_down"
const ACROSS: float = 256.0
const FORWARD: float = 224.0
## Where the ship starts, and how close to the field's edge its center may come.
const START_ACROSS: float = 128.0
const START_FORWARD: float = 28.0
const EDGE: float = 8.0
## How far past the field a bullet or a target may go before it is removed.
const BULLET_PAST: float = 8.0
const TARGET_PAST: float = 16.0


## The ship's position after one tick of a cleaned input record, as [across, forward]. One step on each axis:
## a diagonal is not slowed.
static func move(x: float, y: float, record: int, speed: float) -> Array[float]:
	var nx: float = clampf(x + SimInput.across(record) * speed, EDGE, ACROSS - EDGE)
	var ny: float = clampf(y + SimInput.forward(record) * speed, EDGE, FORWARD - EDGE)
	return [nx, ny]


## True when a point is past the field by more than `past`.
static func off_field(x: float, y: float, past: float) -> bool:
	return x < -past or x > ACROSS + past or y < -past or y > FORWARD + past
