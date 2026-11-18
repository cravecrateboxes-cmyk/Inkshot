class_name ZoneLifts
extends RefCounted
## Lifts (zones.js makeElevator / doorState / Z.updateElevators). The cab mesh, its door leaves and every collision
## box are built by Inkbolt's makeElevator at export time; this is the part that runs: the cab shuttles between its
## two stops, waits, opens and shuts its doors, carries whoever stands inside, and keeps empty shaft openings shut.
##
## A lift L: { mesh (cab Node3D), group, x, z, c, s (cos / sin of its yaw), y0, top, wait, speed, h (height above y0),
##   dir, t, state ("wait" | "move"), fy (cab floor above its origin), iw, id (half inner width / depth), wh (wall
##   height), dw (half door width), lz [z0, z1] (landing door line), open (0..1), hold, door_t, slide,
##   moving: [{ b: box id, lo, hi }] (boxes that ride with the cab), door: box id (the cab's open side),
##   stop: [{ h, b: box id, leaves: [{ m: Node3D, sg }] }], leaves: [{ m, sg }] (cab door leaves) }


static func setup(zw: ZoneWorld, d: Dictionary) -> Dictionary:
	var L := {"mesh": zw._node(d["mesh"]), "group": zw._node(d.get("group")), "x": float(d["x"]), "z": float(d["z"]), "c": float(d["c"]), "s": float(d["s"]),
		"y0": float(d["y0"]), "top": float(d["top"]), "wait": float(d["wait"]), "speed": float(d["speed"]), "h": float(d["h"]), "dir": float(d["dir"]), "t": float(d["t"]),
		"state": String(d["state"]), "fy": float(d["fy"]), "iw": float(d["iw"]), "id": float(d["id"]), "wh": float(d["wh"]), "dw": float(d["dw"]),
		"lz": [float(d["lz"][0]), float(d["lz"][1])], "open": float(d["open"]), "hold": float(d["hold"]), "door_t": float(d["doorT"]), "slide": float(d["slide"]),
		"moving": [], "stop": [], "leaves": [], "door": ZoneWorld._box(d["door"])}
	for m: Dictionary in d["moving"]:
		var b := ZoneWorld._box(m["b"])
		L["moving"].append({"b": b, "lo": float(m["lo"]), "hi": float(m["hi"])})
		zw._dynamic[b] = true
	zw._dynamic[L["door"]] = true
	for st: Dictionary in d["stop"]:
		var sb := ZoneWorld._box(st["b"])
		var leaves := []
		for lv: Dictionary in st.get("leaves", []):
			leaves.append({"m": zw._node(lv["m"]), "sg": float(lv["sg"])})
		L["stop"].append({"h": float(st["h"]), "b": sb, "leaves": leaves})
		zw._dynamic[sb] = true
	for lv: Dictionary in d.get("leaves", []):
		L["leaves"].append({"m": zw._node(lv["m"]), "sg": float(lv["sg"])})
	return L


## zones.js doorState: the cab door and the landing it stands at follow L.open
static func door_state(zw: ZoneWorld, L: Dictionary) -> void:
	var at_stop: bool = L["state"] == "wait"
	var open: float = L["open"]
	zw.set_box_on(L["door"], not (at_stop and open > 0.85))
	for st: Dictionary in L["stop"]:
		var here := at_stop and absf(float(st["h"]) - float(L["h"])) < 0.01
		var o := open if here else 0.0
		zw.set_box_on(st["b"], not (here and open > 0.85))
		for lv: Dictionary in st["leaves"]:
			if lv["m"] != null:
				(lv["m"] as Node3D).position.x = float(lv["sg"]) * (float(L["dw"]) / 2.0 + o * float(L["slide"]))
	for lv: Dictionary in L["leaves"]:
		if lv["m"] != null:
			(lv["m"] as Node3D).position.x = float(lv["sg"]) * (float(L["dw"]) / 2.0 + (open if at_stop else 0.0) * float(L["slide"]))


## zones.js Z.updateElevators for one lift. riders: [{ x, z, y (feet), ride: Callable(dy) }]
static func update(zw: ZoneWorld, L: Dictionary, dt: float, riders: Array) -> void:
	var dh := 0.0
	var T: float = L["door_t"]
	var lc: float = L["c"]
	var ls: float = L["s"]
	if L["state"] == "wait":
		L["t"] = float(L["t"]) - dt
		if float(L["t"]) > T:
			L["open"] = minf(1.0, float(L["open"]) + dt / T) if T > 0.0 else 1.0
		else:
			# someone in the doorway (between the cab and the landing): hold the doors (up to 8 s), like a real lift
			var busy := false
			var floor_y := float(L["y0"]) + float(L["fy"]) + float(L["h"])
			if T > 0.0 and float(L["hold"]) < 8.0:
				for R: Dictionary in riders:
					var wx := float(R["x"]) - float(L["x"])
					var wz := float(R["z"]) - float(L["z"])
					var lx := wx * lc - wz * ls
					var lz := wx * ls + wz * lc
					var ry := float(R["y"])
					if absf(lx) < float(L["dw"]) + 0.4 and lz > float(L["id"]) - 0.5 and lz < float(L["lz"][1]) + 0.5 and ry > floor_y - 0.4 and ry < floor_y + 1.5:
						busy = true
			if busy and float(L["open"]) > 0.0:
				L["hold"] = float(L["hold"]) + dt
				L["t"] = T
				L["open"] = minf(1.0, float(L["open"]) + dt / T)
			else:
				L["open"] = maxf(0.0, float(L["open"]) - dt / T) if T > 0.0 else 0.0
			if float(L["t"]) <= 0.0 and float(L["open"]) <= 0.0:
				L["state"] = "move"
				L["hold"] = 0.0
	else:
		var nh := maxf(0.0, minf(float(L["top"]), float(L["h"]) + float(L["dir"]) * float(L["speed"]) * dt))
		dh = nh - float(L["h"])
		L["h"] = nh
		if (float(L["dir"]) > 0.0 and nh >= float(L["top"])) or (float(L["dir"]) < 0.0 and nh <= 0.0):
			L["state"] = "wait"
			L["t"] = float(L["wait"]) + T
			L["dir"] = -float(L["dir"])
			L["open"] = 0.0 if T > 0.0 else 1.0
			zw.lift_arrived.emit(L)
	if dh != 0.0:
		# everyone inside the cab rides: standing, jumping or crouching (feet between the floor and the cab roof)
		var fy := float(L["y0"]) + float(L["fy"]) + float(L["h"]) - dh
		for R: Dictionary in riders:
			var wx := float(R["x"]) - float(L["x"])
			var wz := float(R["z"]) - float(L["z"])
			var lx := wx * lc - wz * ls
			var lz := wx * ls + wz * lc
			var ry := float(R["y"])
			if absf(lx) < float(L["iw"]) + 0.05 and absf(lz) < float(L["id"]) + 0.1 and ry > fy - 0.3 and ry < fy + float(L["wh"]):
				(R["ride"] as Callable).call(dh)
		var base := float(L["y0"]) + float(L["fy"]) + float(L["h"])
		for m: Dictionary in L["moving"]:
			zw.set_box_y(m["b"], base + float(m["lo"]), base + float(m["hi"]))
		if L["mesh"] != null:
			(L["mesh"] as Node3D).position.y = float(L["y0"]) + float(L["h"])
	door_state(zw, L)
