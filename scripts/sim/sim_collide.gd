class_name SimCollide
extends RefCounted
## The game's own collision test: two boxes given by their centers and half sizes.


## True when the boxes overlap: the centers are closer than the sum of the half sizes on both axes. Boxes that
## only touch do not overlap.
static func boxes(ax: float, ay: float, ahw: float, ahh: float, bx: float, by: float, bhw: float, bhh: float) -> bool:
	return absf(ax - bx) < ahw + bhw and absf(ay - by) < ahh + bhh
