extends Node
## Once a frame: InkLook.update() (look.js Look.update + GunSkins.tick: time uniforms, flash-light decay; skipped when
## InkLook.auto_update is false) and the view links (viewmodel overlay <-> the world camera's InkPost, the window
## camera's decode pass). InkLook adds one to the scene tree root the first time a look material or view is made;
## nothing else needs to do it.

func _ready() -> void:
	process_priority = 1000   # after the game moved its cameras


func _process(delta: float) -> void:
	if InkLook.auto_update:
		InkLook.update(delta)
	InkLook._link_views()
