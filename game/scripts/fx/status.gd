class_name InkStatus
extends RefCounted
## Port of Inkbolt src/game/status.js (IB.Status): status effects on robots, damage over time ('shock' blue sparks,
## 'acid' green drips), with their visuals (Boom.status_fx + ink puffs + coloured damage numbers).
##   InkStatus.apply(robot, kind, dps, dur)   adds dps x dur damage to the robot's pool of that kind and keeps it
##                                            burning for at least dur seconds
##   InkStatus.update(dt, on_kill)            drains every pool evenly over its remaining time; ticks land every
##                                            0.4 s through the AI (FxEnv.ai.damage) and pop a coloured damage number
## A robot is whatever the enemy code uses (Dictionary or object) with on, x, y, z, type, state, rogue.
## Pooled entries, no allocation per frame.

const TICK := 0.4
const CAP := 64
const KINDS := {
	"shock": {"colors": [0x5FC2FF, 0xFFFDF7, 0x2F7BEA], "sound": "zap"},
	"acid": {"colors": [0x7BE34A, 0xC8FF8A, 0x3FAE2A], "sound": "sizzle"},
}

class Entry:
	var on := false
	var r: Variant = null
	var kind := ""
	var pool := 0.0; var left := 0.0; var acc := 0.0; var tick := 0.0; var fx := 0.0; var total := 0.0; var wait := 0.0

static var list: Array[Entry] = []


static func _ensure() -> void:
	if list.is_empty():
		for i in CAP:
			list.append(Entry.new())


static func _entry(r: Variant, kind: String) -> Entry:
	_ensure()
	var free: Entry = null
	for e in list:
		if e.on and is_same(e.r, r) and e.kind == kind:
			return e
		if not e.on and free == null:
			free = e
	if free == null:
		return null
	free.on = true; free.r = r; free.kind = kind; free.pool = 0.0; free.left = 0.0; free.acc = 0.0; free.tick = TICK * 0.5; free.fx = 0.0; free.total = 0.0; free.wait = 0.0
	return free


## S.apply(r, kind, dps, dur): returns the status entry (or null when the robot cannot take it)
static func apply(r: Variant, kind: String, dps: float, dur: float) -> Entry:
	if r == null or not bool(FxEnv.g(r, "on", true)) or float(FxEnv.g(r, "rogue", 0.0)) > 0.0:
		return null
	var st: String = str(FxEnv.g(r, "state", ""))
	if st == "pose" or st == "spawn" or not KINDS.has(kind) or not (dps > 0.0) or not (dur > 0.0):
		return null
	var e := _entry(r, kind)
	if e == null:
		return null
	e.pool += dps * dur
	e.left = maxf(e.left, dur)
	return e


static func has(r: Variant, kind := "") -> bool:
	for e in list:
		if e.on and is_same(e.r, r) and (kind == "" or e.kind == kind):
			return true
	return false


static func active() -> int:
	var n := 0
	for e in list:
		if e.on:
			n += 1
	return n


## drop every status on one robot (a wreck turned rogue by Handy Helpers fights on clean)
static func clear_robot(r: Variant) -> void:
	for e in list:
		if e.on and is_same(e.r, r):
			e.on = false
			e.r = null


static func clear() -> void:
	for e in list:
		e.on = false
		e.r = null


static func _robot_top(r: Variant) -> float:
	var v: Variant = FxEnv.vis(str(FxEnv.g(r, "type", "")))
	return float(FxEnv.g(r, "y")) + (float(v["y1"]) if v != null else 0.9)


static func _deal(e: Entry, on_kill: Callable) -> void:
	var r: Variant = e.r
	var amt := e.acc
	e.acc = 0.0
	if amt <= 0.0 or not bool(FxEnv.g(r, "on", true)):
		return
	e.total += amt
	InkFX.damage_number(float(FxEnv.g(r, "x")), _robot_top(r) + 0.15, float(FxEnv.g(r, "z")), amt, e.kind)
	if FxEnv.ai != null and FxEnv.ai.has_method("damage"):
		FxEnv.ai.call("damage", r, amt, {}, on_kill)


# per-kind visuals, a few particles per second per robot
static func _sparks(e: Entry, dt: float) -> void:
	var r: Variant = e.r
	var v: Variant = FxEnv.vis(str(FxEnv.g(r, "type", "")))
	if v == null:
		return
	var K: Dictionary = KINDS[e.kind]
	e.fx -= dt
	if e.fx > 0.0:
		return
	var rad := float(v["radius"])
	var rx: float = FxEnv.g(r, "x"); var ry: float = FxEnv.g(r, "y"); var rz: float = FxEnv.g(r, "z")
	var y0 := ry + float(v["y0"])
	var y1 := ry + float(v["y1"])
	var a := FxRand.r() * PI * 2.0
	var x := rx + cos(a) * rad * 0.9
	var z := rz + sin(a) * rad * 0.9
	var y := y0 + (y1 - y0) * (0.2 + FxRand.r() * 0.8)
	var cols: Array = K["colors"]
	if Boom.ready:
		# comic arcs crawling over the body + sparks (shock); drips, popping bubbles and sizzle steam (acid)
		e.fx = 0.07 if e.kind == "shock" else 0.08
		Boom.status_fx(e.kind, r, x, y, z, rad, y0, y1)
		InkFX.puff(x, y, z, 1, cols[int(FxRand.r() * 2.0)], 0.07, 0.16, 3.0 if e.kind == "shock" else 0.5, 0.0 if e.kind == "shock" else 6.0)
		if e.kind == "acid" and FxRand.r() < 0.15:
			Sfx.at("sizzle", Vector3(rx, ry, rz), 0.25)
		return
	if e.kind == "shock":
		e.fx = 0.06
		InkFX.puff(x, y, z, 2, cols[int(FxRand.r() * 2.0)], 0.09, 0.2, 4.5)
		# a little zig-zag arc jumping across the body now and then
		if FxRand.r() < 0.35:
			var b := a + 1.2 + FxRand.r() * 1.6
			var mx := rx + cos((a + b) / 2.0) * rad * 1.25
			var mz := rz + sin((a + b) / 2.0) * rad * 1.25
			var my := y + (FxRand.r() - 0.5) * 0.3
			InkFX.tracer(x, y, z, mx, my, mz)
			InkFX.tracer(mx, my, mz, rx + cos(b) * rad * 0.9, y + (FxRand.r() - 0.5) * 0.3, rz + sin(b) * rad * 0.9)
	else:
		e.fx = 0.07
		# drips fall off the body; now and then a bubble pops up off the top
		InkFX.puff(x, y, z, 1, cols[0 if FxRand.r() < 0.7 else 2], 0.1, 0.16, 0.5, 9.0)
		if FxRand.r() < 0.35:
			var bx := rx + (FxRand.r() - 0.5) * rad
			var bz := rz + (FxRand.r() - 0.5) * rad
			InkFX.puff(bx, y1, bz, 1, cols[1], 0.07, 0.2, 0.4, -2.0)


## S.update(dt, onKill)
static func update(dt: float, on_kill := Callable()) -> void:
	if not (dt > 0.0):
		return
	for e in list:
		if not e.on:
			continue
		var r: Variant = e.r
		if r == null or (r is Object and not is_instance_valid(r)) or not bool(FxEnv.g(r, "on", true)) or str(FxEnv.g(r, "state", "")) == "pose" or float(FxEnv.g(r, "rogue", 0.0)) > 0.0:
			e.on = false
			e.r = null
			continue
		var take := e.pool * dt / e.left if e.left > dt else e.pool
		e.pool -= take; e.acc += take; e.left -= dt; e.tick -= dt
		_sparks(e, dt)
		# a long, thin burn lands once at least a whole point has built up, so the coloured numbers stay honest
		# (or after 1.2 s at the latest)
		e.wait += dt
		if e.tick <= 0.0 or e.left <= 0.0:
			e.tick = TICK
			if e.acc >= 1.0 or e.wait >= 1.2 or e.left <= 0.0:
				e.wait = 0.0
				_deal(e, on_kill)
		if e.left <= 0.0 or e.pool <= 1e-6:
			if e.acc > 0.0:
				_deal(e, on_kill)
			e.on = false
			e.r = null
