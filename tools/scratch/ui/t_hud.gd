extends SceneTree
# headless logic smoke test of the UI screens (no pictures): tools/gd.sh run -s res://../tools/scratch/ui/t_hud.gd
func _init() -> void:
	var H := InkHud.new()
	root.add_child(H)
	await process_frame
	H.health(64, 100)
	H.weapon({"id": "rivet", "name": "AR-22 Rivet", "cls": "rifle", "mag": 6, "magSize": 30, "reserve": 150})
	H.weapon({"mag": 0, "reloading": true, "reloadFrac": 0.5})
	H.slots([{"slot": 1, "cls": "pistol", "on": true}, {"slot": 2, "cls": "smg", "on": false}])
	H.stamina(0.4, true)
	H.feed("rifle", "Gunner", 2)
	H.toast("Zone 2 clear · Gate open", 2)
	H.toast("+25 HP", 2, "tick:hp")
	H.toast("Winded", 2, "call")
	H.hit("kill")
	H.arc(0.5)
	H.crosshair(2.0, 67.0, false)
	H.shield({"cur": 10, "max": 34, "rarity": "rare"})
	H.level(3, 1, {"lv": 3, "into": 100, "span": 900, "frac": 0.11}, 50)
	H.score(1, 3, 0, 5)
	H.pips(3, 1, 0)
	H.gems(12345)
	H.radar({"px": 0, "pz": 0, "yaw": 0.3, "robots": [{"x": 5, "z": -3, "alert": true}]})
	for i in 30:
		await process_frame
	var M := InkMenus.new()
	root.add_child(M)
	await process_frame
	M.pause({"level": 1, "name": "Farm Valley", "zone": 1, "zones": 3, "gems": 4120})
	M.results({"time": 192, "kills": 24, "corePct": 31, "deaths": 0, "gemsRobots": 48, "gemsClear": 25, "gemsNoDeath": 13, "gemsTotal": 86, "xp": 1240, "levelUp": true, "playerLevel": 3, "pointsUp": 1})
	M.fail()
	M.title({"slot": {"id": 1, "level": 1, "player_level": 14, "gems": 4120, "highest": 12, "xp_frac": 0.2}, "level_name": "Farm Valley"})
	M.settings({"fov": 100, "sfx": true}, "pause")
	M.intro({"level": 1, "name": "Farm Valley", "zones": 3, "line": "Hold the valley."})
	for i in 5:
		await process_frame
	print("T_HUD OK")
	quit()
