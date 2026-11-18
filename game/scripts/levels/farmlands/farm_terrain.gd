class_name FarmTerrain
extends RefCounted
## The Farmlands ground: one heightfield at 1 m corners (box world terrain, HeightMapShape3D collider and the near
## ground mesh share it, so what is drawn, what blocks shots and what the robots walk on agree), painted per corner
## with Inkbolt's ground colours and surface classes, plus the far ring of hills out to the haze.
##
## Shaping: the valley floor, the windmill ridge (west) and the relay ridge (east), the knoll under the drop, wooded
## hills closing the valley, far hills; then flat pads under the camps, roads graded along a smoothed profile, the
## stream channel with its banks. Painting per corner: albedo (display colour, Inkbolt's terrain palette of the
## moorland theme) in COLOR, and the weights of four surface classes in CUSTOM0 (vegetation 7, soil 6, rock 8,
## concrete 1) that the ground shader (shaders/farmlands/farm_ground.gdshader) turns into the surface class per
## pixel: the detail texture, gloss, roughness and light wrap of surface.js for that class.

const CLS := [7, 6, 8, 1]          # CUSTOM0 channels: vegetation, soil, rock, concrete

var W := FarmPlan.TW + 1
var H := FarmPlan.TH + 1
var ox := float(FarmPlan.TX0)
var oz := float(FarmPlan.TZ0)
var hf := PackedFloat32Array()     # heights, W x H corners
var col := PackedColorArray()      # albedo per corner (display)
var wts := PackedColorArray()      # class weights per corner
var road_d := PackedFloat32Array() # distance to the nearest road centreline (m), 1e9 far away
var road_w := PackedFloat32Array() # that road's width
var stream_d := PackedFloat32Array()
var stream_y := PackedFloat32Array()   # water height of the nearest stream point
var field_id := PackedInt32Array() # field index per corner (-1 none)
var field_uv := PackedVector2Array()   # position in the field's own frame (m from its centre)
var top := 0.0
var _n1 := FastNoiseLite.new()
var _n2 := FastNoiseLite.new()
var _n3 := FastNoiseLite.new()
var _nf := FastNoiseLite.new()
var shade := PackedFloat32Array() # ground contact shade stamped under placed objects (1 = none)


func _init() -> void:
	for n: FastNoiseLite in [_n1, _n2, _n3, _nf]:
		n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		n.fractal_type = FastNoiseLite.FRACTAL_NONE
	_n1.seed = 11; _n1.frequency = 1.0 / 70.0
	_n2.seed = 23; _n2.frequency = 1.0 / 22.0
	_n3.seed = 37; _n3.frequency = 1.0 / 9.0
	_nf.seed = 51; _nf.frequency = 1.0 / 260.0


static func sm(t: float) -> float:
	t = clampf(t, 0.0, 1.0)
	return t * t * (3.0 - 2.0 * t)


## how far (x, z) lies outside the playable rectangle (negative inside)
static func outside(x: float, z: float) -> float:
	var R := FarmPlan.PLAY
	var dx := maxf(R.position.x - x, x - R.end.x)
	var dz := maxf(R.position.y - z, z - R.end.y)
	if dx > 0.0 and dz > 0.0:
		return sqrt(dx * dx + dz * dz)
	return maxf(dx, dz)


## the natural ground before pads, roads and the stream; valid everywhere (the far ring uses it too)
func base_height(x: float, z: float) -> float:
	var h := FarmPlan.VALLEY_Y
	h += 2.0 * _n1.get_noise_2d(x, z) + 0.45 * _n2.get_noise_2d(x, z)
	# the windmill ridge (west) and the relay ridge (east)
	h += 13.5 * sm((-x - 58.0) / 62.0) * (1.0 + 0.12 * _n2.get_noise_2d(x * 0.5, z))
	h += 10.5 * sm((x - 58.0) / 46.0) * (1.0 + 0.12 * _n2.get_noise_2d(x * 0.5, z + 70.0))
	# the valley floor rises a little to the north; the knoll under the drop
	h += 0.014 * maxf(0.0, -z - 20.0)
	h += 6.5 * exp(-((x - 4.0) * (x - 4.0) + (z - 172.0) * (z - 172.0)) / (2.0 * 26.0 * 26.0))
	# the wooded hills round the valley, then the far hills
	var d := outside(x, z)
	h += sm((d + 12.0) / 70.0) * (22.0 + 16.0 * _n1.get_noise_2d(x * 1.3 + 400.0, z * 1.3)) + 5.0 * sm(d / 40.0) * _n2.get_noise_2d(x, z + 900.0)
	h += sm((d - 140.0) / 420.0) * (95.0 + 85.0 * _nf.get_noise_2d(x, z))
	return h


func _i(c: int, r: int) -> int:
	return r * W + c


## build the field (shape, paint). Takes about a second.
func build() -> void:
	var n := W * H
	hf.resize(n)
	col.resize(n)
	wts.resize(n)
	road_d.resize(n); road_d.fill(1e9)
	road_w.resize(n); road_w.fill(0.0)
	stream_d.resize(n); stream_d.fill(1e9)
	stream_y.resize(n); stream_y.fill(0.0)
	field_id.resize(n); field_id.fill(-1)
	field_uv.resize(n)
	shade.resize(n); shade.fill(1.0)
	for r in H:
		var z := oz + r
		for c in W:
			hf[r * W + c] = base_height(ox + c, z)
	_pads()
	_roads()
	_stream()
	_fields()
	top = 0.0
	for i in n:
		hf[i] = maxf(hf[i], 0.3)
		top = maxf(top, hf[i])


func _pads() -> void:
	for P: Array in FarmPlan.PADS:
		var px: float = P[0]
		var pz: float = P[1]
		var rad: float = P[2]
		var fall: float = P[3]
		var h0: float = P[4] if not is_nan(float(P[4])) else height_at(px, pz)
		var R := rad + fall
		for r in range(maxi(0, floori(pz - R - oz)), mini(H, ceili(pz + R - oz) + 1)):
			for c in range(maxi(0, floori(px - R - ox)), mini(W, ceili(px + R - ox) + 1)):
				var d := Vector2(ox + c - px, oz + r - pz).length()
				var k := sm((d - rad) / fall)
				var i := _i(c, r)
				hf[i] = lerpf(h0, hf[i], k)


# a polyline rasterised into the corner grid: calls f(i, d, s) for every corner within reach of a segment, with the
# distance d to the line and the arc length s of the nearest point
func _stamp_line(pts: Array, reach: float, f: Callable) -> void:
	var s0 := 0.0
	for k in pts.size() - 1:
		var a: Vector2 = pts[k]
		var b: Vector2 = pts[k + 1]
		var ab := b - a
		var L2 := ab.length_squared()
		var L := sqrt(L2)
		var x0 := minf(a.x, b.x) - reach
		var x1 := maxf(a.x, b.x) + reach
		var z0 := minf(a.y, b.y) - reach
		var z1 := maxf(a.y, b.y) + reach
		for r in range(maxi(0, floori(z0 - oz)), mini(H, ceili(z1 - oz) + 1)):
			for c in range(maxi(0, floori(x0 - ox)), mini(W, ceili(x1 - ox) + 1)):
				var p := Vector2(ox + c, oz + r)
				var t := clampf((p - a).dot(ab) / L2, 0.0, 1.0)
				var d := (p - (a + ab * t)).length()
				if d <= reach:
					f.call(_i(c, r), d, s0 + t * L)
		s0 += L


func _roads() -> void:
	for R: Array in FarmPlan.ROADS:
		var w: float = R[0]
		var pts: Array = R[1]
		# the road's height profile: the ground along the centreline every 2 m, smoothed over 24 m
		var prof := PackedFloat32Array()
		var total := 0.0
		for k in pts.size() - 1:
			total += (pts[k + 1] as Vector2).distance_to(pts[k])
		var ns := int(total / 2.0) + 2
		for j in ns:
			var p := _along(pts, minf(j * 2.0, total))
			prof.append(height_at(p.x, p.y))
		var sm_prof := prof.duplicate()
		for j in ns:
			var acc := 0.0
			var wsum := 0.0
			for q in range(-6, 7):
				var jj := clampi(j + q, 0, ns - 1)
				var wq := 1.0 - absf(q) / 7.0
				acc += prof[jj] * wq
				wsum += wq
			sm_prof[j] = acc / wsum
		var half := w * 0.5
		var reach := half + 7.0
		var road_w_now := w
		var hold := hf.duplicate()
		_stamp_line(pts, reach, func(i: int, d: float, s: float) -> void:
			var fj := clampf(s / 2.0, 0.0, ns - 1.001)
			var j0 := floori(fj)
			var ty := lerpf(sm_prof[j0], sm_prof[j0 + 1], fj - j0) - 0.06 + 0.08 * (1.0 - sm(d / half))   # a slight crown
			var k := sm((d - half - 0.6) / 6.0)
			var nh := lerpf(ty, hold[i], k)
			if d < road_d[i]:
				road_d[i] = d
				road_w[i] = road_w_now
				hf[i] = nh
			elif road_d[i] > road_w[i] * 0.5 + 0.6:
				hf[i] = lerpf(nh, hf[i], 0.5)
		)


static func _along(pts: Array, s: float) -> Vector2:
	var acc := 0.0
	for k in pts.size() - 1:
		var a: Vector2 = pts[k]
		var b: Vector2 = pts[k + 1]
		var L := a.distance_to(b)
		if acc + L >= s:
			return a.lerp(b, (s - acc) / maxf(L, 1e-6))
		acc += L
	return pts[pts.size() - 1]


func _stream() -> void:
	var pts: Array = []
	var ys := PackedFloat32Array()
	for p: Vector3 in FarmPlan.stream():
		pts.append(Vector2(p.x, p.z))
		ys.append(p.y)
	var lens := PackedFloat32Array([0.0])
	for k in pts.size() - 1:
		lens.append(lens[k] + (pts[k + 1] as Vector2).distance_to(pts[k]))
	var half := FarmPlan.STREAM_HALF
	var hold := hf.duplicate()
	_stamp_line(pts, half + 26.0, func(i: int, d: float, s: float) -> void:
		var k := 0
		while k < lens.size() - 2 and lens[k + 1] < s:
			k += 1
		var wy := lerpf(ys[k], ys[k + 1], clampf((s - lens[k]) / maxf(lens[k + 1] - lens[k], 1e-6), 0.0, 1.0))
		var nat: float = hold[i]
		var bank := 4.0 + 1.6 * maxf(0.0, nat - wy - 1.0)
		if d > half + bank:
			return
		if d >= stream_d[i]:
			return
		stream_d[i] = d
		stream_y[i] = wy
		var bed := wy - 0.75 + 0.35 * sm(d / half)
		var edge := maxf(nat, wy + 0.55)
		hf[i] = lerpf(bed, edge, sm((d - half + 0.4) / bank))
	)


func _fields() -> void:
	for fi in FarmPlan.FIELDS.size():
		var F: Array = FarmPlan.FIELDS[fi]
		var cx: float = F[0]
		var cz: float = F[1]
		var hx: float = float(F[2]) * 0.5
		var hz: float = float(F[3]) * 0.5
		var yaw: float = F[4]
		var R := sqrt(hx * hx + hz * hz) + 1.0
		var cs := cos(yaw)
		var sn := sin(yaw)
		for r in range(maxi(0, floori(cz - R - oz)), mini(H, ceili(cz + R - oz) + 1)):
			for c in range(maxi(0, floori(cx - R - ox)), mini(W, ceili(cx + R - ox) + 1)):
				var dx := ox + c - cx
				var dz := oz + r - cz
				# field frame: u along the rows (x after turning by yaw), v across
				var u := dx * cs - dz * sn
				var v := dx * sn + dz * cs
				if absf(u) <= hx and absf(v) <= hz:
					var i := _i(c, r)
					if road_d[i] > road_w[i] * 0.5 + 1.0 and stream_d[i] > FarmPlan.STREAM_HALF + 3.0:
						field_id[i] = fi
						field_uv[i] = Vector2(u, v)


## the ground height (bilinear over the 1 m corners, as ZoneBoxWorld.ground_at); the base shape outside the field
func height_at(x: float, z: float) -> float:
	var u := x - ox
	var v := z - oz
	if u < 0.0 or v < 0.0 or u >= W - 1 or v >= H - 1:
		return base_height(x, z)
	var c := floori(u)
	var r := floori(v)
	var fu := u - c
	var fv := v - r
	var i := r * W + c
	return (hf[i] * (1.0 - fu) + hf[i + 1] * fu) * (1.0 - fv) + (hf[i + W] * (1.0 - fu) + hf[i + W + 1] * fu) * fv


func normal_at(x: float, z: float) -> Vector3:
	var hx := height_at(x + 0.5, z) - height_at(x - 0.5, z)
	var hz := height_at(x, z + 0.5) - height_at(x, z - 0.5)
	return Vector3(-hx, 1.0, -hz).normalized()


func _corner(x: float, z: float) -> int:
	var c := clampi(roundi(x - ox), 0, W - 1)
	var r := clampi(roundi(z - oz), 0, H - 1)
	return r * W + c


func road_dist(x: float, z: float) -> float:
	return road_d[_corner(x, z)]


func stream_dist(x: float, z: float) -> float:
	return stream_d[_corner(x, z)]


func field_at(x: float, z: float) -> int:
	return field_id[_corner(x, z)]


## the surface class painted at (x, z) (bullet impacts)
func class_at(x: float, z: float) -> int:
	var w := wts[_corner(x, z)]
	var best := 0
	var bv := w.r
	for k in [1, 2, 3]:
		if w[k] > bv:
			bv = w[k]
			best = k
	return CLS[best]


## darken the ground under / round a placed object (ground contact shade, as the kits' G channel does on the pieces)
func stamp_shade(x: float, z: float, rx: float, rz: float, k: float, yaw := 0.0) -> void:
	var R := maxf(rx, rz) + 1.5
	var cs := cos(yaw)
	var sn := sin(yaw)
	for r in range(maxi(0, floori(z - R - oz)), mini(H, ceili(z + R - oz) + 1)):
		for c in range(maxi(0, floori(x - R - ox)), mini(W, ceili(x + R - ox) + 1)):
			var dx := ox + c - x
			var dz := oz + r - z
			var u := absf(dx * cs - dz * sn)
			var v := absf(dx * sn + dz * cs)
			var e := Vector2(maxf(u - rx, 0.0), maxf(v - rz, 0.0)).length()
			var s := 1.0 - k * (1.0 - sm(e / 1.5))
			var i := r * W + c
			shade[i] = minf(shade[i], s)


static func hexc(s: String) -> Color:
	return Color.html(s)


## paint every corner: albedo (display colour) and class weights. Call after the layout stamped its shade.
## Colours: the moorland theme's terrain palette of Inkbolt (grass low / high / patch, track, ruts, verge, gritstone)
## plus farm soils.
func paint() -> void:
	var g_low := hexc("#7DA04A")
	var g_high := hexc("#93AE58")
	var g_patch := hexc("#8DAA52")
	var g_bleach := hexc("#B9AE60")
	var g_dark := hexc("#5F7A39")
	var g_lush := hexc("#6A8F3E")
	var track := hexc("#A0927B")
	var rut := hexc("#7F7565")
	var verge := hexc("#8E7D5E")
	var strip := hexc("#8BA052")
	var rock_a := hexc("#8C8576")
	var rock_b := hexc("#6E685B")
	var mud := hexc("#6B6250")
	var bed := hexc("#5A5444")
	var soil_a := hexc("#6E5038")
	var soil_b := hexc("#5B412D")
	var stubble := hexc("#A38E58")
	var yard := hexc("#A29D92")
	var yard_dark := hexc("#8A867C")
	var square := hexc("#B3A78C")
	var camp := hexc("#9E8E6C")
	var forest := hexc("#55703A")
	for r in H:
		var z := oz + r
		for c in W:
			var x := ox + c
			var i := r * W + c
			var m := _n1.get_noise_2d(x * 1.7, z * 1.7)
			var f := _n3.get_noise_2d(x, z)
			var h := hf[i]
			# grass: low / high by height and noise, bleached drifts, dark hollows
			var cc := g_low.lerp(g_high, clampf(0.5 + 0.5 * m + (h - 6.0) * 0.02, 0.0, 1.0))
			cc = cc.lerp(g_patch, 0.35 * (0.5 + 0.5 * f))
			if m > 0.45:
				cc = cc.lerp(g_bleach, sm((m - 0.45) / 0.25) * 0.55)
			if m < -0.5:
				cc = cc.lerp(g_dark, sm((-m - 0.5) / 0.3) * 0.5)
			var w := Color(1.0, 0.0, 0.0, 0.0)
			# woods on the hills round the valley: a darker forest floor
			var od := outside(x, z)
			if od > -8.0:
				var k0 := sm((od + 8.0) / 20.0)
				cc = cc.lerp(forest, k0 * 0.8)
				w = Color(1.0 - 0.4 * k0, 0.4 * k0, 0.0, 0.0)
			# slopes: gritstone breaking through
			var nx := hf[i + 1] - hf[i - 1] if c > 0 and c < W - 1 else 0.0
			var nz := hf[i + W] - hf[i - W] if r > 0 and r < H - 1 else 0.0
			var slope := sqrt(nx * nx + nz * nz) * 0.5
			if slope > 0.45:
				var kr := sm((slope - 0.45) / 0.35)
				cc = cc.lerp(rock_a.lerp(rock_b, 0.5 + 0.5 * f), kr)
				w = w.lerp(Color(0.0, 0.1, 0.9, 0.0), kr)
			# fields
			var fi := field_id[i]
			if fi >= 0:
				var crop: String = FarmPlan.FIELDS[fi][5]
				var uv := field_uv[i]
				var fhx: float = float(FarmPlan.FIELDS[fi][2]) * 0.5
				var fhz: float = float(FarmPlan.FIELDS[fi][3]) * 0.5
				var edge := minf(fhx - absf(uv.x), fhz - absf(uv.y))
				var ke := sm((edge - 0.6) / 1.6)
				var fc := cc
				var fw := w
				match crop:
					"plough":
						fc = soil_a.lerp(soil_b, 0.5 + 0.5 * sin(uv.y * TAU / 1.1)).lerp(soil_a, 0.25 * f)
						fw = Color(0.0, 1.0, 0.0, 0.0)
					"wheat", "corn":
						# furrows under the rows (the plants stand on the ridges)
						var rowp := 0.62 if crop == "wheat" else 0.95
						fc = soil_a.lerp(soil_b, 0.5 + 0.5 * sin(uv.y * TAU / rowp)).lerp(stubble, 0.18 + 0.1 * f)
						fw = Color(0.0, 1.0, 0.0, 0.0)
					"cabbage":
						fc = soil_a.lerp(soil_b, 0.4 + 0.3 * f)
						fw = Color(0.1, 0.9, 0.0, 0.0)
					"pasture":
						fc = cc.lerp(g_high, 0.35).lerp(g_bleach, 0.15 * (0.5 + 0.5 * f))
				cc = cc.lerp(fc, ke)
				w = w.lerp(fw, ke)
			# camps
			var dv := Vector2(x - FarmPlan.VILLAGE.x, z - FarmPlan.VILLAGE.z).length()
			if dv < 18.0:
				var kv := 1.0 - sm((dv - 11.0) / 7.0)
				cc = cc.lerp(square.lerp(verge, 0.3 + 0.3 * f), kv)
				w = w.lerp(Color(0.05, 0.55, 0.0, 0.4), kv)
			var fx0 := absf(x - FarmPlan.FACTORY.x)
			var fz0 := absf(z - (FarmPlan.FACTORY.z + 2.0))
			var fe := maxf(fx0 - 46.0, fz0 - 40.0)
			if fe < 5.0:
				var ky := 1.0 - sm((fe + 1.0) / 6.0)
				cc = cc.lerp(yard.lerp(yard_dark, clampf(0.5 + 0.6 * m + 0.3 * f, 0.0, 1.0)), ky)
				w = w.lerp(Color(0.0, 0.1, 0.0, 0.9), ky)
			var dr := Vector2(x - FarmPlan.RELAY.x, z - FarmPlan.RELAY.z).length()
			if dr < 20.0:
				var kc := (1.0 - sm((dr - 10.0) / 10.0)) * (0.6 + 0.4 * f)
				cc = cc.lerp(camp, kc)
				w = w.lerp(Color(0.3, 0.7, 0.0, 0.0), kc)
			# roads: gravel with two darker ruts, a grass strip down the middle of the narrow ones, a trodden verge
			var rd := road_d[i]
			if rd < 12.0:
				var half := road_w[i] * 0.5
				if rd < half:
					var tc := track.lerp(verge, 0.25 + 0.25 * f)
					var rk := absf(rd - half * 0.48)
					if rk < 0.42:
						tc = tc.lerp(rut, 0.85 * (1.0 - sm(rk / 0.42)))
					if road_w[i] < 5.0 and rd < 0.45:
						tc = strip
					var ke2 := 1.0 - sm((rd - half + 0.5) / 0.6)
					cc = cc.lerp(tc, ke2)
					var wr := Color(0.65, 0.35, 0.0, 0.0)
					if rk < 0.42:
						wr = Color(0.3, 0.7, 0.0, 0.0)
					w = w.lerp(wr, ke2)
				elif rd < half + 1.6:
					var kv2 := (1.0 - sm((rd - half) / 1.6)) * 0.6
					cc = cc.lerp(verge, kv2)
					w = w.lerp(Color(0.4, 0.6, 0.0, 0.0), kv2)
			# the stream: its bed, mud banks, lush grass along it
			var sd := stream_d[i]
			if sd < 10.0:
				var half2 := FarmPlan.STREAM_HALF
				if sd < half2 + 0.3:
					cc = bed.lerp(mud, 0.3 + 0.3 * f)
					w = Color(0.0, 0.7, 0.3, 0.0)
				elif sd < half2 + 1.6:
					var kb := 1.0 - sm((sd - half2 - 0.3) / 1.3)
					cc = cc.lerp(mud, kb * 0.85)
					w = w.lerp(Color(0.1, 0.8, 0.1, 0.0), kb)
				else:
					cc = cc.lerp(g_lush, (1.0 - sm((sd - half2 - 1.6) / 6.0)) * 0.6)
			cc = cc * shade[i]
			cc.a = 1.0
			col[i] = cc
			wts[i] = w
