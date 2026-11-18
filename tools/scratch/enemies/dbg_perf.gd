extends SceneTree
func _init():
	EnemyEnv.mute = true
	var ai := EnemyAI.new(); ai.draw = false; ai.hit_proxies = false
	root.add_child(ai)
	ai.set_world(EnemyWorld.flat(120, []))
	ai.set_level(1)
	var pl := {"x": 0.0, "y": 0.0, "z": 0.0, "vx": 0.0, "vz": 0.0, "alive": true}
	var only := OS.get_environment("ONLY")
	var mix := ["crawler", "gunner", "bomber", "drone", "soldier", "mech", "grenadier", "rocketeer", "blader", "hawk", "jet"]
	if only != "": mix = only.split(",")
	for i in int(OS.get_environment("N") if OS.get_environment("N") != "" else "20"):
		var a := i * TAU / 20.0
		var r := ai.spawn(mix[i % mix.size()], sin(a) * 15.0, cos(a) * 15.0, 0, sin(a) * 14.0, cos(a) * 14.0, {})
	for f in 60:
		ai.update(1.0/60.0, {"player": pl, "activeZone": 0, "hurt": func(s, d): pass}); ai.sync(1.0/60.0); ai.update_corpses(1.0/60.0)
	var tu := 0; var ts := 0; var tr := 0
	for f in 240:
		var t0 := Time.get_ticks_usec()
		ai.update(1.0/60.0, {"player": pl, "activeZone": 0, "hurt": func(s, d): pass})
		var t1 := Time.get_ticks_usec()
		ai.sync(1.0/60.0)
		var t2 := Time.get_ticks_usec()
		ai.update_corpses(1.0/60.0)
		tu += t1 - t0; ts += t2 - t1
	print(only, " update ms ", tu / 240000.0, " sync ms ", ts / 240000.0, " alive ", ai.alive())
	quit()
