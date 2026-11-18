class_name EnemyRobot
extends RefCounted
## One robot record of ai.js (newRobot) with the fields troops.js, jets.js, trooperrig.js and hpbars.js add to it.
## Field names are Inkbolt's own (camelCase) so effect and weapon code written from the JS reads them unchanged
## (r.get("maxShield"), r.get("tintHex") ...). Numbers are 64-bit floats like the JS doubles.

var type := ""
var slot := 0
var def := {}
var v := {}                 # AI.VIS[type]
var on := false
var state := "off"
var st := 0.0
var x := 0.0; var y := 0.0; var z := 0.0
var vx := 0.0; var vz := 0.0
var yaw := 0.0
var hp := 1.0; var maxHp := 1.0
var zone := -1
var flash := 0.0; var walk := 0.0; var crouch := 0.0
var token := false; var bit := false
var lx := 0.0; var lz := 0.0
var losT := 0.0
var seesPlayer := false
var lost := 0.0
var zig := 0.0
var sx := 0.0; var sz := 0.0; var sy := 0.0
var tx := 0.0; var tz := 0.0
var kx := 0.0; var kz := 0.0
var alert := 0.0; var blind := 0.0
var wanderT := 0.0; var wx := 0.0; var wz := 0.0
var leash := 0.0; var postX := 0.0; var postZ := 0.0   # open-world garrison post (EnemyAI.spawn_garrison)
var dmgMul := 1.0
var pose := false
var idleT := 0.0
# ranged / vehicle state
var cool := 0.0; var thinkT := 0.0
var mode := "approach"
var gx := 0.0; var gz := 0.0
var sdir := 1.0
var bump := 0.0
var shots := 0
var shotT := 0.0; var aimTo := 0.0
var roll := 0.0; var tilt := 0.0; var wob := 0.0; var lid := 0.0; var aim := -0.45; var gunOut := 0.0; var kick := 0.0
var hy := 0.0; var spin := 0.0; var bankX := 0.0; var bankZ := 0.0
var fuse := 0.0; var fuse0 := 0.6; var capPop := 0.0; var fizzT := 0.0
# walkable surfaces
var fy := 0.0; var gy := 0.0; var fvy := 0.0; var hop := 0.0; var landY := 0.0
# skills
var rogue := 0.0
var rogueEnd := false
var wet := 0.0
var tgt: EnemyRobot = null
var tgtT := 0.0
var slowT := 0.0; var slowMul := 0.0
var pull := 0.0; var pullTgt := 0.0; var pullT := 0.0
var pullX := NAN; var pullZ := NAN      # NAN = undefined
# overwhelm / pathing
var close := true
var held := false
var navT := 0.0
var ign: EnemyRobot = null
var ignT := 0.0; var rtT := 0.0; var pd := 0.0
# flyers
var ceil := INF
var ceilT := 0.0
# spawn can hop-out
var squash := 0.0; var canX := 0.0; var canZ := 0.0; var canY := 0.0
var can: Variant = null      # the spawn can record ({x, y, z, piv, yaw, a, v, hold}) or null
var maxShield := 0.0; var shield := 0.0
# per-instance look
var skin := 0
var has_tint := false
var tint := Vector3.ONE      # display values (THREE.Color r, g, b)
var tint2 := Vector3.ONE
var tintHex := -1
var split := ""
var specks := false
# ---- troops.js: Soldier family
var armour := 0
var torso := "A"
var helm := "A"
var shT := 99.0; var shFx := 0.0
var nades := 0
var ncool := 0.0; var mcool := 0.0
var act := ""
var sloppy := false
var legRel := 0.0; var legDir := 1.0; var legMove := 0.0
var rigPitch := 0.0; var rigPush := 0.0; var throwL := 0.0
var holdNade := false
var twist := 0.0
var launcher := ""
var shoulder := 0.0
var trVariant := -1          # -1 = undefined
var muzzleW := Vector3.ZERO  # world position of the muzzle (trooperrig / the Jet Trooper's pose)
var muzzleW_has := false     # JS: r.muzzleW is set (an object exists)
var muzzleW_set := false     # jets.js r.muzzleW.set
var handLW := Vector3.ZERO
var handLW_has := false
# ---- troops.js: Blade Bot
var weaponId := ""
var reach := 1.5
var hub := 0.0; var spinV := 3.0; var bspin := 0.0; var bspinV := 0.0
var hitT := 0.0; var lean := 0.0
var dashX := 0.0; var dashZ := 1.0; var dashT := 0.0
var swishT := 0.0; var starT := 0.0
var km := "hang"
var kR := 0.6; var kang := 0.0; var kangV := 0.0; var kTick := 0.0
var kTicks := 0; var kHits := 0
var kHit := false
var kLen := 0.6; var kFly := 0.0
var ks_has := false
var ksx := 0.0; var ksy := 0.0; var ksz := 0.0      # r.ks: the sickle
var csx := 0.0; var csy := 0.0; var csz := 0.0      # r.cs: where the chain leaves the weight
var kvx := 0.0; var kvy := 0.0; var kvz := 0.0      # r.kv
var ktx := 0.0; var kty := 0.0; var ktz := 0.0      # r.kt
# ---- troops.js: Hawk
var round := "bullet"
var fanT := 0.0; var dodge := 0.0; var dodgeT := 0.0; var hit0 := 0.0
# ---- jets.js
var elem := ""
var hover := 4.0
var hyT := 0.0
var pod := 0.0; var lidA := 0.0; var podAim := 0.0; var thrust := 0.6; var air := 1.0
var low := false
var vcool := 0.0; var dashCool := 0.0; var lostT := 0.0; var beepT := 0.0
var lockX := 0.0; var lockY := 0.0; var lockZ := 0.0; var lockK := 0.0
var puffT := 0.0
var volleys := 0; var dashes := 0
var riseT := 0.0
var pitch := 0.0; var pitchV := 0.0; var rollV := 0.0       # r.roll is shared with the wheel roll (as in the JS)
var legP := 0.0; var legPV := 0.0; var legR := 0.0; var legRV := 0.0; var legK := 0.0
var armP := 0.0; var armPV := 0.0; var armR := 0.0; var armRV := 0.0
var pvf := 0.0; var pvs := 0.0; var af := 0.0; var as_ := 0.0
var py := 0.0; var vy := 0.0
var f8 := NAN                # NAN = null
var steady := 1.0; var burst := 0.0; var pk0 := 0.0; var pk1 := 0.0; var jolt := 0.0
var altOff := 0.0; var altT := 0.0; var spdK := 1.0
var tubeW := PackedVector3Array()
var tube_has := false
# ---- hpbars.js r._hb
var _hb: Variant = null
# ---- hit proxy node (the Area3D hit contract), trooper rig
var proxy: Node = null


func _to_string() -> String:
	return "<%s#%d %s>" % [type, slot, state]
