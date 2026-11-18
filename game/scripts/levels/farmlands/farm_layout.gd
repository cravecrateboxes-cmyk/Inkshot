class_name FarmLayout
extends RefCounted
## Where everything stands on the Farmlands map: the village round its square, the fields with their crop rows and
## hedgerows, the roads' furniture, the stream's banks and bridges, the windmill ridge, the relay camp, the factory
## yard, the evac field, the drop knoll, the woods and the far land. Kit pieces at their authored scale; collision
## from their own boxes. Also the anchors, fight areas, garrison posts, movement bounds, decals and clutter.
## Deterministic: every random choice comes from seeded generators.

const R90 := PI / 2.0
## crops: the near plant (instanced, dither-faded over fade metres), row and plant spacing, the far row ridge
const CROPS := {
	"wheat": {"near": "farm:WheatClump", "row": 0.62, "step": 0.4, "fade": Vector2(48.0, 64.0), "far": "farm:WheatRow_far", "cards": true},
	"corn": {"near": "farm:CornPlant", "row": 0.95, "step": 0.5, "fade": Vector2(70.0, 90.0), "far": "farm:CornRow_far", "cards": true},
	"cabbage": {"near": "farm:CabbageHead", "row": 0.85, "step": 0.62, "fade": Vector2(70.0, 90.0), "far": "", "cards": false},
}
## the light stand-in of a wood tree beyond 190 m (the kit's own backdrop trees)
const FAR_TREE := {"frontier:Grove_A": "frontier:Backdrop_Fir", "frontier:Grove_B": "frontier:Backdrop_Fir", "frontier:Pine_A": "frontier:Backdrop_PineLow",
	"frontier:Pine_B": "frontier:Backdrop_Pine", "frontier:Pine_C": "frontier:Backdrop_Pine"}

var fw: FarmlandsWorld
var kit: FarmKit
var T: FarmTerrain
var rng := RandomNumberGenerator.new()
var dress: FarmDress
var rotors: Array = []          # [x, y, z, yaw, piece, speed, phase]
var wheels: Array = []
var report := {}


func _init(w: FarmlandsWorld) -> void:
	fw = w
	kit = w.kit
	T = w.terrain
	rng.seed = 1959
	dress = FarmDress.new(T, w.box_world)


# ------------------------------------------------------------------------------------------------ helpers

func put(name: String, x: float, z: float, yaw := 0.0, opts := {}) -> Transform3D:
	return kit.put(name, x, z, yaw, opts)


## yaw that turns a piece's local +Z (its front) toward (tx, tz)
static func face(x: float, z: float, tx: float, tz: float) -> float:
	return atan2(tx - x, tz - z)


## yaw that lays a piece's local +X along a -> b
static func along(a: Vector2, b: Vector2) -> float:
	return atan2(-(b.y - a.y), b.x - a.x)


## pieces in a run from a to b, every step metres (walls, fences, hedges): names cycle, each turned along the line
func run(names: Array, a: Vector2, b: Vector2, step: float, opts := {}) -> void:
	var L := a.distance_to(b)
	var n := maxi(1, roundi(L / step))
	var yaw := along(a, b) + float(opts.get("turn", 0.0))
	var skip: Array = opts.get("gaps", [])
	for k in n:
		var t := (k + 0.5) / n
		var p := a.lerp(b, t)
		var gap := false
		for g: Vector2 in skip:
			if p.distance_to(g) < float(opts.get("gap_r", 2.5)):
				gap = true
		if gap:
			continue
		if opts.get("avoid_roads", true) and T.road_dist(p.x, p.y) < 4.5:
			continue
		if T.stream_dist(p.x, p.y) < FarmPlan.STREAM_HALF + 1.2:
			continue
		var nm: String = names[(k + int(opts.get("seed", 0))) % names.size()]
		var o := opts
		if nm.begins_with("farm:Hedge_"):
			o = opts.duplicate()
			o["lod"] = [nm + "_far", 120.0]
		put(nm, p.x, p.y, yaw + (PI if opts.get("flip", false) and rng.randf() < 0.5 else 0.0), o)


## places nothing may stand on: the helipad, the middle of the square, the drop point
const KEEP_CLEAR := [[-78.0, 128.0, 9.5], [-45.0, 45.0, 7.0], [0.0, 165.0, 4.0]]

func clear(x: float, z: float, r: float, roads := 3.0) -> bool:
	if T.road_dist(x, z) < roads + r or T.stream_dist(x, z) < FarmPlan.STREAM_HALF + 1.0 + r:
		return false
	for k: Array in KEEP_CLEAR:
		if Vector2(x - float(k[0]), z - float(k[1])).length() < float(k[2]) + r:
			return false
	var out := PackedInt32Array()
	fw.box_world.query(x - r, z - r, x + r, z + r, out)
	for id in out:
		if fw.box_world.no_ray[id] == 0:
			return false
	return true


func scatter(names: Array, cx: float, cz: float, rad: float, n: int, opts := {}) -> int:
	var placed := 0
	var tries := 0
	while placed < n and tries < n * 8:
		tries += 1
		var a := rng.randf() * TAU
		var d := sqrt(rng.randf()) * rad
		var x := cx + cos(a) * d
		var z := cz + sin(a) * d
		if not clear(x, z, float(opts.get("r", 1.2)), float(opts.get("roads", 3.0))):
			continue
		if opts.has("not_field") and T.field_at(x, z) >= 0:
			continue
		put(names[rng.randi() % names.size()], x, z, rng.randf() * TAU, opts)
		placed += 1
	return placed


# ------------------------------------------------------------------------------------------------ the map

func place_all() -> void:
	_anchors()
	_village()
	_mill()
	_stream()
	_windmills()
	_relay()
	_factory()
	_evac()
	_drop()
	_roadside()
	_orchard()
	_tors()
	_paddocks()
	_fields()
	_fill_cover()
	_power_line()
	_woods()
	_far()
	_bounds()
	_meadow()
	_garrisons()
	dress.decals_and_clutter(kit)


func _anchors() -> void:
	var A := {"DROP": FarmPlan.DROP, "VILLAGE": FarmPlan.VILLAGE, "RELAY": FarmPlan.RELAY, "FACTORY": FarmPlan.FACTORY, "WINDMILLS": FarmPlan.WINDMILLS, "EVAC": FarmPlan.EVAC}
	for k: String in A:
		var p: Vector3 = A[k]
		fw.anchors[k] = Vector3(p.x, T.height_at(p.x, p.z), p.z)
	fw.player_start = {"pos": fw.anchors["DROP"], "yaw": 0.06}
	fw.fight_areas = [
		{"name": "drop", "ox": -40.0, "oz": 118.0, "w": 90.0, "h": 72.0},
		{"name": "fields", "ox": -25.0, "oz": 62.0, "w": 100.0, "h": 56.0},
		{"name": "village", "ox": -95.0, "oz": 2.0, "w": 90.0, "h": 90.0},
		{"name": "windmills", "ox": -165.0, "oz": -95.0, "w": 75.0, "h": 120.0},
		{"name": "relay", "ox": 72.0, "oz": -28.0, "w": 75.0, "h": 72.0},
		{"name": "factory", "ox": -58.0, "oz": -152.0, "w": 116.0, "h": 112.0},
		{"name": "evac", "ox": -112.0, "oz": 96.0, "w": 70.0, "h": 66.0},
	]


# the village round its square: houses facing in, the well and the market stalls on the square, gardens, the water
# tower, carts, barrels, lamps
func _village() -> void:
	var S := Vector2(FarmPlan.VILLAGE.x, FarmPlan.VILLAGE.z)
	# flagstones over the middle of the square
	for gx in range(-9, 10):
		for gz in range(-8, 9):
			var x := S.x + gx
			var z := S.y + gz
			if Vector2(gx, gz).length() > 9.5 + 0.6 * sin(gx * 1.7 + gz):
				continue
			var nm: String = ["castle:Cobble", "castle:CobbleB", "castle:CobbleWornA", "castle:CobbleWornB"][(gx * 7 + gz * 3 + 40) % 4]
			put(nm, x + 0.5, z + 0.5, R90 * ((gx + gz) & 3), {"kind": "none", "dy": 0.03, "shade": 0.0, "fit": "centre", "no_shadow": true})
	put("castle:Landmark_Well", S.x - 4.0, S.y + 1.0, 0.3, {"kind": "wall"})
	# houses: [piece, x, z] facing the square
	var houses := [
		["frontier:Smithy", -62.0, 23.0], ["frontier:Bunkhouse", -27.0, 22.0], ["frontier:House", -70.0, 42.0],
		["frontier:Smithy", -69.0, 61.0], ["frontier:Office", -21.0, 31.0], ["frontier:CookShack", -22.0, 61.0],
		["frontier:Cabin", -61.0, 76.0], ["frontier:House", -82.0, 24.0], ["frontier:House", -24.0, 4.0],
		["frontier:Stable", -64.0, 2.0],
	]
	for h: Array in houses:
		var x: float = h[1]
		var z: float = h[2]
		var yaw := snappedf(face(x, z, S.x, S.y), R90)
		put(h[0], x, z, yaw, {"kind": "wall", "shade": 0.55})
	put("frontier:Landmark_Lookout", -86.0, 50.0, 0.4, {"kind": "wall", "shade": 0.5})
	# market stalls and the things of a working square
	put("castle:Stall_A", -53.0, 36.0, face(-53, 36, S.x, S.y), {"kind": "cover"})
	put("castle:Stall_B", -55.0, 53.0, face(-55, 53, S.x, S.y), {"kind": "cover"})
	put("castle:Stall_C", -35.0, 38.0, face(-35, 38, S.x, S.y), {"kind": "cover"})
	put("castle:Cart_Hay", -36.0, 55.0, 2.1)
	put("castle:Cart_Barrels", -57.0, 45.0, 1.3)
	put("frontier:Wagon", -31.0, 15.0, 0.4)
	put("frontier:Trough", -41.0, 52.0, R90)
	for b: Array in [[-50.0, 31.0], [-33.0, 46.0], [-58.0, 59.0], [-39.0, 32.0], [-52.0, 58.0]]:
		put(["castle:BarrelStack", "castle:Crates", "castle:Sacks", "frontier:Barrels", "castle:SupplyA"][rng.randi() % 5], b[0], b[1], rng.randf() * TAU)
	for l: Array in [[-38.0, 30.0], [-52.0, 30.0], [-38.0, 60.0], [-52.0, 61.0], [-30.0, 47.0]]:
		put("frontier:LampPost", l[0], l[1], face(l[0], l[1], S.x, S.y), {"kind": "prop"})
	# gardens: fences, trees, flower beds
	for t: Array in [[-77.0, 33.0], [-79.0, 66.0], [-14.0, 46.0], [-12.0, 18.0], [-73.0, 12.0], [-50.0, 12.0], [-34.0, 73.0], [-90.0, 38.0], [-15.0, 70.0]]:
		put(["garden:Tree_Oak", "garden:Tree_Lime", "garden:Tree_Blossom", "garden:Tree_Oak"][rng.randi() % 4], t[0], t[1], rng.randf() * TAU)
	run(["frontier:FenceFull"], Vector2(-80, 72), Vector2(-80, 84), 1.0, {"turn": R90})
	run(["frontier:FenceFull"], Vector2(-80, 84), Vector2(-66, 84), 1.0, {"turn": R90})
	run(["frontier:FenceFull"], Vector2(-12, 54), Vector2(-12, 70), 1.0, {"turn": R90})
	run(["castle:Fence"], Vector2(-95, 15), Vector2(-95, 34), 1.0)
	run(["castle:Fence"], Vector2(-14, 24), Vector2(-14, 40), 1.0)
	for b: Array in [[-74.0, 52.0], [-17.0, 52.0], [-68.0, 32.0], [-28.0, 66.0]]:
		put(["castle:HerbBedA", "castle:HerbBedB"][rng.randi() % 2], b[0], b[1], R90 * (rng.randi() % 4), {"kind": "prop"})


# the mill on the stream by the east bridge, its wheel turning in the water
func _mill() -> void:
	put("frontier:Stable", 52.0, 52.0, face(52, 52, 40, 43) + 0.0, {"kind": "wall", "shade": 0.5})
	put("frontier:LogPile", 60.0, 40.0, 0.3)
	put("frontier:Firewood", 47.0, 61.0, 1.2)
	put("frontier:Cart", 58.0, 63.0, 2.4)


# fields: crop rows inside, hedgerows round them (a gate gap on the side nearest a road, fences or walls where the
# field meets a road), oaks standing in the hedgerows
func _fields() -> void:
	for fi in FarmPlan.FIELDS.size():
		var F: Array = FarmPlan.FIELDS[fi]
		var cx: float = F[0]
		var cz: float = F[1]
		var hx: float = float(F[2]) * 0.5
		var hz: float = float(F[3]) * 0.5
		var yaw: float = F[4]
		var crop: String = F[5]
		var cs := cos(yaw)
		var sn := sin(yaw)
		var to_w := func(u: float, v: float) -> Vector2: return Vector2(cx + u * cs + v * sn, cz - u * sn + v * cs)
		var row_yaw := -yaw
		match crop:
			"wheat", "corn", "cabbage":
				# rows of plants over the furrows (instanced; built like the kit's grass blades), dither-faded between
				# NEAR_FADE metres; beyond, a light row ridge per 8 m that reads as the field's stripes from afar
				var C: Dictionary = CROPS[crop]
				var gap: float = C["row"]
				var step: float = C["step"]
				var near: Vector2 = C["fade"]
				var v := -hz + gap * 0.8
				while v < hz - gap * 0.6:
					var u := -hx + 1.2
					while u < hx - 1.2:
						var p: Vector2 = to_w.call(u + rng.randf_range(-0.06, 0.06) * step, v + rng.randf_range(-0.05, 0.05))
						if T.field_at(p.x, p.y) == fi and T.road_dist(p.x, p.y) > 4.0 and _free_of_boxes(p.x, p.y, 0.6):
							put(C["near"], p.x, p.y, rng.randf() * TAU, {"kind": "none", "multi": true, "fit": "centre", "dy": -0.02, "shade": 0.0,
								"no_shadow": true, "s": rng.randf_range(0.88, 1.12), "block": 40.0, "fade": near, "crop": "cards" if C["cards"] else "solid"})
						u += step
					if String(C["far"]) != "":
						var uf := -hx + 1.2 + 4.0
						while uf < hx - 1.2 - 3.9:
							var pf: Vector2 = to_w.call(uf, v)
							if T.field_at(pf.x, pf.y) == fi and T.road_dist(pf.x, pf.y) > 5.0:
								put(C["far"], pf.x, pf.y, row_yaw, {"kind": "none", "multi": true, "fit": "centre", "dy": -0.05, "shade": 0.0, "no_shadow": true,
									"block": 40.0, "range_begin": near.y - 8.0})
							uf += 8.0
					v += gap
			"pasture":
				for k in 7:
					var p3: Vector2 = to_w.call(rng.randf_range(-hx + 3, hx - 3), rng.randf_range(-hz + 3, hz - 3))
					if clear(p3.x, p3.y, 1.5):
						put("farm:HayRoll", p3.x, p3.y, rng.randf() * TAU, {"kind": "cover"})
		# the hedgerow round the field
		var corners := [to_w.call(-hx - 1.2, -hz - 1.2), to_w.call(hx + 1.2, -hz - 1.2), to_w.call(hx + 1.2, hz + 1.2), to_w.call(-hx - 1.2, hz + 1.2)]
		for e in 4:
			var a: Vector2 = corners[e]
			var b: Vector2 = corners[(e + 1) % 4]
			var mid := (a + b) * 0.5
			var near_road := T.road_dist(mid.x, mid.y) < 10.0
			var gaps := [a.lerp(b, 0.3 + 0.4 * rng.randf())] if (e + fi) % 2 == 0 else []
			if near_road:
				run(["windfarm:StoneWall_A", "windfarm:StoneWall_B", "windfarm:StoneWall_A"], a, b, 1.0, {"gaps": gaps, "gap_r": 2.2, "seed": fi})
				if not gaps.is_empty():
					put("windfarm:FieldGate", gaps[0].x, gaps[0].y, along(a, b) + PI * 0.18, {"kind": "cover"})
			else:
				run(["farm:Hedge_A", "farm:Hedge_B", "farm:Hedge_C"], a, b, 3.9, {"gaps": gaps, "gap_r": 2.4, "seed": fi, "flip": true})
				# oaks standing in the hedgerow
				var L := a.distance_to(b)
				var t := 0.12 + rng.randf() * 0.2
				while t < 0.95:
					var p4 := a.lerp(b, t)
					if clear(p4.x, p4.y, 0.2, 4.0) or true:
						if T.road_dist(p4.x, p4.y) > 5.0 and T.stream_dist(p4.x, p4.y) > 4.0:
							put(["garden:Tree_Oak", "garden:Tree_Lime", "nuclearplant:Tree_A", "nuclearplant:Tree_A"][rng.randi() % 4], p4.x, p4.y + 0.0, rng.randf() * TAU, {"kind": "cover"})
					t += (16.0 + rng.randf() * 14.0) / L


func _free_of_boxes(x: float, z: float, r: float) -> bool:
	var out := PackedInt32Array()
	fw.box_world.query(x - r, z - r, x + r, z + r, out)
	for id in out:
		var W := fw.box_world
		if W.no_ray[id] == 0 and x > W.bx0[id] - r and x < W.bx1[id] + r and z > W.bz0[id] - r and z < W.bz1[id] + r:
			return false
	return true


# the stream: the bridges, rushes and stones along the banks
func _stream() -> void:
	# bridges where the roads cross: [x, z, yaw of the road]
	for X: Dictionary in FarmPlan.crossings():
		var x: float = X["x"]
		var z: float = X["z"]
		var yaw: float = X["yaw"]
		var y := maxf(T.height_at(x + cos(yaw) * 6.5, z - sin(yaw) * 6.5), T.height_at(x - cos(yaw) * 6.5, z + sin(yaw) * 6.5))
		put("farm:Bridge", x, z, yaw, {"kind": "wall", "y": y + 0.05, "shade": 0.0})
	var pts: Array = FarmPlan.stream()
	for k in pts.size() - 1:
		var a: Vector3 = pts[k]
		var b: Vector3 = pts[k + 1]
		var L := Vector2(b.x - a.x, b.z - a.z).length()
		var dir := Vector2(b.x - a.x, b.z - a.z) / L
		var side := Vector2(-dir.y, dir.x)
		var s := rng.randf() * 3.0
		while s < L:
			var c := Vector2(a.x, a.z) + dir * s
			for sg in [-1.0, 1.0]:
				var off := FarmPlan.STREAM_HALF + 0.6 + rng.randf() * 1.6
				var p: Vector2 = c + side * sg * off
				if T.road_dist(p.x, p.y) > 6.0 and FarmTerrain.outside(p.x, p.y) < 10.0:
					var roll := rng.randf()
					if roll < 0.55:
						put("windfarm:Rushes", p.x, p.y, rng.randf() * TAU, {"kind": "none", "multi": true, "fit": "centre", "dy": -0.1, "shade": 0.0, "no_shadow": true, "s": rng.randf_range(0.9, 1.4), "block": 40.0, "fade": Vector2(110.0, 140.0)})
					elif roll < 0.68:
						put(["frontier:Boulder_A", "frontier:Boulder_B", "windfarm:Boulders"][rng.randi() % 3], p.x, p.y, rng.randf() * TAU, {"kind": "cover", "dy": -0.25})
			s += 2.2 + rng.randf() * 2.5


# the windmill ridge: three turbines on their hardstandings, rotors turning; the site cabin, kiosk, drums, tors,
# thorns and dry-stone walls along the ridge top
func _windmills() -> void:
	var pads := [[-130.0, -70.0], [-136.0, -22.0], [-126.0, 26.0]]
	for i in pads.size():
		var x: float = pads[i][0]
		var z: float = pads[i][1]
		var g := kit.ground_under(x, z, 3.5, 3.5, 0.0)
		put("windfarm:Landmark_Turbine", x, z, R90, {"kind": "wall", "y": g + 0.05, "shade": 0.5})
		rotors.append([x, g + 0.05, z, R90, "windfarm:Rotor", 0.5 + 0.08 * i, i * 1.9 + 0.4])
		for q in 4:
			put("windfarm:Gravel", x + 6.0 + q * 0.8, z - 5.0 + q * 3.0, q * 1.3, {"kind": "none", "fit": "centre", "dy": -0.03, "shade": 0.0, "no_shadow": true, "s": 1.4})
	put("windfarm:Cabin", -116.0, -44.0, R90, {"kind": "wall", "shade": 0.5})
	put("windfarm:Kiosk", -122.0, -32.0, R90)
	put("windfarm:Drums", -113.0, -36.0, 0.4)
	put("windfarm:Bags", -118.0, -54.0, 1.1)
	put("windfarm:Pallets", -112.0, -50.0, 0.2)
	put("windfarm:Gen", -142.0, 4.0, -R90)
	put("windfarm:TowerSec", -147.0, -46.0, 0.15, {"kind": "cover", "shade": 0.5})
	put("windfarm:Blade", -112.0, -86.0, 0.35, {"kind": "cover", "shade": 0.4})
	for t: Array in [[-104.0, -64.0], [-148.0, 20.0], [-120.0, 44.0], [-152.0, -78.0], [-108.0, -20.0], [-140.0, 46.0], [-98.0, -40.0]]:
		put(["windfarm:Tor_A", "windfarm:Tor_B"][rng.randi() % 2], t[0], t[1], rng.randf() * TAU, {"kind": "cover", "dy": -0.2})
	for t: Array in [[-110.0, 34.0], [-150.0, -6.0], [-100.0, -76.0], [-144.0, -94.0], [-118.0, 8.0], [-156.0, 32.0]]:
		put(["windfarm:Thorn_A", "windfarm:Thorn_B"][rng.randi() % 2], t[0], t[1], rng.randf() * TAU, {"kind": "cover"})
	run(["windfarm:StoneWall_A", "windfarm:StoneWall_B", "windfarm:StoneWall_A", "windfarm:StoneWall_A"], Vector2(-104, -100), Vector2(-108, -58), 1.0, {"gaps": [Vector2(-106, -80)]})
	run(["windfarm:StoneWall_A", "windfarm:StoneWall_B", "windfarm:StoneWall_A"], Vector2(-150, 10), Vector2(-112, 16), 1.0, {"gaps": [Vector2(-131, 13)], "gap_r": 3.0})
	run(["windfarm:Fence_A", "windfarm:Fence_B", "windfarm:Fence_B", "windfarm:Fence_S"], Vector2(-160, -60), Vector2(-160, 10), 1.05)


# the relay camp on the east ridge: the radio mast (landmark), the radar, sandbag rings, barriers, tents, the
# generator and supplies
func _relay() -> void:
	var C := Vector2(FarmPlan.RELAY.x, FarmPlan.RELAY.z)
	put("farm:RelayTower", C.x + 4.0, C.y - 4.0, 0.0, {"kind": "wall", "shade": 0.4})
	put("stronghold:Landmark_Radar", C.x - 6.0, C.y - 8.0, -0.6, {"kind": "wall"})
	put("frontier:RadioMast", C.x + 10.0, C.y + 6.0, 0.0, {"kind": "cover"})
	put("frontier:Relay", C.x - 2.0, C.y + 3.0, R90)
	put("stronghold:Generator", C.x + 1.0, C.y + 8.0, 0.0)
	put("frontier:Tent", C.x + 13.0, C.y + 9.0, face(C.x + 13, C.y + 9, C.x, C.y), {"kind": "wall"})
	put("frontier:SupplyTent", C.x + 14.0, C.y - 10.0, -1.1, {"kind": "wall"})
	put("stronghold:CamoNet", C.x - 2.0, C.y - 14.0, 0.2)
	put("stronghold:Pillbox", C.x - 18.0, C.y - 6.0, face(C.x - 18, C.y - 6, C.x - 60, C.y), {"kind": "wall"})
	# sandbag ring with openings toward the road and the back
	_ring(C, 21.0, [[PI * 0.82, 0.3], [0.1, 0.22], [-1.6, 0.12]])
	for b: Array in [[C.x - 24.0, C.y + 10.0], [C.x - 25.0, C.y + 3.0], [C.x + 20.0, C.y + 14.0], [C.x - 6.0, C.y + 18.0]]:
		put("stronghold:Jersey", b[0], b[1], rng.randf() * 0.6 - 0.3 + R90)
	for b: Array in [[C.x - 30.0, C.y - 4.0], [C.x - 31.0, C.y + 14.0], [C.x - 28.0, C.y - 18.0]]:
		put("stronghold:Hedgehog", b[0], b[1], rng.randf() * TAU)
	for b: Array in [[C.x + 6.0, C.y + 12.0], [C.x - 8.0, C.y + 1.0], [C.x + 12.0, C.y - 2.0], [C.x - 14.0, C.y - 12.0], [C.x + 3.0, C.y - 16.0]]:
		put(["stronghold:Crate_A", "stronghold:Crate_B", "stronghold:AmmoCans", "stronghold:Drums", "stronghold:Stack"][rng.randi() % 5], b[0], b[1], rng.randf() * TAU)
	put("stronghold:Flood", C.x - 16.0, C.y - 12.0, 0.6, {"kind": "prop"})
	# the camp's working parts: MG nests at the openings, the planning table under the net, radio racks, ammo
	put("stronghold:Emplacement", C.x - 23.0, C.y + 12.0, face(C.x - 23, C.y + 12, C.x - 60, C.y + 30), {"kind": "cover"})
	put("stronghold:Emplacement", C.x + 22.0, C.y + 3.0, face(C.x + 22, C.y + 3, C.x + 60, C.y), {"kind": "cover"})
	put("stronghold:Landmark_Table", C.x - 2.0, C.y - 13.0, 0.2, {"kind": "cover"})
	put("stronghold:RadioRack", C.x - 4.0, C.y + 4.0, R90)
	put("stronghold:RadioRack", C.x - 4.0, C.y + 5.0, R90)
	put("stronghold:AmmoRack_A", C.x + 9.0, C.y + 15.0, PI)
	put("stronghold:Bastion", C.x + 12.0, C.y - 18.0, face(C.x + 12, C.y - 18, C.x, C.y), {"kind": "wall"})
	put("stronghold:Jeep", C.x - 30.0, C.y + 22.0, 2.4, {"kind": "cover"})
	put("stronghold:Landmark_Truck", C.x + 30.0, C.y + 20.0, 0.9, {"kind": "wall"})
	put("stronghold:Flood", C.x + 16.0, C.y - 16.0, 2.4, {"kind": "prop"})
	put("stronghold:Flagpole", C.x + 18.0, C.y + 4.0, 0.0, {"kind": "prop"})


## a ring of sandbag stretches (1 m pieces end to end) round c, with openings [angle, half width]
func _ring(c: Vector2, r: float, gaps: Array) -> void:
	var n := int(TAU * r / 1.0)
	for k in n:
		var a := TAU * (k + 0.5) / n
		var skip := false
		for g: Array in gaps:
			if absf(wrapf(a - float(g[0]), -PI, PI)) < float(g[1]):
				skip = true
		if skip:
			continue
		var p0 := c + Vector2(cos(TAU * k / n), sin(TAU * k / n)) * r
		var p1 := c + Vector2(cos(TAU * (k + 1) / n), sin(TAU * (k + 1) / n)) * r
		var p := (p0 + p1) * 0.5
		put(["stronghold:Sandbags_A", "stronghold:Sandbags_B"][k % 2], p.x, p.y, along(p0, p1), {"kind": "cover", "shade": 0.25})


# the robot factory: the main hall (turbine-hall blocks of the power-station kit), the office block, the 85 m stack
# and an old brick chimney (the landmark ahead of the drop), the open assembly shed with its robot lines and arms,
# the tank farm, the transformer, pipe bridges, containers, a rail spur with wagons, floodlight masts, and a broken
# line of concrete barriers round the yard with gaps on the road
func _factory() -> void:
	var F := Vector2(FarmPlan.FACTORY.x, FarmPlan.FACTORY.z)
	# the main hall: two hall blocks side by side, the door bay over the middle
	var hz := F.y - 12.0
	var hy := kit.ground_under(F.x - 6.0, hz - 15.0, 24.0, 15.0, 0.0)
	put("nuclearfar:Backdrop_TH_W", F.x - 18.0, hz, 0.0, {"kind": "none", "y": hy, "shade": 0.0})
	put("nuclearfar:Backdrop_TH_E", F.x + 6.0, hz, 0.0, {"kind": "none", "y": hy, "shade": 0.0})
	kit.add_box(F.x - 30.4, hy - 1.0, hz - 30.0, F.x + 18.4, hy + 16.2, hz + 0.5, "wall", false, "KIT_NUCLEARFAR_Backdrop_TH_W")
	T.stamp_shade(F.x - 6.0, hz - 15.0, 24.5, 15.5, 0.6)
	put("nuclearfar:TH_Over", F.x - 6.0, hz + 0.3, 0.0, {"kind": "none", "y": hy, "shade": 0.0})
	# the office block east of the hall
	var ax := F.x + 33.0
	var az := F.y - 26.0
	var ay := kit.ground_under(ax, az, 9.0, 18.0, R90)
	put("nuclearfar:Admin_Block", ax, az, R90, {"kind": "none", "y": ay, "shade": 0.0})
	kit.add_box(ax - 11.1, ay - 1.0, az - 18.3, ax + 7.3, ay + 13.4, az + 18.3, "wall", false, "KIT_NUCLEARFAR_Admin_Block")
	T.stamp_shade(ax - 1.9, az, 9.2, 18.3, 0.6)
	# the stacks
	var sy := kit.ground_under(F.x + 14.0, F.y - 52.0, 5.0, 5.0, 0.0)
	put("nuclearfar:Stack", F.x + 14.0, F.y - 52.0, 0.0, {"kind": "none", "y": sy - 0.5, "shade": 0.0})
	kit.add_box(F.x + 9.2, sy - 1.0, F.y - 56.8, F.x + 18.8, sy + 85.0, F.y - 47.2, "wall", false, "KIT_NUCLEARFAR_Stack")
	put("farm:Chimney", F.x - 40.0, F.y - 36.0, 0.0, {"kind": "wall", "shade": 0.5, "s": 1.15})
	# the assembly shed: an open hangar with robots on the lines, arms on their pads, the press, the racks
	put("airfield7:Hangar", F.x - 28.0, F.y + 12.0, R90, {"kind": "wall", "shade": 0.6})
	put("factory:Line_Gunner", F.x - 28.0, F.y + 6.0, R90, {"kind": "cover"})
	put("factory:Line_Crawler", F.x - 28.0, F.y + 17.0, R90, {"kind": "cover"})
	put("factory:Landmark_Press", F.x + 10.0, F.y + 6.0, 0.0, {"kind": "wall", "shade": 0.5})
	put("factory:Line_Drone", F.x + 24.0, F.y + 8.0, 0.0, {"kind": "cover"})
	put("factory:Line_Bomber", F.x + 24.0, F.y + 16.0, 0.0, {"kind": "cover"})
	put("factory:Arm_A", F.x + 17.0, F.y + 12.0, 0.4)
	put("factory:Arm_B", F.x + 31.0, F.y + 12.0, 2.6)
	put("factory:Landmark_RobotRack", F.x - 8.0, F.y + 14.0, 0.0)
	put("factory:Landmark_RobotRack", F.x - 8.0, F.y + 19.0, PI)
	put("factory:Landmark_Booth", F.x + 2.0, F.y + 22.0, PI, {"kind": "wall"})
	put("factory:Pallet_Cans", F.x - 14.0, F.y + 26.0, 0.3)
	put("factory:Pallet_Bins", F.x + 14.0, F.y + 24.0, 1.2)
	put("factory:GasRack", F.x - 33.0, F.y - 3.0, 0.0)
	# tanks, transformer, pipes
	put("nuclearplant:Tanks", F.x + 40.0, F.y + 4.0, 0.0, {"kind": "wall", "shade": 0.5})
	put("nuclearplant:Transformer", F.x - 42.0, F.y - 6.0, R90, {"kind": "wall"})
	put("nuclearplant:GuardHut", F.x + 9.0, F.y + 40.0, PI, {"kind": "wall"})
	for k in 4:
		put("nuclearplant:PipeBridge", F.x + 20.0 + k * 6.0, F.y - 6.0, 0.0, {"kind": "cover"})
	put("nuclearplant:Tanks", F.x - 44.0, F.y - 22.0, R90, {"kind": "wall", "shade": 0.5})
	# rail spur along the yard's south side
	var ry := F.y + 31.0
	for k in range(-22, 23):
		put("railyard:Track_A", F.x + k * 2.0, ry, R90, {"kind": "none", "fit": "centre", "dy": -0.05, "shade": 0.0, "no_shadow": true})
	put("railyard:Van_A", F.x - 22.0, ry, 0.0, {"kind": "wall", "y": T.height_at(F.x - 22, ry) + 0.15})
	put("railyard:Flat_A", F.x + 16.0, ry, 0.0, {"kind": "cover", "y": T.height_at(F.x + 16, ry) + 0.15})
	put("railyard:Van_B", F.x + 32.0, ry, 0.0, {"kind": "wall", "y": T.height_at(F.x + 32, ry) + 0.15})
	put("railyard:BufferStop_A", F.x + 45.0, ry, R90)
	# containers, stores, odds of a working yard
	put("railyard:Stack40_A", F.x - 36.0, F.y + 37.0, 0.0, {"kind": "wall"})
	put("railyard:Stack20_A", F.x + 36.0, F.y + 22.0, 0.1, {"kind": "wall"})
	put("railyard:Stack20_C", F.x + 22.0, F.y - 1.0, 0.0, {"kind": "cover"})
	put("nuclearplant:Container", F.x - 12.0, F.y - 3.0, 0.2, {"kind": "cover"})
	put("nuclearplant:Container", F.x + 44.0, F.y - 18.0, R90 + 0.1, {"kind": "cover"})
	put("nuclearplant:Cabinets", F.x - 30.0, F.y - 6.0, PI)
	for b2: Array in [[F.x - 4.0, F.y + 30.0], [F.x + 20.0, F.y + 26.0], [F.x - 40.0, F.y + 26.0], [F.x + 44.0, F.y - 34.0], [F.x - 20.0, F.y - 2.0], [F.x + 30.0, F.y + 36.0], [F.x - 46.0, F.y - 40.0], [F.x + 4.0, F.y - 2.0]]:
		put(["nuclearplant:Drums", "factory:Drums_A", "nuclearplant:ShieldBlocks", "nuclearplant:ToolCart", "railyard:CableDrums", "railyard:Cabinet_A", "factory:Crate_Closed", "factory:Pallet_Bottles"][rng.randi() % 8], b2[0], b2[1], rng.randf() * TAU)
	for m: Array in [[F.x - 47.0, F.y + 40.0], [F.x + 47.0, F.y + 40.0], [F.x + 47.0, F.y - 42.0], [F.x - 47.0, F.y - 44.0], [F.x + 18.0, F.y + 2.0]]:
		put("nuclearplant:LampMast", m[0], m[1], face(m[0], m[1], F.x, F.y), {"kind": "prop"})
	# the yard's edge: concrete barriers in broken lines (cover, and the factory reads as fenced off)
	var x0 := F.x - 50.0
	var x1 := F.x + 50.0
	var z0 := F.y - 46.0
	var z1 := F.y + 44.0
	var fence := ["nuclearplant:Jersey", "nuclearplant:Jersey", "nuclearplant:ShieldBlocks_B"]
	run(fence, Vector2(x0, z1), Vector2(x1, z1), 2.6, {"gaps": [Vector2(-4, z1), Vector2(F.x + 40.0, z1), Vector2(F.x - 30.0, z1)], "gap_r": 5.0, "kind": "cover"})
	run(fence, Vector2(x0, z0), Vector2(x0, z1), 2.6, {"kind": "cover", "gaps": [Vector2(x0, F.y + 2.0), Vector2(x0, F.y - 30.0)], "gap_r": 5.0})
	run(fence, Vector2(x1, z0), Vector2(x1, z1), 2.6, {"kind": "cover", "gaps": [Vector2(x1, F.y + 34.0), Vector2(x1, F.y - 10.0)], "gap_r": 5.0})


# the power line across the north of the valley: pylons every 110 m (power-station kit), spans sheared to meet
# pylons standing at different heights
func _power_line() -> void:
	var xs := [-250.0, -140.0, -30.0, 80.0, 190.0, 300.0]
	var z := -158.0
	var ys := []
	for x: float in xs:
		ys.append(kit.ground_under(x, z, 6.0, 3.0, R90) - 0.3)
	for k in xs.size():
		var x: float = xs[k]
		var inside := FarmTerrain.outside(x, z) < 0.0
		put("nuclearfar:Pylon", x, z, R90, {"kind": "none", "y": ys[k], "shade": 0.0, "no_shadow": not inside})
		if inside:
			kit.add_box(x - 4.0, ys[k], z - 4.0, x + 4.0, ys[k] + 30.0, z + 4.0, "cover", false, "KIT_NUCLEARFAR_Pylon")
		if k < xs.size() - 1:
			var d: float = xs[k + 1] - x
			var dh: float = float(ys[k + 1]) - float(ys[k])
			# local +z of the span runs to the next pylon: yaw R90 turns it to +x; shear y by z, stretch z to the gap
			var Tb := FarmKit.xform(x, ys[k], z, R90)
			var shear := Basis(Vector3(1, 0, 0), Vector3(0, 1, 0), Vector3(0, dh / 110.0, d / 110.0))
			kit.put_xform("nuclearfar:Line_Span", Transform3D(Tb.basis * shear, Tb.origin), {"no_shadow": true})


# far land: the outskirts of Halden beyond the eastern hills (works and town blocks), seen through the haze
func _halden() -> void:
	var fo := {"kind": "none", "fit": "centre", "shade": 0.0, "no_shadow": true}
	for p: Array in [["factory:Backdrop_Works", 620.0, -520.0, 0.9], ["railyard:Backdrop_TownA", 700.0, -330.0, 1.4], ["railyard:Backdrop_TownA", 560.0, -640.0, 2.2], ["castle:Backdrop_Village", 520.0, 520.0, 2.6]]:
		var o := fo.duplicate()
		o["y"] = T.base_height(p[1], p[2]) - 3.0
		o["s"] = 1.6
		put(p[0], p[1], p[2], p[3], o)


# the evac field: the helipad on a mown meadow, the windsock, floodlights, a sandbag horseshoe, the command tent,
# supply stacks, the truck and the jeep that brought them
func _evac() -> void:
	var E := Vector2(FarmPlan.EVAC.x, FarmPlan.EVAC.z)
	put("stronghold:Landmark_Helipad", E.x, E.y, 0.3, {"kind": "none", "fit": "max", "dy": 0.02, "shade": 0.0})
	put("stronghold:Windsock", E.x + 12.0, E.y - 9.0, 0.8, {"kind": "prop"})
	for a: float in [2.4, 4.0, 5.6]:
		var fp := E + Vector2(cos(a), sin(a)) * 13.5
		put("stronghold:Flood", fp.x, fp.y, face(fp.x, fp.y, E.x, E.y), {"kind": "prop"})
	# sandbag horseshoe open toward the track
	_ring(E, 15.5, [[0.6, 0.55], [PI + 0.4, 0.12]])
	put("frontier:SupplyTent", E.x - 22.0, E.y + 2.0, R90 + 0.2, {"kind": "wall"})
	put("frontier:Tent", E.x - 20.0, E.y - 12.0, 0.6, {"kind": "wall"})
	put("stronghold:CamoNet", E.x - 6.0, E.y + 21.0, 0.3)
	put("stronghold:Landmark_Truck", E.x + 22.0, E.y + 14.0, 2.2, {"kind": "wall"})
	put("stronghold:Jeep", E.x + 18.0, E.y - 18.0, 0.7, {"kind": "cover"})
	put("airfield7:Caravan", E.x - 4.0, E.y - 22.0, 0.2, {"kind": "wall"})
	put("stronghold:Flagpole", E.x + 6.0, E.y - 17.0, 0.0, {"kind": "prop"})
	for b: Array in [[E.x - 13.0, E.y + 13.0], [E.x + 14.0, E.y - 4.0], [E.x - 16.0, E.y - 4.0], [E.x + 4.0, E.y + 17.0], [E.x - 2.0, E.y - 14.0]]:
		put(["stronghold:Crate_B", "stronghold:Stack", "stronghold:AmmoCans", "stronghold:Crate_A", "stronghold:Drums"][rng.randi() % 5], b[0], b[1], rng.randf() * TAU)
	put("stronghold:Signpost", E.x + 18.0, E.y - 6.0, -0.6)


# the drop knoll: a signpost, a stone wall stub, boulders
func _drop() -> void:
	var D := Vector2(FarmPlan.DROP.x, FarmPlan.DROP.z)
	put("frontier:Signpost", D.x + 7.0, D.y + 5.0, 0.4)
	run(["windfarm:StoneWall_A", "windfarm:StoneWall_B", "windfarm:StoneWall_A"], Vector2(D.x + 8, D.y + 6), Vector2(D.x + 20, D.y - 4), 1.0)
	put("windfarm:StoneWall_End", D.x + 21.0, D.y - 5.0, along(Vector2(D.x + 8, D.y + 6), Vector2(D.x + 20, D.y - 4)))
	for b: Array in [[D.x - 9.0, D.y - 4.0], [D.x - 14.0, D.y + 6.0], [D.x + 12.0, D.y - 14.0], [D.x - 4.0, D.y - 22.0], [D.x + 16.0, D.y - 4.0]]:
		put(["windfarm:Tor_B", "frontier:Boulder_A", "windfarm:Boulders", "frontier:Boulder_B"][rng.randi() % 4], b[0], b[1], rng.randf() * TAU, {"kind": "cover", "dy": -0.15})
	put("windfarm:Thorn_A", D.x - 18.0, D.y - 12.0, 1.0)


# along the roads: telegraph poles, signposts, the odd cart, log piles, hay
func _roadside() -> void:
	var R: Array = FarmPlan.ROADS[0][1]
	var s := 0.0
	for k in R.size() - 1:
		var a: Vector2 = R[k]
		var b: Vector2 = R[k + 1]
		var L := a.distance_to(b)
		var dir := (b - a) / L
		while s < L:
			var p := a + dir * s + Vector2(-dir.y, dir.x) * 5.2
			if clear(p.x, p.y, 0.5, 4.5) and absf(p.y - FarmPlan.VILLAGE.z) > 30.0 and p.y > -40.0 and p.y < 128.0:
				put("railyard:Pole_A", p.x, p.y, along(a, b) + R90, {"kind": "cover"})
			s += 28.0
		s -= L
	put("frontier:Signpost", -42.0, 82.0, 0.5)
	put("frontier:Signpost", -36.0, 8.0, -0.4)
	put("frontier:LogPile", 14.0, 30.0, 0.2)
	put("frontier:Lumber", 24.0, 60.0, 1.4)
	put("castle:HayStack", -86.0, 98.0, 0.0)
	put("castle:HayStack", 70.0, 120.0, 0.0)
	put("castle:Cart_Hay", 22.0, 112.0, 2.0)


# the orchard in the north-east corner of the valley: fruit trees in rows, a picker's shed, ladders of hay
func _orchard() -> void:
	var c := Vector2(122.0, -118.0)
	for i in range(-3, 4):
		for j in range(-3, 4):
			var x := c.x + i * 7.5 + rng.randf_range(-0.6, 0.6)
			var z := c.y + j * 7.0 + rng.randf_range(-0.6, 0.6)
			if clear(x, z, 1.0) and FarmTerrain.outside(x, z) < -6.0:
				put(["garden:Tree_Blossom", "garden:Tree_Oak", "garden:Tree_Blossom", "garden:Tree_Lime"][rng.randi() % 4], x, z, rng.randf() * TAU, {"kind": "cover"})
	put("garden:Shed", c.x - 30.0, c.y + 6.0, face(c.x - 30, c.y + 6, c.x, c.y), {"kind": "wall"})
	put("castle:Cart_Hay", c.x - 26.0, c.y + 14.0, 1.1)
	put("castle:HayStack", c.x - 34.0, c.y - 4.0, 0.0)
	run(["windfarm:Fence_A", "windfarm:Fence_B", "windfarm:Fence_B", "windfarm:Fence_S"], Vector2(c.x - 26, c.y - 26), Vector2(c.x - 26, c.y + 26), 1.05, {"gaps": [Vector2(c.x - 26, c.y)], "gap_r": 3.0})


# hedgerows across the meadows (old field boundaries: cover in the open, and the land reads as farmed)
func _paddocks() -> void:
	var lines := [[Vector2(70, 120), Vector2(160, 128)], [Vector2(88, 200), Vector2(92, 168)], [Vector2(150, 20), Vector2(160, 80)],
		[Vector2(-160, 130), Vector2(-100, 120)], [Vector2(-104, 180), Vector2(-96, 125)], [Vector2(-170, 60), Vector2(-120, 82)],
		[Vector2(30, -50), Vector2(30, -20)], [Vector2(120, -60), Vector2(165, -50)], [Vector2(-60, -60), Vector2(-90, -100)],
		[Vector2(40, 190), Vector2(130, 200)], [Vector2(-60, 160), Vector2(-20, 200)], [Vector2(-170, -20), Vector2(-150, -60)]]
	for L: Array in lines:
		var a: Vector2 = L[0]
		var b: Vector2 = L[1]
		run(["farm:Hedge_A", "farm:Hedge_B", "farm:Hedge_C"], a, b, 3.9, {"gaps": [a.lerp(b, 0.35 + 0.3 * rng.randf())], "gap_r": 2.6, "flip": true})
		var t := 0.1 + rng.randf() * 0.2
		while t < 0.95:
			var p := a.lerp(b, t)
			if T.road_dist(p.x, p.y) > 5.0 and T.stream_dist(p.x, p.y) > 4.0:
				put(["garden:Tree_Oak", "nuclearplant:Tree_A", "garden:Tree_Lime", "nuclearplant:Tree_A"][rng.randi() % 4], p.x, p.y, rng.randf() * TAU, {"kind": "cover"})
			t += (14.0 + rng.randf() * 12.0) / a.distance_to(b)


# the north-west hillside: gritstone tors and a shepherd's hut among dry-stone walls
func _tors() -> void:
	var c := Vector2(-104.0, -140.0)
	for k in 9:
		var x := c.x + rng.randf_range(-24.0, 24.0)
		var z := c.y + rng.randf_range(-18.0, 18.0)
		if clear(x, z, 2.0):
			put(["windfarm:Tor_A", "windfarm:Tor_B", "windfarm:Boulders", "frontier:Boulder_A"][rng.randi() % 4], x, z, rng.randf() * TAU, {"kind": "cover", "dy": -0.2})
	put("frontier:Cabin", c.x + 8.0, c.y + 10.0, 0.4, {"kind": "wall"})
	put("frontier:Firewood", c.x + 14.0, c.y + 6.0, 0.4)
	put("windfarm:Thorn_B", c.x - 10.0, c.y + 14.0, 2.0)
	run(["windfarm:StoneWall_A", "windfarm:StoneWall_B", "windfarm:StoneWall_A"], Vector2(c.x - 30, c.y + 24), Vector2(c.x + 30, c.y + 20), 1.0, {"gaps": [Vector2(c.x, c.y + 22)], "gap_r": 2.5})
	run(["windfarm:StoneWall_A", "windfarm:StoneWall_B", "windfarm:StoneWall_A"], Vector2(c.x + 30, c.y + 20), Vector2(c.x + 34, c.y - 20), 1.0)


# cover every 8 - 12 m where the fights happen: walk the fight areas on a 6 m grid; where no solid box within
# 7 m, a piece of farm cover goes in (hay, crates, stone wall stubs, boulders, barrels) as the place suggests
func _fill_cover() -> void:
	var added := 0
	var W := fw.box_world
	var out := PackedInt32Array()
	for A: Dictionary in fw.fight_areas:
		var ox: float = A["ox"]
		var oz: float = A["oz"]
		var name: String = A["name"]
		var z := oz + 3.0
		while z < oz + float(A["h"]):
			var x := ox + 3.0
			while x < ox + float(A["w"]):
				var jx := x + rng.randf_range(-2.0, 2.0)
				var jz := z + rng.randf_range(-2.0, 2.0)
				W.query(jx - 4.5, jz - 4.5, jx + 4.5, jz + 4.5, out)
				var near := false
				for id in out:
					if W.no_ray[id] == 0 and W.by1[id] - W.by0[id] > 0.8:
						near = true
						break
				if not near and clear(jx, jz, 1.5, 4.0) and T.field_at(jx, jz) < 0:
					var pick: Array
					match name:
						"factory": pick = ["nuclearplant:ShieldBlocks", "nuclearplant:Jersey", "railyard:Cabinet_B", "nuclearplant:Drums", "railyard:CableDrums"]
						"relay": pick = ["stronghold:Sandbags_A", "stronghold:Crate_A", "stronghold:Jersey", "stronghold:Stack"]
						"windmills": pick = ["windfarm:Tor_B", "windfarm:Boulders", "windfarm:Drums", "windfarm:Bags"]
						"village": pick = ["castle:HayBale", "frontier:Barrels", "castle:Crates", "frontier:Crate_A", "castle:Cart_Barrels"]
						"evac": pick = ["stronghold:Crate_B", "airfield7:Barrier_A", "frontier:Boulder_B"]
						_: pick = ["castle:HayBale", "farm:HayRoll", "windfarm:Tor_B", "frontier:Boulder_A", "windfarm:Boulders", "castle:HayBaleB"]
					put(pick[rng.randi() % pick.size()], jx, jz, rng.randf() * TAU, {"dy": -0.05})
					added += 1
				x += 7.0
			z += 7.0
	report["filler_cover"] = added


# the woods on the hills round the valley: dense trees from the valley's edge into the hills (the movement bounds
# stand inside them), lighter groves reaching into the valley sides
func _woods() -> void:
	var near_trees := ["frontier:Grove_A", "frontier:Grove_B", "frontier:Pine_B", "frontier:Pine_C", "nuclearplant:Tree_A", "frontier:Pine_B", "frontier:Grove_A", "frontier:Pine_A"]
	var count := 0
	var x := float(FarmPlan.TX0) + 2.0
	while x < FarmPlan.TX0 + FarmPlan.TW - 2.0:
		var z := float(FarmPlan.TZ0) + 2.0
		while z < FarmPlan.TZ0 + FarmPlan.TH - 2.0:
			var jx := x + rng.randf_range(-2.5, 2.5)
			var jz := z + rng.randf_range(-2.5, 2.5)
			var od := FarmTerrain.outside(jx, jz) + 16.0 * T._n1.get_noise_2d(jx * 2.3 + 77.0, jz * 2.3)
			var dens := FarmTerrain.sm((od + 14.0) / 18.0)
			dens *= 0.75 + 0.25 * T._n2.get_noise_2d(jx * 2.0, jz * 2.0)
			if rng.randf() < dens and T.road_dist(jx, jz) > 6.0 and T.stream_dist(jx, jz) > 5.0:
				var nm: String = near_trees[rng.randi() % near_trees.size()]
				var inside := od < 16.0
				var to := {"kind": "cover" if inside else "none", "multi": true, "fit": "centre", "dy": -0.2, "s": rng.randf_range(0.9, 1.25), "shade": 0.3 if inside else 0.0}
				if FAR_TREE.has(nm):
					to["lod"] = [FAR_TREE[nm], 190.0]
				put(nm, jx, jz, rng.randf() * TAU, to)
				count += 1
			z += 6.5
		x += 6.5
	# groves on the valley sides
	for g: Array in [[-100.0, 108.0, 14.0], [-150.0, 120.0, 16.0], [90.0, 150.0, 16.0], [130.0, 90.0, 14.0], [140.0, -60.0, 16.0], [-60.0, -120.0, 14.0], [70.0, -140.0, 12.0], [-140.0, 80.0, 10.0], [118.0, 46.0, 9.0], [30.0, 180.0, 10.0], [-40.0, 190.0, 10.0]]:
		count += scatter(near_trees, g[0], g[1], g[2], int(float(g[2]) * 0.9), {"kind": "cover", "multi": true, "fit": "centre", "dy": -0.2, "r": 1.0, "not_field": true})
	report["trees"] = count


# the far land: low backdrop trees on the hills beyond the woods, plantations and far farms, far turbines on the
# ridges, the far hills and the mountain range behind them (Inkbolt's backdrop pieces, no collision, no shadow)
func _far() -> void:
	var fo := {"kind": "none", "fit": "centre", "shade": 0.0, "no_shadow": true}
	var far_trees := ["frontier:Backdrop_Fir", "frontier:Backdrop_Pine", "frontier:Backdrop_PineLow"]
	var n := 0
	for k in 2600:
		var a := rng.randf() * TAU
		var r := 300.0 + pow(rng.randf(), 1.6) * 380.0
		var x := cos(a) * r * 1.0
		var z := 15.0 + sin(a) * r * 1.05
		if FarmTerrain.outside(x, z) < 50.0:
			continue
		var o := fo.duplicate()
		o["multi"] = true
		o["block"] = 400.0
		o["s"] = rng.randf_range(1.0, 1.6)
		o["y"] = T.base_height(x, z) - 0.5
		put(far_trees[rng.randi() % 3], x, z, rng.randf() * TAU, o)
		n += 1
	for k in 14:
		var a := k * TAU / 14.0 + 0.2
		var r := 520.0 + 140.0 * (k % 3)
		var x := cos(a) * r
		var z := sin(a) * r
		var o2 := fo.duplicate()
		o2["y"] = T.base_height(x, z) - 1.5
		o2["s"] = 1.2 + 0.3 * (k % 2)
		put("windfarm:Far_Wood", x, z, k * 0.9, o2)
	for p: Array in [[-420.0, 260.0], [460.0, -120.0], [380.0, 380.0], [-520.0, -260.0], [120.0, -620.0], [-260.0, 560.0]]:
		var o3 := fo.duplicate()
		o3["y"] = T.base_height(p[0], p[1]) - 0.5
		put("windfarm:Far_Farm", p[0], p[1], rng.randf() * TAU, o3)
	# turbines on the far ridges west and north-west (the wind farm the near ones belong to)
	for k in 9:
		var x := -420.0 - 60.0 * sin(k * 1.3)
		var z := -420.0 + k * 95.0
		var o4 := fo.duplicate()
		o4["y"] = T.base_height(x, z)
		put("windfarm:Far_Turbine", x, z, R90, o4)
		var o5 := o4.duplicate()
		o5["y"] = float(o4["y"]) + 59.0
		put("windfarm:Far_Rotor", x + 3.0, z, R90, o5)
	# far hills and the mountain range
	for k in 10:
		var a := k * TAU / 10.0 + 0.35
		var r := 900.0 + 120.0 * (k % 2)
		var x := cos(a) * r
		var z := sin(a) * r
		var o6 := fo.duplicate()
		o6["y"] = T.base_height(x, z) - 20.0
		o6["s"] = 1.6
		put(["windfarm:Far_Hill_A", "windfarm:Far_Hill_B"][k % 2], x, z, -a + R90, o6)
	for k in 11:
		var a := k * TAU / 11.0 + 0.1
		var r := 1020.0 + 80.0 * (k % 3)
		var x := cos(a) * r
		var z := sin(a) * r
		var o7 := fo.duplicate()
		o7["y"] = T.base_height(x, z) * 0.35
		o7["s"] = 2.3 + 0.5 * (k % 2)
		put(["mountains:Far_Peak_A", "mountains:Far_Peak_B"][k % 2], x, z, -a + R90 * (k % 3), o7)
	report["far_trees"] = n


# movement-only bounds inside the woods round the playable rectangle (rays pass; nobody sees them: trees stand
# before and behind them)
func _bounds() -> void:
	var R := FarmPlan.PLAY
	var m := 14.0
	var x0 := R.position.x - m
	var x1 := R.end.x + m
	var z0 := R.position.y - m
	var z1 := R.end.y + m
	var W := fw.box_world
	W.bound(x0 - 4.0, -50.0, z0 - 4.0, x1 + 4.0, ZoneBoxWorld.BOUND_TOP, z0)
	W.bound(x0 - 4.0, -50.0, z1, x1 + 4.0, ZoneBoxWorld.BOUND_TOP, z1 + 4.0)
	W.bound(x0 - 4.0, -50.0, z0, x0, ZoneBoxWorld.BOUND_TOP, z1)
	W.bound(x1, -50.0, z0, x1 + 4.0, ZoneBoxWorld.BOUND_TOP, z1)


# the meadow over the grass: sward, tussocks, flowers, bracken (the moorland theme's scatter), boulders and bushes;
# none on roads, fields, yards or the square
func _meadow() -> void:
	var n := 0
	var x := float(FarmPlan.TX0) + 1.0
	while x < FarmPlan.TX0 + FarmPlan.TW - 1.0:
		var z := float(FarmPlan.TZ0) + 1.0
		while z < FarmPlan.TZ0 + FarmPlan.TH - 1.0:
			var jx := x + rng.randf_range(-1.1, 1.1)
			var jz := z + rng.randf_range(-1.1, 1.1)
			var od := FarmTerrain.outside(jx, jz)
			if od > 40.0 or T.road_dist(jx, jz) < 4.5 or T.field_at(jx, jz) >= 0 or T.stream_dist(jx, jz) < FarmPlan.STREAM_HALF + 1.0:
				z += 2.0
				continue
			if Vector2(jx - FarmPlan.VILLAGE.x, jz - FarmPlan.VILLAGE.z).length() < 17.0 or (absf(jx - FarmPlan.FACTORY.x) < 50.0 and absf(jz - FarmPlan.FACTORY.z) < 46.0):
				z += 2.0
				continue
			if Vector2(jx - FarmPlan.EVAC.x, jz - FarmPlan.EVAC.z).length() < 9.0:
				z += 2.0
				continue
			var nz := T._n2.get_noise_2d(jx * 1.4, jz * 1.4)
			var nz2 := T._n3.get_noise_2d(jx + 300.0, jz - 170.0)
			var h := rng.randf()
			var pick := ""
			if nz > 0.35 and h < 0.55:
				pick = ["windfarm:Flowers_A", "windfarm:Flowers_B"][rng.randi() % 2]
			elif h < 0.62:
				pick = ["windfarm:Sward_A", "windfarm:Sward_B", "windfarm:Sward_A"][rng.randi() % 3]
			elif h < 0.68:
				pick = ["windfarm:Tussock_A", "windfarm:Tussock_B"][rng.randi() % 2]
			if pick != "":
				put(pick, jx, jz, rng.randf() * TAU, {"kind": "none", "multi": true, "fit": "centre", "dy": -0.04, "shade": 0.0, "no_shadow": true, "s": rng.randf_range(0.95, 1.35), "block": 40.0, "fade": Vector2(62.0, 82.0)})
				n += 1
			z += 2.0
		x += 2.0
	report["meadow"] = n


# suggested enemy posts (Inkbolt types): light near the drop, heavier toward the factory
func _garrisons() -> void:
	var G := [
		[0, "crawler", 6.0, 140.0], [0, "crawler", -14.0, 132.0], [0, "drone", 18.0, 128.0], [0, "gunner", -2.0, 124.0], [0, "crawler", 30.0, 150.0],
		[1, "gunner", 20.0, 100.0], [1, "soldier", -12.0, 88.0], [1, "crawler", 44.0, 82.0], [1, "drone", 0.0, 70.0],
		[2, "soldier", -40.0, 40.0], [2, "soldier", -58.0, 50.0], [2, "gunner", -30.0, 56.0], [2, "grenadier", -48.0, 28.0], [2, "blader", -66.0, 66.0], [2, "bomber", -26.0, 26.0], [2, "soldier", -80.0, 30.0],
		[3, "soldier", -118.0, -30.0], [3, "rocketeer", -128.0, -60.0], [3, "drone", -134.0, 10.0], [3, "hawk", -112.0, -76.0], [3, "gunner", -144.0, -40.0],
		[4, "soldier", 100.0, 4.0], [4, "grenadier", 112.0, 16.0], [4, "gunner", 96.0, -10.0], [4, "drone", 120.0, 0.0], [4, "soldier", 86.0, 20.0],
		[5, "mech", 0.0, -100.0], [5, "rocketeer", -20.0, -80.0], [5, "rocketeer", 28.0, -76.0], [5, "soldier", -8.0, -64.0], [5, "soldier", 12.0, -70.0],
		[5, "gunner", -36.0, -100.0], [5, "bomber", 30.0, -78.0], [5, "blader", -40.0, -82.0], [5, "jet", 2.0, -158.0], [5, "grenadier", 40.0, -90.0],
		[6, "crawler", -86.0, 116.0], [6, "drone", -70.0, 140.0], [6, "soldier", -94.0, 136.0],
	]
	for g: Array in G:
		var a: Dictionary = fw.fight_areas[g[0]]
		var cx: float = float(a["ox"]) + float(a["w"]) * 0.5
		var cz: float = float(a["oz"]) + float(a["h"]) * 0.5
		var x: float = g[2]
		var z: float = g[3]
		# step off any box the post landed in
		if not clear(x, z, 0.9, 0.0):
			var found := false
			for r in range(2, 30, 2):
				for k in 12:
					var tx: float = x + cos(TAU * k / 12.0) * r
					var tz: float = z + sin(TAU * k / 12.0) * r
					if clear(tx, tz, 0.9, 0.0):
						x = tx
						z = tz
						found = true
						break
				if found:
					break
		fw.garrisons.append({"area": g[0], "type": g[1], "x": x, "z": z, "yaw": face(x, z, FarmPlan.DROP.x, FarmPlan.DROP.z) + PI * 0.0 if g[0] < 2 else atan2(x - cx, z - cz) + PI})


# ------------------------------------------------------------------------------------------------ after the meshes

## rotors (their own meshes, turning), the dressing meshes
func build_extras(root: Node3D) -> void:
	var holder := Node3D.new()
	holder.name = "Rotors"
	root.add_child(holder)
	for r: Array in rotors:
		var P := kit.arrays(r[4])
		if P.is_empty():
			continue
		# the rotor turns about the hub: Inkbolt's HUB over a turbine's origin is (0, 59.2, 3.4) with the rotor facing +z
		var hub := Vector3(0.0, 59.2, 3.4)
		var base := FarmKit.xform(r[0], r[1], r[2], r[3])
		var pv := Node3D.new()
		holder.add_child(pv)
		pv.transform = base * Transform3D(Basis(), hub)
		var mi := MeshInstance3D.new()
		mi.mesh = P["mesh"]
		mi.material_override = kit.material(FarmKit.family(r[4]))
		mi.set_meta("noShadow", true)
		pv.add_child(mi)
		mi.rotation.z = float(r[6])
		fw.add_rotor(mi, float(r[5]))
	dress.build(root)


func begin_look() -> void:
	pass
