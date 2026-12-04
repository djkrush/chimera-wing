class_name SimCollide
extends RefCounted
## The game's own collision test: two boxes given by their centers and half sizes.


## True when the boxes overlap: the centers are closer than the sum of the half sizes on both axes. Boxes that
## only touch do not overlap.
static func boxes(ax: float, ay: float, ahw: float, ahh: float, bx: float, by: float, bhw: float, bhh: float) -> bool:
	return absf(ax - bx) < ahw + bhw and absf(ay - by) < ahh + bhh


## True when a box comes closer than `radius` to a point: the nearest point of the box is inside the circle.
static func within(x: float, y: float, radius: float, bx: float, by: float, bhw: float, bhh: float) -> bool:
	var dx: float = maxf(absf(bx - x) - bhw, 0.0)
	var dy: float = maxf(absf(by - y) - bhh, 0.0)
	return dx * dx + dy * dy < radius * radius
