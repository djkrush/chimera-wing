class_name SimPickup
extends RefCounted
## An item a destroyed group left behind. It drifts down the field; the ship takes it by touching it.
##   shield  gives back one shield, never more than the flight started with
## The owner's rule (2026-12-04): the red squadron drops one. It restores; it never upgrades.

const KINDS: Array[String] = ["shield"]
const FALL: float = 0.6
const HALF: float = 6.0

var alive: bool = true
var kind: String = ""
var x: float = 0.0
var y: float = 0.0
