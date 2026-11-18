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
	for a3: String in OS.get_cmdline_user_args():
		if a3.begins_with("--hud="):
			await _hud_states(a3.substr(6).split(","))
		if a3.begins_with("--kit="):
			await _kit_states(a3.substr(6).split(","))
		if a3.begins_with("--menus="):
			await _menu_states(a3.substr(8).split(","))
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
		get_viewport().get_texture().get_image().save_png(out_dir + "/raw-" + n + ".png")
		print("dom ", n, " els=", sc.dom.els.size(), " ", Time.get_ticks_msec() - t0, " ms")
		_checks += 1
	sc.queue_free()
	bg.queue_free()


## the HUD driven through its API with the same calls tools/scratch/ui/dom_hud.js makes in Inkbolt (flat backdrop)
func _hud_states(names: PackedStringArray) -> void:
	var bg := ColorRect.new()
	bg.color = Color("5A7896")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var H := InkHud.new()
	add_child(H)
	await get_tree().process_frame
	H.set_process(false)
	var base := func() -> void:
		H.health(100, 100)
		H.health(64, 100)
		H.weapon({"id": "rivet", "name": "AR-22 Rivet", "cls": "rifle", "mag": 22, "magSize": 30, "reserve": 150, "reloading": false, "reloadFrac": 0.0})
		H.slots([{"slot": 1, "cls": "pistol", "name": "P-12 Warden", "on": false}, {"slot": 2, "cls": "smg", "name": "KV-9 Buzzsaw", "on": false}, {"slot": 3, "cls": "rifle", "name": "AR-22 Rivet", "on": true}])
		H.stamina(0.55, false)
		H.shield({"cur": 23, "max": 34, "charging": false, "rarity": "common"})
		H.level(1, 0, {"lv": 1, "into": 0, "span": 949, "frac": 0.0}, 0)
		H.score(1, 3, 0, 28)
		H.pips(3, 0, 0)
		H.gems(4120)
	for n: String in names:
		H._process(0.0)
		base.call()
		match n:
			"hud-fight":
				H.feed("pistol", "Crawler", 1, "P-12 Warden")
				H.feed("smg", "Crawler", 1, "KV-9 Buzzsaw")
				H.feed("rifle", "Gunner", 2, "AR-22 Rivet")
			"hud-fight-hit":
				H.hit("kill")
				H.arc(0.9)
				H.arc(-2.2)
				H.damage_flash(0.45)
			"hud-hurt":
				H.health(22, 100)
				H.weapon({"mag": 0, "reloading": true, "reloadFrac": 0.6})
				H.pickup("KV-9 Buzzsaw", "smg")
				H.stamina(0.3, true)
			_:
				if n.begins_with("hud-v-"):
					_hud_variant(H, n.trim_prefix("hud-v-"))
				elif n.begins_with("peek-"):
					_hud_variant(H, n)
		H._process(0.0)
		for k in 8:
			H._chip(1.0)   # the damage chip has drained in the capture (1.5 s after the hit)
		H.sc.dom.refresh()
		await H.sc.settle()
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(out_dir + "/" + n + ".png")
		_checks += 1
		print("hud ", n)
		# back to the base state
		H.reset()
		H.hit_t = 0.0
		H._show("hitmark", "off")
		for a: Dictionary in H.arcs:
			a["t"] = 0.0
		H.damage_flash(0.0)
		H.feed_rows.clear()
		H._layout_feed()
		H.use(null)
		H.elim(false)
		H.dim(0.0)
		H.kit(null, -1)
		H.cloak("")
		H.peek("drop", null)
		H.peek("gear", null)
	H.queue_free()
	bg.queue_free()


func _hud_variant(H: InkHud, v: String) -> void:
	match v:
		"shield-rare": H.shield({"cur": 23, "max": 34, "rarity": "rare"})
		"shield-epic": H.shield({"cur": 23, "max": 34, "rarity": "epic", "perk": {"id": "overcharge"}, "boostT": 0.0})
		"shield-epic-lit": H.shield({"cur": 23, "max": 34, "rarity": "epic", "perk": {"id": "overcharge"}, "boostT": 1.0})
		"shield-legendary": H.shield({"cur": 23, "max": 34, "rarity": "legendary", "perk": {"id": "nova"}, "nova": false})
		"shield-legendary-lit": H.shield({"cur": 23, "max": 34, "rarity": "legendary", "perk": {"id": "nova"}, "nova": true})
		"shield-empty": H.shield({"cur": 0, "max": 34, "rarity": "common"})
		"shield-charging": H.shield({"cur": 12, "max": 34, "charging": true, "rarity": "common"})
		"shield-none": H.shield(null)
		"hp-low": H.health(22, 100)
		"hp-full": H.health(100, 100)
		"st-full": H.stamina(1.0, false)
		"st-slide": H.stamina(0.55, true)
		"st-low": H.stamina(0.1, false)
		"wp-low": H.weapon({"mag": 6})
		"wp-empty": H.weapon({"mag": 0})
		"wp-out": H.weapon({"mag": 0, "reserve": 0})
		"wp-reload": H.weapon({"mag": 0, "reloading": true, "reloadFrac": 0.6})
		"wp-melee": H.weapon({"id": "dagger", "name": "Field Dagger", "cls": "melee", "mag": 0, "magSize": 0, "reserve": 0, "reloading": false})
		"wp-inf": H.weapon({"id": "pip", "name": "P-12 Warden", "cls": "pistol", "mag": 12, "magSize": 12, "reserve": INF})
		"xp-pts": H.level(5, 2, {"lv": 5, "into": 460, "span": 949, "frac": 0.485}, 0)
		"xp-gain":
			H.level(5, 0, {"lv": 5, "into": 340, "span": 949, "frac": 0.358}, 0)
			H.level(5, 0, {"lv": 5, "into": 460, "span": 949, "frac": 0.485}, 120)
		"xp-max": H.level(30, 0, {"lv": 30, "into": 0, "span": 0, "frac": 0.0}, 0)
		"hit-hit": H.hit("hit")
		"hit-core": H.hit("core")
		"hit-kill": H.hit("kill")
		"score-zero":
			H.score(3, 3, 0, 0)
			H.pips(3, 2, 2)
		"toast-yl": H.toast("Zone 2 clear · Gate open", 99)
		"toast-plain": H.toast("Shield broken · Find cover", 99)
		"toast-level": H.toast("LEVEL UP · LV 6 · +1 skill point (Tab)", 99)
		"ticker":
			H.toast("+25 HP", 99, "tick:hp")
			H.toast("+30 ammo", 99, "tick:ammo")
			H.toast("Tin Cell · Shield equipped", 99, "tick:gear")
			H.toast("Field Dagger (V)", 99, "tick")
		"calls":
			H.toast("Winded", 99, "call")
			H.toast("Fast reload · Tap (R) early", 99, "call")
		"call-one": H.toast("Shield charging", 99, "call")
		"note": H.toast("Bag full (12/12) · drop or scrap gear in the Inventory (Tab)", 99, "note")
		"pickup": H.pickup("KV-9 Buzzsaw", "smg")
		"pickup-melee": H.pickup("Katana", "melee")
		"use": H.use({"key": "E", "text": "Take AR-22 Rivet", "sub": "Rare · LV 4", "color": "#3D8BFF"})
		"kit": H.kit("Field Dagger", 3)
		"kit-none": H.kit("Katana", 0)
		"kit-gren": H.kit(null, 2)
		"elim": H.elim(true, "CRAWLER", 3, 2)
		"cloak-ready": H.cloak("ready", 1.0, "UNDERCOVER")
		"cloak-on": H.cloak("on", 0.5, "6s")
		"cloak-cool": H.cloak("cool", 0.3, "12")
		"scope": H.scope(1.0)
		"hurt": H.damage_flash(1.0)
		"dim": H.dim(0.5)
		"slots-2": H.slots([{"slot": 1, "cls": "pistol", "on": true}, {"slot": 2, "cls": "sniper", "on": false}])
		"slots-shotgun": H.slots([{"slot": 1, "cls": "shotgun", "on": false}, {"slot": 2, "cls": "rocket", "on": true}, {"slot": 3, "cls": "sniper", "on": false}])
		"peek-gun", "peek-item":
			H.profile = fixture_profile()
			if v == "peek-gun":
				H.peek("drop", {"id": "rivet", "tier": "orange", "level": 1, "roll": null, "wx": 0, "wy": 0, "wz": 0})
			else:
				var it: Dictionary = {}
				for x: Dictionary in H.profile.gear()["inv"]:
					if String(x["type"]) == "shield" and String(x["rarity"]) == "rare":
						it = x
				H.peek("gear", {"item": it, "uid": 77, "wx": 0, "wy": 0, "wz": 0})
			var root := H._cur("peekCard")
			root["s"]["opacity"] = "1"
			root["tf"] = "matrix(1, 0, 0, 1, 700, 150)"
			root.erase("_m")
			H.sc.dom._prepare(root)
		_:
			if v.begins_with("loot-"):
				var items: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://scripts/bench/data/ui_loot_items.json"))
				var parts := v.trim_prefix("loot-").split("-")
				var it: Variant = items.get(parts[1] + "-" + parts[0])
				if it is Dictionary:
					var notes := {"mag-legendary": "Fitted to AR-22 Rivet", "shield-rare": "Shield equipped", "armor-legendary": "Vest equipped"}
					H.loot(it, notes.get(parts[1] + "-" + parts[0], "In your bag"))


## the profile of the Inkbolt captures (tools/scratch/ui/dom_dump2.js: level 12 cleared, 4120 gems, rivet / buzz / pip
## carried, shields, vests and attachments): scripts/bench/data/ui_save.json is that page's save
static func fixture_profile(spent := false, tall := false) -> InkProfile:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://scripts/bench/data/ui_save%s.json" % ("1080" if tall else "")))
	var p := InkProfile.new(false)
	var slot: Dictionary = d["slot"]
	slot["gear"] = InkLoot.migrate_gear(d["gear"])
	if not (slot.get("gunTier") is Dictionary):
		slot["gunTier"] = {}
	if spent:
		var d2: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://scripts/bench/data/%s.json" % ("ui_save1080_2" if tall else "ui_save2")))
		slot["skills"] = d2["slot"]["skills"]
		slot["xp"] = d2["slot"]["xp"]
	p.slot = slot
	return p


func _shot(n: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out_dir + "/" + n + ".png")
	_checks += 1
	print("shot ", n)


func _flat_bg() -> ColorRect:
	var bg := ColorRect.new()
	bg.color = Color("5A7896")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	return bg


## field kit tabs and item cards with the capture's profile (same selections as dom_dump2.js 'kit')
func _kit_states(names: PackedStringArray) -> void:
	var bg := _flat_bg()
	var K := FieldKit.new()
	add_child(K)
	await get_tree().process_frame
	for n: String in names:
		var tall := get_viewport().get_visible_rect().size.y * get_viewport().get_stretch_transform().get_scale().y >= 900.0
		K.set_profile(fixture_profile(n.begins_with("skills-spent") or n == "character", tall))
		# the capture's carried guns' ammo (dom_dump2.js: rivet 30/48 240, buzz 30/36 240, pip 47/47 250; pip in hand)
		K.ammo = [{"id": "rivet", "mag": 30, "size": 48, "spare": 240}, {"id": "buzz", "mag": 30, "size": 36, "spare": 240}, {"id": "pip", "mag": 47, "size": 47, "spare": 250, "cur": true}]
		K.is_open = true
		K.visible = true
		K.tab = 0
		K.sel = {"k": "slot", "i": 2}
		K.slot_cur = 2 if n == "inventory" else 0
		match n:
			"inventory":
				K.sel = {"k": "slot", "i": 2}
			"card-gun-slot0":
				K.sel = {"k": "slot", "i": 0}
			"card-gun-backpack":
				K.sel = {"k": "gun", "id": "handcannon"}
			"card-empty-chip":
				K.sel = {"k": "empty", "w": "buzz", "slot": "grip"}
			"skills", "skills-spent":
				K.tab = 1
				K.skill_sel = "overload"
			"character":
				K.tab = 2
				K.max_hp = 310.0
				K.run = {"level": 1, "name": "Pine Ridge", "time": 5, "kills": 0, "retries": 3, "deaths": 0}
			_:
				if n.begins_with("card-"):
					var parts := n.trim_prefix("card-").split("-")
					for it: Dictionary in K.profile.gear()["inv"]:
						if String(it["rarity"]) == parts[0] and String(it["type"]) == ("armor" if parts[1] == "vest" else parts[1]):
							K.sel = {"k": "item", "id": String(it["id"])}
							break
		K.render()
		await K.sc.settle()
		await _shot(n)
	K.queue_free()
	bg.queue_free()


func _menu_states(names: PackedStringArray) -> void:
	var bg := _flat_bg()
	var M := InkMenus.new()
	add_child(M)
	await get_tree().process_frame
	for n: String in names:
		M.intro_sc.visible = false
		match n:
			"pause":
				M.pause({"level": 1, "name": "Pine Ridge", "zone": 1, "zones": 3, "gems": 4120})
			"settings":
				M.settings({"fov": 100, "graphics": "auto", "reduceFlash": false}, "pause")
			"results":
				M.results({"time": 192, "kills": 24, "corePct": 31, "deaths": 0, "gemsRobots": 48, "gemsClear": 25, "gemsNoDeath": 13, "gemsTotal": 86, "xp": 1240, "levelUp": true, "playerLevel": 3, "pointsUp": 1})
			"fail":
				M.fail()
			"title-continue":
				M.title({"slot": {"id": 1, "level": 1, "player_level": 14, "gems": 4120, "highest": 12, "campaign": 69, "xp_frac": 0.0, "saved_ago": "just now"}, "level_name": "Pine Ridge", "tip": 1})
			"title-first-run":
				M.title({"slot": null, "level_name": "Toy Town", "tip": 3})
			"loader":
				M.hide_menu()
				var LD := InkLoader.new()
				add_child(LD)
				await get_tree().process_frame
				LD.fixed_t = 6.0
				LD.show_loader({"level": 2, "name": "Backyard", "line": "Level 1 cleared · 24 robots · 03:12 · +86 gems"})
				LD.progress(0.7)
				for k in 6:
					await get_tree().process_frame
				await LD.sc.settle()
				await _shot(n)
				LD.queue_free()
				continue
			"level-intro":
				M.hide_menu()
				M.intro({"level": 1, "name": "Pine Ridge", "zones": 3, "line": "Robots have overrun the ridge trail. Clear each valley to open the gate to the next."}, 1.0e9)
		await M.sc.settle()
		await _shot(n)
	M.queue_free()
	bg.queue_free()
