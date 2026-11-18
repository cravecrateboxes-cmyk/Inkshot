class_name EnemyHPBars
extends RefCounted
## Port of Inkbolt src/game/hpbars.js (IB.HPBars): a slim slanted health bar over each robot. Shows while a robot is
## hurt and within range, while it is under the crosshair, and for a few seconds after a hit; the fill drains with a
## delayed "chip" segment; a shield / armour row on top; a white flash on every hit; rogue robots (allies) are teal.
## ONE MultiMesh quad (one draw call), billboarded and sized in screen pixels by shaders/enemies/hpbar.gdshader.
##   bars.update(dt, cam)   every frame after the camera is placed (EnemyAI.sync does it when show_hpbars is on)
##   bars.clear()           FX.clear
## Test hook: stats().

const MAX := 24
const TOP := {"crawler": 0.98, "gunner": 1.12, "bomber": 1.0, "drone": 0.74, "soldier": 1.98, "blader": 1.02, "mech": 1.98, "grenadier": 1.98, "hawk": 0.72}

class Bar:
	extends RefCounted
	var on := false
	var hp := 0.0; var disp := 1.0; var chip := 1.0; var hold := 0.0; var dmgT := 99.0; var tgtT := 99.0; var a := 0.0; var flash := 0.0; var dieT := 0.0
	var x := 0.0; var y := 0.0; var z := 0.0; var sh := -1.0; var k := 0.0; var dist := 0.0
	var shv := NAN
	var ally := false

var ai: EnemyAI
var range_m := 30.0
var shown := 0
var hidden := false            ## hudHidden() / title mode: the game loop sets it
var _mm: MultiMesh
var _mi: MultiMeshInstance3D
var _mat: ShaderMaterial
var _list: Array[EnemyRobot] = []
var _type_col := {}


func _init(owner_ai: EnemyAI) -> void:
	ai = owner_ai


func _ensure() -> bool:
	if _mi != null:
		return true
	if not ai.is_inside_tree():
		return false
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/enemies/hpbar.gdshader")
	_mat.render_priority = 20
	InkLook._register(_mat, "toon", "world")
	var q := QuadMesh.new()
	q.size = Vector2(1, 1)
	_mm = MultiMesh.new()
	_mm.transform_format = MultiMesh.TRANSFORM_3D
	_mm.use_colors = true
	_mm.use_custom_data = true
	_mm.mesh = q
	_mm.instance_count = MAX
	_mm.visible_instance_count = 0
	_mm.custom_aabb = AABB(Vector3(-4096, -512, -4096), Vector3(8192, 1024, 8192))
	_mi = MultiMeshInstance3D.new()
	_mi.name = "hpbars"
	_mi.multimesh = _mm
	_mi.material_override = _mat
	_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_mi.top_level = true
	_mi.visible = false
	ai.add_child(_mi)
	return true


func _type_color(r: EnemyRobot) -> Vector3:
	if not _type_col.has(r.type):
		_type_col[r.type] = InkLook.rgb(String(r.def.get("color", "#C9CFD6")).trim_prefix("#").hex_to_int())
	return _type_col[r.type]


func _state_of(r: EnemyRobot) -> Bar:
	if r._hb == null:
		r._hb = Bar.new()
	return r._hb


# what the crosshair points at (one robot ray + one world ray a frame)
func _targeted(cam: Camera3D) -> EnemyRobot:
	var o := cam.global_position
	var d := -cam.global_transform.basis.z
	var rh: Variant = ai.raycast(o.x, o.y, o.z, d.x, d.y, d.z, 70.0)
	if rh == null:
		return null
	var t: float = rh["t"]
	if ai.W != null and ai.W.ray(o.x, o.y, o.z, d.x, d.y, d.z, t) and ai.W.hit_t < t:
		return null
	return rh["robot"]


func update(dt: float, cam: Camera3D) -> void:
	if cam == null or not _ensure():
		return
	if hidden:
		_mi.visible = false; _mm.visible_instance_count = 0; shown = 0
		return
	var vp := cam.get_viewport()
	var vh := float(vp.get_visible_rect().size.y) if vp != null else 720.0
	var vw := float(vp.get_visible_rect().size.x) if vp != null else 1280.0
	var px := InkLook.px_scale
	_mat.set_shader_parameter("u_px", (vh / 2.0) / tan(deg_to_rad(cam.fov) / 2.0))
	var phone := minf(vw, vh) / px < 520.0
	_mat.set_shader_parameter("u_s", (0.86 if phone else (1.25 if vh / px > 1300.0 else 1.0)) * px)
	_mat.set_shader_parameter("u_aa", 1.0 / maxf(1.0, px) + 0.25)
	var tgt := _targeted(cam)
	var cx := cam.global_position.x
	var cz := cam.global_position.z
	_list.clear()
	for r in ai.robots:
		var h: Bar = r._hb
		if not r.on:
			# killed: the bar empties and fades where the robot stood
			if h != null and h.on:
				h.on = false; h.dieT = 0.35 if h.a > 0.05 else 0.0; h.disp = 0.0
			if h != null and h.dieT > 0.0:
				h.dieT -= dt; h.chip = maxf(0.0, h.chip - dt * 3.0); h.flash = maxf(0.0, h.flash - dt * 5.0); h.k = h.a * maxf(0.0, h.dieT / 0.35)
				if h.dieT > 0.0:
					_list.append(r)
			continue
		if r.state == "pose":
			continue
		h = _state_of(r)
		var mx := r.maxHp if r.maxHp != 0.0 else 1.0
		var frac := maxf(0.0, minf(1.0, r.hp / mx))
		if not h.on:
			h.on = true; h.hp = r.hp; h.disp = frac; h.chip = frac; h.dmgT = 99.0; h.tgtT = 99.0; h.a = 0.0; h.flash = 0.0; h.dieT = 0.0
		if r.hp < h.hp - 1e-4:
			h.dmgT = 0.0; h.flash = 1.0; h.hold = 0.55; h.chip = maxf(h.chip, h.disp)
		elif r.hp > h.hp + 1e-4:
			h.chip = frac; h.disp = frac
		h.hp = r.hp
		var has_sh := r.maxShield > 0.0
		var ally := r.rogue > 0.0
		# a hit the shield soaked flashes the bar too (and keeps it up like any hit)
		if has_sh and not is_nan(h.shv) and r.shield < h.shv - 1e-4:
			h.dmgT = 0.0; h.flash = 1.0
		h.shv = r.shield
		# the top row: shield / armour, or for a rogue (ally) the seconds it has left
		if ally:
			h.sh = maxf(0.0, minf(1.0, r.rogue / (ai.rogueTime if ai.rogueTime != 0.0 else 15.0))) if is_finite(ai.rogueTime) else -1.0
		else:
			h.sh = maxf(0.0, minf(1.0, r.shield / r.maxShield)) if has_sh else -1.0
		h.ally = ally
		h.dmgT += dt; h.tgtT = 0.0 if is_same(r, tgt) else h.tgtT + dt
		h.disp += (frac - h.disp) * minf(1.0, dt * 16.0)
		if h.hold > 0.0:
			h.hold -= dt
		else:
			h.chip = maxf(h.disp, h.chip - dt * 0.9)
		h.flash = maxf(0.0, h.flash - dt * 6.0)
		var top: float = TOP[r.type] if TOP.has(r.type) else float(r.v.get("y1", 0.9)) + 0.3
		h.x = r.x; h.y = r.y - r.crouch * 0.12 + top + 0.08; h.z = r.z
		var dx := r.x - cx
		var dz := r.z - cz
		var dist := sqrt(dx * dx + dz * dz)
		var hurt := frac < 0.999 or (has_sh and h.sh < 0.999)
		var want := r.state != "spawn" and (h.tgtT < 1.1 or h.dmgT < 3.0 or ((hurt or ally) and dist < range_m))
		h.a = minf(1.0, h.a + dt / 0.12) if want else maxf(0.0, h.a - dt / 0.45)
		var far := maxf(0.0, minf(1.0, (range_m + 14.0 - dist) / 10.0))
		h.k = h.a * (maxf(far, 0.6) if (h.tgtT < 1.1 or h.dmgT < 3.0) else far)
		h.dist = dist
		if h.k > 0.01:
			_list.append(r)
	# too many: keep the most relevant (targeted, just hit, nearest)
	if _list.size() > MAX:
		_list.sort_custom(func(a: EnemyRobot, b: EnemyRobot) -> bool: return _score(a) < _score(b))
	var n := mini(MAX, _list.size())
	for k in n:
		var rb := _list[k]
		var s: Bar = rb._hb
		var base_hp := EnemyAI.dnum(rb.def, "hp", 30.0)
		var tc := Vector3(0.18039, 0.91765, 0.84706) if (rb.on and s.ally) else _type_color(rb)   # ALLY #2EEAD8
		_mm.set_instance_transform(k, Transform3D(Basis(tc, Vector3.UP, Vector3.BACK), Vector3(s.x, s.y, s.z)))
		_mm.set_instance_color(k, Color(s.disp, maxf(s.chip, s.disp), s.sh, s.k))
		_mm.set_instance_custom_data(k, Color(maxf(0.9, minf(1.7, 1.0 + 0.42 * log(base_hp / 40.0) / log(2.0))),
			maxf(2.0, minf(14.0, roundf((rb.maxHp if rb.maxHp != 0.0 else base_hp) / 12.0))), s.flash, 1.0 if (rb.on and s.ally) else 0.0))
	_mm.visible_instance_count = n; _mi.visible = n > 0; shown = n


static func _score(r: EnemyRobot) -> float:
	var h: Bar = r._hb
	return (-1000.0 if h.tgtT < 0.05 else 0.0) + (-500.0 if h.dmgT < 1.0 else 0.0) + h.dist + (0.0 if r.on else 200.0)


func clear() -> void:
	for r in ai.robots:
		if r._hb != null:
			var h: Bar = r._hb
			h.on = false; h.dieT = 0.0; h.a = 0.0
	if _mi != null:
		_mm.visible_instance_count = 0; _mi.visible = false
	shown = 0


## test / tuning hook: what is on screen
func stats() -> Dictionary:
	var out := []
	for r in ai.robots:
		var h: Bar = r._hb
		if h != null and h.k > 0.01 and (r.on or h.dieT > 0.0):
			out.append({"type": r.type, "hp": snappedf(h.disp, 0.001), "chip": snappedf(h.chip, 0.001), "a": snappedf(h.k, 0.01)})
	return {"shown": shown, "bars": out}
