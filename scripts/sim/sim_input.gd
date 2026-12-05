class_name SimInput
extends RefCounted
## One input record is one byte a tick. Bits from the lowest: left, right, up, down, fire, special, the form after
## this one (the pad's R) and the form before it (the pad's L). Pause is not in the record.

const LEFT: int = 1
const RIGHT: int = 2
const UP: int = 4
const DOWN: int = 8
const FIRE: int = 16
const SPECIAL: int = 32
const TRANSFORM: int = 64
const TRANSFORM_BACK: int = 128
const ALL: int = 255


## The record as the simulation reads it: opposite directions cancelled.
static func clean(record: int) -> int:
	var out: int = record & ALL
	if out & (LEFT | RIGHT) == LEFT | RIGHT:
		out &= ~(LEFT | RIGHT)
	if out & (UP | DOWN) == UP | DOWN:
		out &= ~(UP | DOWN)
	return out


static func held(record: int, bit: int) -> bool:
	return record & bit != 0


## True on the tick a button goes down.
static func pressed(record: int, before: int, bit: int) -> bool:
	return record & bit != 0 and before & bit == 0


## -1, 0 or 1 across (right is positive), from a cleaned record.
static func across(record: int) -> int:
	return (1 if record & RIGHT else 0) - (1 if record & LEFT else 0)


## -1, 0 or 1 along the field (up the screen is positive), from a cleaned record.
static func forward(record: int) -> int:
	return (1 if record & UP else 0) - (1 if record & DOWN else 0)
