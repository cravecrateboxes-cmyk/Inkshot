extends Node
## The alarm: being seen raises it; at each level Hardline sends a reinforcement dropship.
## Destroying the radio relay caps it at level 1. Spotters raise it instantly.

signal level_changed(level: int)
signal reinforce(level: int)

const MAX_LEVEL := 3
var meter := 0.0                 ## 0..1 within the current level
var level := 0
var relay_alive := true
var seen := false                ## any enemy in combat this tick
var cooldown := 0.0


func cap() -> int:
	return MAX_LEVEL if relay_alive else 1


func raise_now(amount: int = 1) -> void:
	_set_level(min(cap(), level + amount))


func _set_level(l: int) -> void:
	if l == level:
		return
	var up := l > level
	level = l
	meter = 0.0
	level_changed.emit(level)
	if up:
		reinforce.emit(level)


func _process(dt: float) -> void:
	cooldown = max(0.0, cooldown - dt)
	var fighting := false
	for e in get_tree().get_nodes_in_group("enemies"):
		if (e as Node).get("state") == "combat":
			fighting = true
			break
	if fighting and level < cap():
		meter += dt / (12.0 + 6.0 * level)   # 12 s of being in a fight to climb the first level
		if meter >= 1.0:
			_set_level(level + 1)
	elif not fighting:
		meter = max(0.0, meter - dt / 20.0)
