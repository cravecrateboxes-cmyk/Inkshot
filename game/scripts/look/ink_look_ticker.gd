extends Node
## Calls InkLook.update() once a frame (look.js Look.update + GunSkins.tick: time uniforms, flash-light decay).
## InkLook adds one to the scene tree root the first time a look material is made; nothing else needs to do it.

func _process(delta: float) -> void:
	InkLook.update(delta)
