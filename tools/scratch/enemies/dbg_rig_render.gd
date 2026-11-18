extends SceneTree
var ai: EnemyAI
var r: EnemyRobot
var f := 0
var pl := {"x": -0.5, "y": 0.0, "z": -10.5, "vx": 0.0, "vz": 0.0, "alive": true}
func _initialize():
	EnemyEnv.mute = true
	ai = EnemyAI.new(); ai.hit_proxies = false
	root.add_child(ai)
	ai.set_world(EnemyWorld.flat(200, [])); ai.W.stub = true
	ai.set_level(1)
	r = ai.spawn("soldier", -0.5, -19.5, -1, -0.5, -10.5, {})
	r.state = "alert"; r.st = 0.0; r.y = 0.0; r.can = null; r.landY = 0.0
func _process(_d):
	f += 1
	for i in 10:
		ai.update(1.0/60.0, {"player": pl, "activeZone": -1, "hurt": func(s, d): pass})
		ai.sync(1.0/60.0)
	if f > 2:
		var R = ai.rig.live.get("soldier0")
		var hb: int = R.sk.find_bone("DEF-hips")
		var hand: int = R.sk.find_bone("DEF-hand.R")
		print("f", f * 10, " r ", Vector3(r.x, r.y, r.z), " computed hips ", R.xf * ai.rig.bone_global(R, hb).origin, " skeleton hips ", R.sk.global_transform * R.sk.get_bone_global_pose(hb).origin, " root ", R.root.global_position, " sk ", R.sk.global_position, " vis ", R.root.is_visible_in_tree())
	if f > 8:
		quit()
	return false
