extends Node
## Runs a callback late in the frame (process_priority 100): after the player has moved, the weapons have updated
## and the camera has been placed. game.js playFrame does its render-side updates (listener, AI.sync, pickups,
## drops, FX.update, HUD) after the camera is set; the level hangs those here.

var cb := Callable()


func _init() -> void:
	name = "LateTick"
	process_priority = 100


func _process(dt: float) -> void:
	if cb.is_valid():
		cb.call(dt)
