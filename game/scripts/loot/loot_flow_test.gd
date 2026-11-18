extends Node
## Headless flow check: kills give XP / gems / loot, pickups work, the field kit equips guns and spends skill points,
## LV 10 opens the third slot, progress persists. Run: res://scenes/ui/loot_flow_test.tscn (prints ALL PASS / FAIL lines).

var fails := 0


func check(ok: bool, what: String) -> void:
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		fails += 1


func _ready() -> void:
	var sc: Node = load("res://scenes/levels/farmlands.tscn").instantiate()
	add_child(sc)
	await get_tree().process_frame
	await get_tree().process_frame
	sc.profile.persist = false
	var p = sc.player
	var lm: LootManager = sc.loot
	check(p.weapons.slot_max == 2 and p.weapons.loadout.size() == 2, "new profile: 2 slots, 2 guns")
	# kills: XP, kill stat, gems, loot
	var xp0: int = sc.profile.xp()
	var n := 0
	for e in get_tree().get_nodes_in_group("enemies"):
		if n >= 12:
			break
		e.take_hit({"damage": 99999.0, "cls": "rifle", "part": "body", "point": e.global_position})
		n += 1
	await get_tree().process_frame
	check(sc.profile.xp() > xp0, "kills give XP (+%d)" % (sc.profile.xp() - xp0))
	check(get_tree().get_nodes_in_group("loot_pickups").size() > 0, "kills drop gems / loot")
	check(int(sc.profile.slot.stats.kills) == 12, "kill stat counted")
	# pickups
	var rng := InkRng.mulberry32(5)
	lm.drop_item(InkLoot.make_item("shield", "rare", 3.0, rng), p.global_position)
	lm.drop_gun("handcannon", "blue", p.global_position)
	for pk in get_tree().get_nodes_in_group("loot_pickups"):
		pk.arm = 0.0
	var got := {}
	for i in 4:
		await get_tree().process_frame
		if lm.peek != null and lm.can_take:
			got[lm.peek.kind] = true
			lm._collect(lm.peek)
	check(got.has("gun") and got.has("item"), "E pickup: gun and item collected")
	check(sc.profile.arsenal().has("handcannon"), "weapon drop joins the arsenal")
	check(lm.shield != null, "first shield cell is worn and active")
	# level up to 10: third slot, skill points
	var up: int = sc.profile.add_xp(InkSkills.xp_for_level(10.0) - sc.profile.xp() + 5)
	lm._on_level_up(up)
	check(sc.profile.level() >= 10 and p.weapons.slot_max == 3, "LV 10 unlocks slot 3 (weapon_system.slot_max)")
	# field kit
	sc.kit.open(0)
	check(get_tree().paused and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE, "field kit pauses and frees the mouse")
	sc.profile.slot["arsenal"].append("buzz")
	sc.kit._click("slot:2")
	sc.kit._click("gun:buzz")
	sc.kit._act("equip")
	check(p.weapons.loadout.size() == 3 and p.weapons.loadout[2] == "buzz" and sc.profile.loadout().has("buzz"), "equip a gun into slot 3")
	sc.kit.tab = 1
	var before: int = sc.profile.points()
	sc.kit._click("skill:overload")
	sc.kit._click("buy")
	check(before > 0 and sc.profile.points() == before - 1 and p.weapons.mag_mul > 1.0, "spend a skill point (mag_mul %.2f)" % p.weapons.mag_mul)
	for i in 3:
		await get_tree().process_frame
	sc.kit.close()
	check(not get_tree().paused, "field kit closes and resumes")
	# persistence round trip
	var json: String = JSON.stringify(sc.profile.backend)
	var prof2 := InkProfile.new(false)
	prof2.backend = JSON.parse_string(json)
	InkSaves.save_slot(sc.profile.backend, sc.profile.slot, 1000.0)
	var s2: Variant = InkSaves.load_slot(sc.profile.backend, 1)
	check(s2 != null and int(s2["xp"]) == sc.profile.xp() and (s2["loadout"] as Array).size() == 3, "save slot round trip")
	# real file in user://: write, reload, clean up
	if FileAccess.file_exists(InkProfile.SAVE_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(InkProfile.SAVE_PATH))
	var disk := InkProfile.new(true)
	disk.load_or_new()
	disk.add_gems(77)
	disk.add_xp(500)
	disk.save()
	var back := InkProfile.new(true)
	back.load_or_new()
	check(FileAccess.file_exists(InkProfile.SAVE_PATH) and back.gems() == 77 and back.xp() == 500, "user:// save file written and reloaded")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(InkProfile.SAVE_PATH))
	print("ALL PASS" if fails == 0 else "%d FAILED" % fails)
	get_tree().quit(1 if fails > 0 else 0)
