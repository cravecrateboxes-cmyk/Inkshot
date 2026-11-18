extends SceneTree
class Proj:
	extends RefCounted
	var ev: Array = []
	func fire(x: float, y: float, z: float, dx: float, dy: float, dz: float, speed: float, dmg: float, src: Variant, vs: int) -> Dictionary:
		ev.append({"pos": Vector3(x, y, z), "r": Vector3(src.x, src.y, src.z), "type": src.type, "dir": Vector3(dx,dy,dz)})
		return {"dmg": dmg, "kind": ""}
	func explode(x: float, y: float, z: float, R: float, D: float, Dr: float, src: Variant = null) -> void:
		pass
var ai: EnemyAI
var pl := {"x": 0.0, "y": 0.0, "z": 0.0, "vx": 0.0, "vz": 0.0, "alive": true}
func step(n := 1) -> void:
	for i in n:
		ai.update(1.0/60.0, {"player": pl, "activeZone": 0, "hurt": func(s, d): pass})
		ai.sync(1.0/60.0)
		ai.update_corpses(1.0/60.0)
func _init():
	EnemyEnv.mute = true
	var proj := Proj.new()
	EnemyEnv.projectiles = proj
	ai = EnemyAI.new(); ai.draw = false
	root.add_child(ai)
	ai.set_world(EnemyWorld.flat(120, []))
	ai.set_level(1)
	for t in ["gunner", "drone", "hawk", "jet", "soldier", "mech"]:
		ai.clear(); proj.ev.clear()
		var r := ai.spawn(t, 0.0, -12.0, 0, 0.0, -12.0, {})
		r.state = "alert"; r.st = 0.0; r.y = r.hy if r.v.get("flying", false) else 0.0
		r.fy = 0.0; r.gy = 0.0; r.landY = 0.0; r.yaw = atan2(0.0, 12.0)
		if t == "jet": r.vcool = 99.0; r.dashCool = 99.0
		if t == "hawk": r.round = "bullet"
		for i in 600:
			step()
			if proj.ev.size() > 0: break
		if proj.ev.size() > 0:
			var e = proj.ev[0]
			print(t, " muzzle ", e["pos"], " robot ", e["r"], " d=", (e["pos"] as Vector3).distance_to(e["r"] + Vector3(0, 0.8, 0)), " dir ", e["dir"], " hy ", r.hy)
		else:
			print(t, " no fire, state ", r.state)
	quit()
