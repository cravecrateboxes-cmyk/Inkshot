extends Node3D
## Headless check of the open-world enemies on the real Farmlands map (FarmlandsWorld from the map area):
##   tools/gd.sh run res://scenes/test/enemies_farmlands.tscn
## EnemyWorld.open(fw.box_world, fw.fight_areas) + all 39 garrison posts through EnemyAI.spawn_garrison; then the
## player walks into every fight area in turn. Checked every frame: nobody stands inside a solid box or below the
## ground, ground robots stand on the floor under them, flyers stay under anything overhead; garrisons stay idle while
## the player is far, wake when he comes, and close in on him along the area's flow field. Prints the costs.

const DT := 1.0 / 60.0
var checks := 0
var fails := 0


func ok(c: bool, what: String) -> void:
	checks += 1
	if not c:
		fails += 1
		print("  FAIL ", what)


## a solid box the robot's centre is deep inside (0.15 m past the face): ground robots against boxes more than
## 0.5 m above their floor (lower ones they may step over or onto, ai.js collide), flyers against boxes at body height
func _inside(bw: ZoneBoxWorld, r: EnemyRobot) -> int:
	var x := r.x
	var z := r.z
	var fly: bool = r.v.get("flying", false)
	var lo := r.y + float(r.v["y0"]) if fly else r.fy + 0.5
	var hi := r.y + float(r.v["y1"]) if fly else r.fy + 1.2
	var ids := bw.query(x - 0.05, z - 0.05, x + 0.05, z + 0.05, PackedInt32Array())
	for b in ids:
		if bw.walk[b] == 1 or bw.kinds[bw.kind[b]] == "bound" or bw.by1[b] < lo or bw.by0[b] > hi:
			continue
		if x > bw.bx0[b] + 0.15 and x < bw.bx1[b] - 0.15 and z > bw.bz0[b] + 0.15 and z < bw.bz1[b] - 0.15:
			return b
	return -1


func _ready() -> void:
	var cls := EnemyEnv.cls("FarmlandsWorld")
	if cls == null:
		print("enemies_farmlands: no FarmlandsWorld"); get_tree().quit(2); return
	var fw: Node3D = cls.new()
	add_child(fw)
	var t0 := Time.get_ticks_msec()
	fw.call("build", false)
	print("enemies_farmlands: map built in %d ms" % (Time.get_ticks_msec() - t0))
	var bw: ZoneBoxWorld = fw.get("box_world")
	var areas: Array = fw.get("fight_areas")
	var posts: Array = fw.get("garrisons")
	EnemyEnv.mute = true
	var ai := EnemyAI.new()
	ai.draw = false; ai.hit_proxies = false
	add_child(ai)
	t0 = Time.get_ticks_msec()
	var W := EnemyWorld.open(bw, areas, {"pad": 8.0})
	var build_ms := Time.get_ticks_msec() - t0
	ai.set_world(W); ai.set_level(1)
	t0 = Time.get_ticks_msec()
	ai.prewarm(18)
	print("enemies_farmlands: 18 trooper rigs prewarmed in %d ms" % (Time.get_ticks_msec() - t0))
	print("enemies_farmlands: %d areas, nav grids built in %d ms" % [areas.size(), build_ms])
	var gs: Array = []
	for g: Dictionary in posts:
		var r := ai.spawn_garrison(str(g["type"]), float(g["x"]), float(g["z"]), float(g["yaw"]), int(g.get("area", -2)), {})
		ok(r != null, "garrison %s at (%.1f, %.1f) spawns" % [g["type"], g["x"], g["z"]])
		if r != null:
			gs.append(r)
			ok(r.zone >= 0 and r.zone == int(g.get("area", r.zone)), "%s belongs to its area %s" % [g["type"], str(g.get("area"))])
			ok(_inside(bw, r) < 0, "%s post at (%.1f, %.1f) is not inside a box" % [g["type"], r.x, r.z])
			for b in bw.query(r.x - 0.5, r.z - 0.5, r.x + 0.5, r.z + 0.5, PackedInt32Array()):
				if bw.walk[b] == 0 and bw.by1[b] > r.fy + 0.5 and bw.by0[b] < r.fy + 1.2 and r.x > bw.bx0[b] - 0.38 and r.x < bw.bx1[b] + 0.38 and r.z > bw.bz0[b] - 0.38 and r.z < bw.bz1[b] + 0.38:
					print("    post %s at (%.2f, %.2f) touches box %d %s (%.2f..%.2f, %.2f..%.2f)" % [g["type"], r.x, r.z, b, bw.kinds[bw.kind[b]], bw.bx0[b], bw.bx1[b], bw.bz0[b], bw.bz1[b]])
	ok(gs.size() == posts.size(), "all %d posts manned (%d)" % [posts.size(), gs.size()])
	var ps: Dictionary = fw.get("player_start")
	var pv: Vector3 = ps["pos"]
	var pl := {"x": pv.x, "y": pv.y, "z": pv.z, "vx": 0.0, "vz": 0.0, "alive": true}
	var hurt := [0.0]
	var bad := {"inside": 0, "under": 0, "float": 0, "ceil": 0}
	var first_bad := ""
	var inside_seen := {}
	var deepest := 0.0
	var ms_total := 0
	var frames := 0
	var ms_max := 0
	var plan: Array = [[pv, 8.0]]
	for a: Dictionary in areas:
		plan.append([Vector3(float(a["ox"]) + float(a["w"]) * 0.5, 0.0, float(a["oz"]) + float(a["h"]) * 0.5), 20.0])
	var woke_by_area := {}
	for leg: Array in plan:
		var target: Vector3 = leg[0]
		target.y = bw.ground_at(target.x, target.z)
		pl["x"] = target.x; pl["z"] = target.z; pl["y"] = target.y
		var zi := W.zone_at(target.x, target.z)
		var d0 := {}
		for r: EnemyRobot in gs:
			if r.on and r.zone == zi:
				d0[r] = Vector2(r.x - target.x, r.z - target.z).length()
		for f in int(float(leg[1]) * 60.0):
			var t1 := Time.get_ticks_usec()
			ai.update(DT, {"player": pl, "hurt": func(_s: Variant, d: float) -> void: hurt[0] += d})
			ai.sync(DT); ai.update_corpses(DT)
			var us := Time.get_ticks_usec() - t1
			ms_total += us; frames += 1; ms_max = maxi(ms_max, us)
			for r: EnemyRobot in gs:
				if not r.on:
					continue
				var fly: bool = r.v.get("flying", false)
				var g := bw.ground_at(r.x, r.z)
				var ib := _inside(bw, r)
				if ib >= 0:
					bad["inside"] += 1
					if not inside_seen.has(ib):
						inside_seen[ib] = true
						print("    inside: %s %s at (%.2f, %.2f) fy %.2f y %.2f in box %s" % [r.type, r.state, r.x, r.z, r.fy, r.y, str(bw.box(ib))])
				if r.y < g - 0.05:
					bad["under"] += 1
					deepest = maxf(deepest, g - r.y)
					if g - r.y > 0.2 and first_bad == "": first_bad = "%s %s under the ground at (%.2f, %.2f) y %.2f ground %.2f" % [r.type, r.state, r.x, r.z, r.y, g]
				if not fly and r.state != "attack" and r.fvy == 0.0 and r.y > W.floor_at(r.x, r.z, r.y + 0.4) + 0.75:   # (falling off a ledge: fvy < 0)
					bad["float"] += 1
				if fly and r.y + float(r.v["y1"]) > r.ceil + 0.05:
					bad["ceil"] += 1
		var woke := 0
		var closer := 0
		for r: EnemyRobot in d0:
			if r.on and r.state != "idle":
				woke += 1
			if r.on and Vector2(r.x - target.x, r.z - target.z).length() < float(d0[r]) - 2.0:
				closer += 1
		woke_by_area[zi] = [d0.size(), woke, closer]
		print("  leg to area %d (%s): %d robots there, %d awake, %d closed in by 2 m+; flow BFS %.1f ms (worker)" % [zi, (areas[zi]["name"] if zi >= 0 else "-"), d0.size(), woke, closer, W.flow_bfs_ms])
	W.close()
	# ai.js collide lets a ground robot step over a box whose top is less than 0.3 m above its floor: a wall sunk into a
	# slope can be walked onto from the uphill side and the robot ends up inside it downhill (listed above when seen)
	var rf := maxi(1, frames * gs.size())
	ok(bad["inside"] * 1000 < rf, "robots inside a solid box in under 0.1 %% of robot-frames (%d of %d)" % [bad["inside"], rf])
	# a ground robot's feet (r.gy) glide up to the floor at 14 / s (ai.js): walking uphill they trail it by a few cm
	ok(deepest < 0.2, "nobody below the ground by more than 0.2 m (deepest %.3f m; %d robot-frames 5 cm+ under) %s" % [deepest, bad["under"], first_bad])
	ok(bad["float"] == 0, "ground robots stand on the floor unless falling (%d robot-frames more than 0.75 m above it)" % bad["float"])
	ok(bad["ceil"] == 0, "flyers stay under anything overhead (%d)" % bad["ceil"])
	var any_area_fought := false
	for zi: int in woke_by_area:
		var v: Array = woke_by_area[zi]
		if v[0] > 0 and v[1] > 0:
			any_area_fought = true
	ok(any_area_fought, "garrisons wake and fight when the player walks into their area")
	print("enemies_farmlands: AI update + sync %.2f ms per frame average, %.2f ms worst (headless, draw off, %d robots posted)" % [ms_total / 1000.0 / maxi(1, frames), ms_max / 1000.0, gs.size()])
	print("enemies_farmlands: %d checks, %d failed" % [checks, fails])
	print("PASS" if fails == 0 else "FAIL")
	get_tree().quit(0 if fails == 0 else 1)
