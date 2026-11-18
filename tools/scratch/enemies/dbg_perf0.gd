extends SceneTree
func _init():
	EnemyEnv.mute = true
	var ai := EnemyAI.new(); ai.draw = false; ai.hit_proxies = false
	root.add_child(ai)
	ai.set_world(EnemyWorld.flat(120, []))
	ai.set_level(1)
	ai.init_ai()
	var N := 200
	var t0 := Time.get_ticks_usec()
	for i in N: ai.W.sync()
	var t1 := Time.get_ticks_usec(); print("W.sync us ", (t1 - t0) / float(N))
	for i in N: ai._close_slots(ai._pl)
	var t2 := Time.get_ticks_usec(); print("close_slots us ", (t2 - t1) / float(N))
	for i in N: ai._update_core(1.0/60.0, ai._ctx)
	var t3 := Time.get_ticks_usec(); print("update_core us ", (t3 - t2) / float(N))
	ai._ctx.hurt = func(s, d): pass
	for i in N: ai.troops.update_runtime(1.0/60.0, ai._ctx)
	var t4 := Time.get_ticks_usec(); print("troops us ", (t4 - t3) / float(N))
	for i in N: ai.jets.er_update(1.0/60.0, ai._ctx)
	var t5 := Time.get_ticks_usec(); print("jets us ", (t5 - t4) / float(N))
	for i in N: ai.update_cans(1.0/60.0)
	var t6 := Time.get_ticks_usec(); print("cans us ", (t6 - t5) / float(N))
	var pl := {"x": 0.0, "y": 0.0, "z": 0.0, "vx": 0.0, "vz": 0.0, "alive": true}
	var ctx := {"player": pl, "activeZone": 0, "hurt": func(s, d): pass}
	var t7 := Time.get_ticks_usec()
	for i in N: ai.update(1.0/60.0, ctx)
	var t8 := Time.get_ticks_usec(); print("update us ", (t8 - t7) / float(N))
	for i in N: ai.sync(1.0/60.0)
	var t9 := Time.get_ticks_usec(); print("sync us ", (t9 - t8) / float(N))
	quit()
