extends Node
func _ready() -> void:
	for k: float in [0.0, 0.25, 0.5, 1.0]:
		InkThumbs.cache.clear()
		InkThumbs.debug_outline_k = k
		for id: String in ["grip", "mag", "acid", "armor", "shield"]:
			InkThumbs.pic("gear", id)
		await get_tree().process_frame
		while InkThumbs.busy():
			await get_tree().process_frame
		var s := "k=%s" % k
		for id: String in ["grip", "mag", "acid", "armor", "shield"]:
			var t := InkThumbs.url("gear", id)
			s += "  %s %dx%d" % [id, t.get_width(), t.get_height()]
		print(s)
	get_tree().quit()
