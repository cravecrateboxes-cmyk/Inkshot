class_name FarmPlan
extends RefCounted
## The Farmlands map plan: a farm valley near the city of Halden, Sector 1. Data only (anchors, roads, the stream,
## fields, pads); FarmTerrain shapes the ground from it and FarmLayout places the kit pieces on it.
##
## Axes as Inkbolt: metres, +X east, -Z north, yaw 0 looks north (-Z). The valley runs north - south between the
## windmill ridge (west) and the relay ridge (east); wooded hills close it on every side, a mountain range stands
## far behind them.
##
##   north hills ......................................................................
##             FACTORY (robot factory yard, chimney)         stream from the NE hills
##   WINDMILL        corn / wheat fields                         \
##   RIDGE            VILLAGE (square, well, houses) -- road --- bridge 2 --- RELAY (east ridge camp, mast)
##   (turbines)         | cabbage, ploughed fields, hedgerows   /
##         EVAC (meadow, pad) -- track -- bridge 1 (main road over the stream)
##                                  DROP (knoll; the vista north: turbines left, chimney ahead, mast right)
##   south hills .......................................................................

const DROP := Vector3(0, 0, 165)
const VILLAGE := Vector3(-45, 0, 45)
const RELAY := Vector3(108, 0, 8)
const FACTORY := Vector3(0, 0, -95)
const WINDMILLS := Vector3(-128, 0, -25)
const EVAC := Vector3(-78, 0, 128)

## the playable rectangle (the movement bounds stand in the woods just outside it)
const PLAY := Rect2(-185, -185, 370, 400)
## the heightfield the box world, the colliders and the near ground mesh share (1 m corners)
const TX0 := -240
const TZ0 := -240
const TW := 480
const TH := 500
## the near ground mesh (1 m grid, 40 m tiles); the ground beyond is the far ring (FarTerrain)
const NEAR := Rect2(-240, -240, 480, 500)
const TILE := 40.0

const VALLEY_Y := 4.0

## roads: [width, [points x, z ...]]; the main road first
const ROADS := [
	[6.5, [Vector2(0, 168), Vector2(-4, 150), Vector2(-10, 132), Vector2(-17, 116), Vector2(-27, 96), Vector2(-38, 74), Vector2(-45, 58), Vector2(-45, 34), Vector2(-38, 12), Vector2(-27, -12), Vector2(-14, -36), Vector2(-4, -54)]],
	[4.5, [Vector2(-58, 40), Vector2(-76, 30), Vector2(-96, 14), Vector2(-112, -4), Vector2(-122, -18)]],
	[4.5, [Vector2(-32, 47), Vector2(-8, 50), Vector2(18, 48), Vector2(40, 43), Vector2(62, 33), Vector2(84, 22), Vector2(100, 13)]],
	[3.5, [Vector2(-28, 99), Vector2(-46, 108), Vector2(-62, 118), Vector2(-72, 124)]],
	[3.5, [Vector2(-122, -18), Vector2(-127, -42), Vector2(-129, -66)]],
	[3.5, [Vector2(-122, -18), Vector2(-124, 4), Vector2(-121, 22)]],
	[3.0, [Vector2(52, -60), Vector2(70, -38), Vector2(84, -16), Vector2(98, 2)]],
]

## the stream, from the north-east hills down the valley and out through the south-west hills: points + water height
const STREAM := [
	Vector3(96, 9.0, -230), Vector3(84, 6.6, -175), Vector3(72, 4.4, -125), Vector3(62, 3.4, -80), Vector3(54, 2.9, -40),
	Vector3(46, 2.6, 0), Vector3(38, 2.4, 43), Vector3(26, 2.2, 82), Vector3(6, 2.0, 106), Vector3(-17, 1.8, 118),
	Vector3(-34, 1.6, 140), Vector3(-50, 1.4, 168), Vector3(-66, 1.2, 205), Vector3(-80, 1.6, 260)]
const STREAM_HALF := 2.6

static var _stream_cache: Array = []

## the stream's course: STREAM densified every 4 m with a meander (amplitude about 7 m, a bend every 70 m or so)
## laid across it, the water height interpolated along it. Cached.
static func stream() -> Array:
	if not _stream_cache.is_empty():
		return _stream_cache
	var out: Array = []
	var acc := 0.0
	for k in STREAM.size() - 1:
		var a: Vector3 = STREAM[k]
		var b: Vector3 = STREAM[k + 1]
		var L := Vector2(b.x - a.x, b.z - a.z).length()
		var dir := Vector2(b.x - a.x, b.z - a.z) / L
		var side := Vector2(-dir.y, dir.x)
		var n := maxi(1, int(L / 4.0))
		for i in n:
			var t := float(i) / n
			var s := acc + t * L
			var m := 7.0 * sin(s / 23.0) + 3.0 * sin(s / 9.0 + 1.3)
			# no meander where the stream enters and leaves the map (it runs on in the hills)
			m *= clampf((s - 20.0) / 60.0, 0.0, 1.0)
			var p := Vector2(a.x, a.z).lerp(Vector2(b.x, b.z), t) + side * m
			out.append(Vector3(p.x, lerpf(a.y, b.y, t), p.y))
		acc += L
	out.append(STREAM[STREAM.size() - 1])
	_stream_cache = out
	return out


## where a road crosses the stream: [{x, z, yaw (along the road), road}]
static func crossings() -> Array:
	var res: Array = []
	var S := stream()
	for ri in ROADS.size():
		var pts: Array = ROADS[ri][1]
		for k in pts.size() - 1:
			var a: Vector2 = pts[k]
			var b: Vector2 = pts[k + 1]
			for j in S.size() - 1:
				var c := Vector2(S[j].x, S[j].z)
				var d := Vector2(S[j + 1].x, S[j + 1].z)
				var hit: Variant = Geometry2D.segment_intersects_segment(a, b, c, d)
				if hit != null:
					var h: Vector2 = hit
					res.append({"x": h.x, "z": h.y, "yaw": atan2(-(b.y - a.y), b.x - a.x), "road": ri})
	return res

## flat pads: [x, z, radius, falloff, height or NAN (= the ground there)]
const PADS := [
	[-45.0, 45.0, 26.0, 14.0, NAN],      # village square + houses
	[0.0, -95.0, 52.0, 18.0, NAN],       # factory yard
	[108.0, 8.0, 18.0, 12.0, NAN],       # relay camp
	[0.0, 165.0, 10.0, 12.0, NAN],       # drop knoll
	[-78.0, 128.0, 16.0, 12.0, NAN],     # evac pad
	[-130.0, -70.0, 9.0, 9.0, NAN],      # turbine pads
	[-136.0, -22.0, 9.0, 9.0, NAN],
	[-126.0, 26.0, 9.0, 9.0, NAN],
]

## fields: [centre x, z, size x, z, yaw (rad), crop]; crops: wheat corn cabbage plough pasture
const FIELDS := [
	[112.0, 150.0, 40.0, 28.0, 0.2, "wheat"],
	[146.0, 104.0, 26.0, 34.0, -0.3, "pasture"],
	[-122.0, 150.0, 34.0, 26.0, 0.15, "plough"],
	[-146.0, 104.0, 24.0, 28.0, 0.35, "cabbage"],
	[138.0, 54.0, 26.0, 24.0, -0.2, "corn"],
	[62.0, 178.0, 34.0, 22.0, 0.1, "pasture"],
	[-150.0, -120.0, 26.0, 22.0, 0.3, "pasture"],
	[94.0, -80.0, 28.0, 24.0, 0.2, "wheat"],
	[34.0, 138.0, 44.0, 30.0, 0.12, "wheat"],
	[-68.0, 84.0, 34.0, 26.0, -0.35, "cabbage"],
	[52.0, 96.0, 32.0, 30.0, 0.30, "plough"],
	[-8.0, 76.0, 22.0, 30.0, -0.45, "pasture"],
	[2.0, 8.0, 34.0, 30.0, 0.0, "corn"],
	[-2.0, -26.0, 30.0, 18.0, 0.0, "wheat"],
	[-85.0, -2.0, 30.0, 22.0, -0.7, "pasture"],
	[75.0, -8.0, 30.0, 26.0, 0.55, "plough"],
	[-100.0, 64.0, 30.0, 24.0, -0.2, "wheat"],
	[78.0, 64.0, 30.0, 34.0, 0.3, "cabbage"],
]
