extends SceneTree
var ai: EnemyAI
var pl := {"x": 0.0, "y": 0.0, "z": 0.0, "vx": 0.0, "vz": 0.0, "alive": true}
var zone_on := 0
func step(n := 1) -> void:
	for i in n:
		ai.update(1.0/60.0, {"player": pl, "activeZone": zone_on, "hurt": func(s, d): pass})
		ai.sync(1.0/60.0)
		ai.update_corpses(1.0/60.0)
func _init():
	EnemyEnv.mute = true
	ai = EnemyAI.new(); ai.draw = false
	root.add_child(ai)
	ai.set_world(EnemyWorld.flat(120, []))
	ai.set_level(1)
	# jet spawn
	pl["z"] = 12.0
	var r := ai.spawn("jet", 0.0, 0.0, 0, 0.0, 1.5, {})
	for i in 60:
		step()
		if i >= 54: print(i+1, " ", r.state, " x=", r.x, " z=", r.z, " y=", r.y, " st=", r.st)
	ai.clear()
	# crawler behind
	zone_on = -1
	pl["z"] = 0.0
	var c := ai.spawn("crawler", 0.0, -10.0, 0, 0.0, -10.0, {})
	c.state = "idle"; c.st = 0; c.y = 0; c.yaw = atan2(0.0, 10.0) + PI; c.wanderT = 9.0
	for i in 15:
		step()
		print(i, " ", c.state, " yaw=", c.yaw, " sees=", c.seesPlayer, " x=", c.x, " z=", c.z)
	quit()
