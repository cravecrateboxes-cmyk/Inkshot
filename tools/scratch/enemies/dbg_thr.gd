extends SceneTree
func _init():
	var bw := ZoneBoxWorld.new()
	var hf := PackedFloat32Array(); hf.resize(161 * 161)
	for r in 161:
		for c in 161:
			hf[r * 161 + c] = sin(c * 0.1) * cos(r * 0.07)
	bw.terrains.append({"ox": -80.0, "oz": -80.0, "w": 160, "h": 160, "hf": hf}); bw.terrain_top = 1.0
	var W := EnemyWorld.open(bw, [{"name": "a", "ox": -60.0, "oz": -60.0, "w": 120, "h": 120}])
	var times := []
	for k in 200:
		var t0 := Time.get_ticks_usec()
		W.flow_tick(0, 1.0 / 60.0, k * 0.1, 0.0, 0.0)
		var dt_us := Time.get_ticks_usec() - t0
		times.append(dt_us)
		if dt_us > 1000: print("slow tick ", k, " ", dt_us)
		OS.delay_usec(16000)
	W.close()
	times.sort()
	print("median us ", times[100], " p90 ", times[180], " max ", times[199], " bfs ms ", W.flow_bfs_ms)
	quit()
