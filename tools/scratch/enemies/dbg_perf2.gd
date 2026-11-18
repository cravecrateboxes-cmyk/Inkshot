extends SceneTree
func _init():
	EnemyEnv.mute = true
	var ai := EnemyAI.new(); ai.draw = false; ai.hit_proxies = false
	root.add_child(ai)
	var bw := ZoneBoxWorld.new()
	var hf := PackedFloat32Array(); hf.resize(161 * 161)
	for r in 161:
		for c in 161:
			hf[r * 161 + c] = sin(c * 0.1) * cos(r * 0.07)
	bw.terrains.append({"ox": -80.0, "oz": -80.0, "w": 160, "h": 160, "hf": hf}); bw.terrain_top = 1.0
	var W := EnemyWorld.open(bw, [{"name": "a", "ox": -60.0, "oz": -60.0, "w": 120, "h": 120}], {"threaded": OS.get_environment("THR") != "0"})
	ai.set_world(W); ai.set_level(1)
	var pl := {"x": 0.0, "y": 0.0, "z": 0.0, "vx": 0.0, "vz": 0.0, "alive": true}
	var mix := ["crawler", "gunner", "bomber", "drone", "soldier", "mech", "grenadier", "rocketeer", "blader", "hawk", "jet"]
	if OS.get_environment("ONLY") != "": mix = OS.get_environment("ONLY").split(",")
	for i in 20:
		var a := i * TAU / 20.0
		ai.spawn_garrison(mix[i % mix.size()], sin(a) * 22.0, cos(a) * 22.0, a + PI, -2, {"state": "alert"})
	var tu := 0; var ts := 0
	for f in 300:
		var t0 := Time.get_ticks_usec()
		ai.update(1.0/60.0, {"player": pl, "hurt": func(s, d): pass})
		var t1 := Time.get_ticks_usec()
		ai.sync(1.0/60.0); ai.update_corpses(1.0/60.0)
		var t2 := Time.get_ticks_usec()
		if f >= 60: tu += t1 - t0; ts += t2 - t1
	W.close()
	if ai.rig: print("rig prof animate ", ai.rig.prof[0] / 240000.0 * 300 / 300, " write ", ai.rig.prof[1] / 300000.0, " mix ", ai.rig.prof[2] / 300000.0)
	print(OS.get_environment("ONLY"), " thr ", W.threaded, " update ms ", tu / 240000.0, " sync ms ", ts / 240000.0, " alive ", ai.alive())
	quit()
