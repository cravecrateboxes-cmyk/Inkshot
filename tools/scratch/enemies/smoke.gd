extends SceneTree
func _init():
	var ai := EnemyAI.new()
	root.add_child(ai)
	ai.set_world(EnemyWorld.flat(60, [[4, 0, -2, 6, 1.2, 0, "cover"]]))
	ai.set_level(1)
	var hurt := [0.0]
	var types := ai.VIS.keys()
	print("types ", types)
	var i := 0
	for t in types:
		var r := ai.spawn(t, -10 + i * 2.0, -12, 0, -10 + i * 2.0, -10, {})
		print(t, " spawned ", r != null)
		i += 1
	var pl := {"x": 0.0, "y": 0.0, "z": 6.0, "vx": 0.0, "vz": 0.0, "alive": true}
	for f in 900:
		ai.update(1.0 / 60.0, {"player": pl, "activeZone": 0, "hurt": func(src, d): hurt[0] += d})
		ai.sync(1.0 / 60.0)
		ai.update_corpses(1.0 / 60.0)
		if f % 300 == 299:
			var s := []
			for r in ai.robots:
				if r.on:
					s.append("%s:%s%s(%.1f,%.1f,%.1f)" % [r.type, r.state, (":" + r.act) if r.act != "" else "", r.x, r.y, r.z])
			print(f, " ", " ".join(s))
	print("hurt total ", hurt[0], " shots ", ai.shots_fired, " knock ", pl.get("knockX", 0), " rig live ", ai.rig.live.size() if ai.rig else -1)
	for r in ai.robots:
		if r.on:
			ai.damage(r, 99999.0, {}, func(rr): pass)
	for f in 240:
		ai.update(1.0 / 60.0, {"player": pl, "activeZone": 0})
		ai.sync(1.0 / 60.0)
		ai.update_corpses(1.0 / 60.0)
	print("alive ", ai.alive(), " dying ", ai.rig.dying.size() if ai.rig else -1)
	ai.queue_free()
	quit()
