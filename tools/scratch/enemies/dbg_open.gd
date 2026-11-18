extends SceneTree
func terrain_h(x: float, z: float) -> float:
	return 1.6 * sin(x * 0.07) * cos(z * 0.05) + 0.6 * sin(x * 0.21 + z * 0.17) + 0.02 * x
func _init():
	var bw := ZoneBoxWorld.new()
	var ox := -80.0; var oz := -80.0; var tw := 160; var th := 160
	var hf := PackedFloat32Array(); hf.resize((tw + 1) * (th + 1))
	var top := -1e9
	for r in th + 1:
		for c in tw + 1:
			var y := terrain_h(ox + c, oz + r)
			hf[r * (tw + 1) + c] = y; top = maxf(top, y)
	bw.terrains.append({"ox": ox, "oz": oz, "w": tw, "h": th, "hf": hf}); bw.terrain_top = top
	for hb in [[-20.0, -10.0, 8.0, 6.0], [10.0, 5.0, 6.0, 10.0], [-5.0, 25.0, 12.0, 5.0], [25.0, -30.0, 7.0, 7.0]]:
		var g := bw.ground_at(hb[0] + hb[2] * 0.5, hb[1] + hb[3] * 0.5)
		bw.add(hb[0], g - 1.0, hb[1], hb[0] + hb[2], g + 4.0, hb[1] + hb[3], "wall")
	for sz in [60, 120]:
		var t0 := Time.get_ticks_usec()
		var W := EnemyWorld.open(bw, [{"name": "a", "ox": -sz / 2.0, "oz": -sz / 2.0, "w": sz, "h": sz}], {"threaded": false})
		var tb := (Time.get_ticks_usec() - t0) / 1000.0
		var Z = W.zones[0]
		print(sz, " build ms ", tb, " layers ", Z.nav.layers, " nodes ", Z.nav.dist.size())
		for k in 6:
			var t1 := Time.get_ticks_usec()
			Z.back.flow_field(k * 3.0 - 8.0, 2.0, 0.0)
			print("  bfs ms ", (Time.get_ticks_usec() - t1) / 1000.0)
	quit()
