class_name SimPool
extends RefCounted
## A pool with a cap. A full pool refuses a new item; the oldest is never removed to make room. Items keep the
## order they were added in, which is the order hits are tested in.

var cap: int = 0
var items: Array = []
## How many items a full pool has turned away.
var refused: int = 0


func _init(p_cap: int = 0) -> void:
	cap = p_cap


func add(item: RefCounted) -> bool:
	if items.size() >= cap:
		refused += 1
		return false
	items.append(item)
	return true


func size() -> int:
	return items.size()


func has_room(count: int = 1) -> bool:
	return items.size() + count <= cap


## Drops every item whose `alive` is false, keeping the order of the rest.
func sweep() -> void:
	var kept: Array = []
	for item: RefCounted in items:
		if item.get("alive"):
			kept.append(item)
	items = kept
