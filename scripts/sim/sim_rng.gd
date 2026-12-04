class_name SimRng
extends RefCounted
## The seeded random source: xorshift32 with shifts 13, 17 and 5, kept to 32 bits. Seed 1 gives 270369,
## 67634689, 2647435461. Play, looks and the bot each own one; the simulation is handed its own and holds no other.

const MASK: int = 0xFFFFFFFF

var state: int = 1


func _init(start: int = 1) -> void:
	state = start & MASK
	if state == 0:
		state = 1


## The next 32-bit value.
func next() -> int:
	state ^= (state << 13) & MASK
	state ^= state >> 17
	state ^= (state << 5) & MASK
	return state


## A whole number from 0 to n - 1.
func below(n: int) -> int:
	return next() % n


## A whole number from low to high, both included.
func between(low: int, high: int) -> int:
	return low + below(high - low + 1)


## True with chance p (0 to 1).
func chance(p: float) -> bool:
	return float(next()) < p * 4294967296.0
