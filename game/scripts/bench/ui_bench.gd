extends Node
## UI proof bench: draws every UI screen with the fixture profile and saves PNGs.
##   tools/gd.sh shot res://scenes/bench/ui_bench.tscn -- --out=<dir> [--only=thumbs,icons,...]
## Compare with the Inkbolt captures: scripts/bench/ui_proof.py

var out_dir := "user://ui_bench"
var only: Array = []
var _checks := 0


func _want(k: String) -> bool:
	return only.is_empty() or only.has(k)


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			out_dir = a.substr(6)
		elif a.begins_with("--only="):
			only = Array(a.substr(7).split(","))
	DirAccess.make_dir_recursive_absolute(out_dir)
	await get_tree().process_frame
	for a2: String in OS.get_cmdline_user_args():
		if a2.begins_with("--dom="):
			await _dom(a2.substr(6).split(","))
	if only.has("thumbs"):
		await _thumbs()
	print("UI_BENCH done checks=", _checks)
	get_tree().quit()


func _thumbs() -> void:
	var dir := out_dir + "/thumbs"
	DirAccess.make_dir_recursive_absolute(dir)
	var keys: Array = []
	var tiers := ["green", "blue", "purple", "orange"]
	var W: Dictionary = InkData.weapons()
	for id: String in InkData.weapon_order():
		if W[id].get("cls", "") == "melee":
			continue
		if InkThumbs.parts("gun", id).is_empty():
			continue
		keys.append(["gun", id])
		for t: String in tiers:
			keys.append(["gun", id + "@" + t])
	for id: String in ["bat", "katana", "dagger", "eaxe", "nunchucks"]:
		if not InkThumbs.parts("gun", id).is_empty():
			keys.append(["gun", id])
	for t: String in ["shield", "grip", "scope", "acid", "shock", "blast", "void", "mag", "armor"]:
		keys.append(["gear", t])
	for r: String in ["common", "rare", "epic", "legendary"]:
		keys.append(["gear", "shield." + r])
	for k: Array in keys:
		InkThumbs.pic(k[0], k[1])
	var t0 := Time.get_ticks_msec()
	while InkThumbs.busy() and Time.get_ticks_msec() - t0 < 600000:
		await get_tree().process_frame
	var index: Array = []
	for k: Array in keys:
		var tex := InkThumbs.url(k[0], k[1])
		if tex == null:
			print("no thumb for ", k)
			continue
		var f: String = k[0] + "-" + String(k[1]).replace("@", "-").replace(".", "-") + ".png"
		tex.get_image().save_png(dir + "/" + f)
		index.append({"file": f, "kind": k[0], "id": k[1], "w": tex.get_width(), "h": tex.get_height()})
		_checks += 1
	var fa := FileAccess.open(dir + "/index.json", FileAccess.WRITE)
	fa.store_string(JSON.stringify(index, " "))
	fa.close()
	print("thumbs ", index.size(), " of ", keys.size(), " in ", Time.get_ticks_msec() - t0, " ms")


## paint captured layouts as they are over the flat backdrop the Inkbolt DOM captures use (#5A7896)
func _dom(names: PackedStringArray) -> void:
	var bg := ColorRect.new()
	bg.color = Color("5A7896")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var sc := InkScreen.new()
	add_child(sc)
	for n: String in names:
		var t0 := Time.get_ticks_msec()
		sc.show_layout(n)
		await sc.settle()
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(out_dir + "/" + n + ".png")
		print("dom ", n, " els=", sc.dom.els.size(), " ", Time.get_ticks_msec() - t0, " ms")
		_checks += 1
	sc.queue_free()
	bg.queue_free()
