class_name Sfx
extends Node
## Sound effects: a port of Inkbolt's IB.Audio (Source/src/game/audio.js) plus the gear sounds that
## Source/src/game/gear.js adds to it. Inkbolt has no music and no ambience; these 48 one-shots are all of its audio.
##
## The samples in res://assets/audio/*.wav are Inkbolt's own synth output (tools/audio/render_inkbolt_sfx.js runs
## audio.js and gear.js unmodified in headless Chromium and saves every buffer, 44.1 kHz 16-bit mono).
## This script ports the playback half of audio.js: A.play (gain, pitch, distance gain to 0 at 40 m on the XZ plane,
## equal-power stereo pan from the listener's right vector, 24-voice cap with the quietest-then-oldest voice stolen),
## A.gem (rising pitch chain), A.setEnabled / A.mute, and the master chain (gain 0.8 into a compressor).
##
## Call it through the static functions; they work from any script without an autoload entry:
##     Sfx.play("pip")                                              # IB.Audio.play('pip')
##     Sfx.play("crunch", {"pos": robot_position})                  # IB.Audio.play('crunch', { pos: r })
##     Sfx.play("boom", {"pos": Vector3(x, 0, z), "gain": 0.55, "pitch": 1.4})
##     Sfx.gem()                                                    # IB.Audio.gem(performance.now() / 1000)
##     Sfx.set_listener(player.x, player.z, player.yaw)             # A.listener = { x, z, yaw } (game.js:1380), every frame
##     Sfx.set_enabled(settings.sfx)                                # the one audio setting Inkbolt's menu has
## The node that does the work is made on first use and parked under the scene tree root. If this script is added
## as an autoload it must be under a name other than "Sfx" (a class_name and an autoload cannot share a name).

# ---------------------------------------------------------------- constants (audio.js)

## Every buffer name in IB.Audio.bufs, in creation order: audio.js RECIPES, then gear.js synth().
const NAMES: PackedStringArray = [
	"pip", "buzz", "gun", "dry", "magOut", "magIn", "slide", "draw", "hit", "core", "crunch", "bite", "hurt", "hop",
	"clank", "windup", "gate", "gateShut", "gem", "pickup", "step", "land", "ui", "uiBack", "hatch", "shove", "servo",
	"bolt", "boltHit", "fuse", "boom", "spinup", "swish", "slash", "rocket", "missile", "lock", "rotor",
	"shieldHit", "shieldBreak", "shieldUp", "shieldFull", "shieldNova", "overcharge", "lootDrop", "loot", "zap", "sizzle",
]
const DIR := "res://assets/audio/"
const MAX_VOICES := 24          # A.maxVoices
const MASTER_GAIN := 0.8        # A.master.gain
const FALLOFF_M := 40.0         # gain *= max(0, 1 - d / 40)
const MIN_GAIN := 0.01          # a positional sound at or below this gain is not played
const PAN_MIN_DIST := 0.5       # closer than this the sound is centred
const GAIN_TAU := 0.02          # setTargetAtTime time constant of setEnabled / mute
const GEM_WINDOW := 0.5         # gem chain: +1 semitone per gem inside this many seconds
const GEM_CAP := 6              # ... capped at +6

## Inkbolt's master DynamicsCompressor is set to threshold -14 dB, ratio 4, attack 3 ms, release 150 ms, with the
## Web Audio default knee of 30 dB. With that knee the whole 0 dBFS range sits inside the soft knee, so what the
## browser really does is mild: +0.59 dB of automatic make-up gain on everything, and a gain reduction that grows
## from 0 dB at -14 dBFS to 0.3 dB at -6, 1.0 dB at 0 and 2.4 dB at +6 dBFS, applied with a 6 ms look-ahead.
## Godot's compressor is a different design (hard knee, reduction of 2.08 * (1 - 1/ratio) dB per dB over the
## threshold, no look-ahead): Inkbolt's nominal numbers typed into it would squash a gunshot by more than 10 dB.
## The values below are the ones that reproduce the browser's output: they were fitted against Inkbolt's own graph
## rendered in Chromium over a 55 s scenario of real call sites (tools/audio/check_mix.sh; single sounds agree
## within 0.1 dB, layered moments within about 0.3 dB RMS).
const COMP_THRESHOLD_DB := -10.0
const COMP_RATIO := 1.06
const COMP_ATTACK_US := 500.0
const COMP_RELEASE_MS := 150.0
const COMP_MAKEUP_DB := 0.595    # Chromium: (1 / knee curve at full scale) ^ 0.6 = 1.0709
const COMP_MIX := 1.0

## weapons.js FIRE_SND: the shot sound and base pitch per gun id, else per weapon class, else ['gun', 1].
const FIRE_SND := {
	"pistol": ["pip", 1.0], "smg": ["buzz", 1.0], "rifle": ["gun", 1.05], "sniper": ["gun", 0.62], "handcannon": ["gun", 0.78],
	"twintap": ["pip", 1.12], "whisk": ["buzz", 1.18], "hornet": ["buzz", 0.9], "longtom": ["gun", 0.82], "brick": ["gun", 0.88],
	"triplet": ["gun", 1.12], "shotgun": ["gun", 0.66], "scrapper": ["gun", 0.6], "thunder": ["gun", 0.7], "vanguard": ["gun", 0.92],
	"railspike": ["gun", 1.3], "hothead": ["rocket", 1.05], "murmur": ["rocket", 0.82],
}

const BUS_COMP := &"SfxComp"       # compressor, sends to Master
const BUS_MASTER := &"SfxMaster"   # the 0.8 master gain (and the enable / mute fade), sends to SfxComp
const BUS_VOICE := "SfxV"          # SfxV0 .. SfxV23: one per voice, each with a panner, send to SfxMaster

# ---------------------------------------------------------------- static API (the IB.Audio surface)

static var _inst: Sfx = null
static var _warned: Dictionary = {}


## IB.Audio.play(name, opts). opts: "pitch" (playback rate, 0 or missing = 1), "gain" (missing = 1),
## "pos" (Vector3, Vector2 as (x, z), a Node3D, or anything with x and z: a Dictionary or an object).
static func play(sound: String, opts: Dictionary = {}) -> void:
	var s: Sfx = _node()
	if s != null:
		s._play(sound, opts)


## The sfx(name, at, gain, pitch) / play(name, r, gain) wrappers of boom.js, jets.js, troops.js, projectiles.js, ai.js.
static func at(sound: String, pos: Variant, gain: float = 1.0, pitch: float = 1.0) -> void:
	play(sound, {"pos": pos, "gain": gain, "pitch": pitch})


## IB.Audio.gem(now): the gem tick, +1 semitone per gem collected within 0.5 s of the last one, capped at +6.
## now is in seconds (Inkbolt passes performance.now() / 1000); leave it out to use the engine clock.
static func gem(now: float = -1.0) -> void:
	var s: Sfx = _node()
	if s != null:
		s._gem(now if now >= 0.0 else Time.get_ticks_msec() / 1000.0)


## The shot sound of weapons.js fire(): FIRE_SND[id] or FIRE_SND[cls] or ['gun', 1], pitched +/-4 % at random,
## scaled by the rarity feel (InkGunSkins.feel(tier): pitch, gain, ring); Epic and Legendary add a 'pip' ring on top.
static func fire(weapon_id: String, cls: String, feel: Dictionary = {}) -> void:
	var snd: Array = FIRE_SND.get(weapon_id, FIRE_SND.get(cls, ["gun", 1.0]))
	var f_pitch: float = float(feel.get("pitch", 1.0))
	var f_gain: float = float(feel.get("gain", 1.0))
	var f_ring: float = float(feel.get("ring", 0.0))
	play(str(snd[0]), {"pitch": float(snd[1]) * f_pitch * (1.0 + (randf() * 0.08 - 0.04)), "gain": f_gain})
	if f_ring != 0.0:
		play("pip", {"pitch": 1.9 + randf() * 0.1, "gain": f_ring})


## setTimeout(function () { IB.Audio.play(name, opts); }, ms): real time, not slowed by pause, hit-stop or time scale.
static func play_later(delay_s: float, sound: String, opts: Dictionary = {}) -> void:
	var s: Sfx = _node()
	if s == null:
		return
	if delay_s <= 0.0:
		s._play(sound, opts)
		return
	s._later.append([Time.get_ticks_usec() + int(delay_s * 1000000.0), sound, opts])


## A.listener = { x, z, yaw }: where the player is and which way they face. Inkbolt sets it every play frame from
## the player (not the camera), so recoil and shake do not move the stereo image.
static func set_listener(x: float, z: float, yaw: float) -> void:
	var s: Sfx = _node()
	if s != null:
		s._listener_set = true
		s._lx = x
		s._lz = z
		s._lyaw = yaw


## Forget the listener (Inkbolt before the first play frame: positional sounds then play centred at full gain,
## unless auto_listener finds a camera).
static func clear_listener() -> void:
	var s: Sfx = _node()
	if s != null:
		s._listener_set = false


## A.setEnabled(on): the "Sound effects" switch in Inkbolt's settings (settings.sfx). Off: play() does nothing and
## the master gain fades to 0.
static func set_enabled(on: bool) -> void:
	var s: Sfx = _node()
	if s != null:
		s.enabled = on
		s._target = MASTER_GAIN * s.duck * s.volume if on else 0.0


static func is_enabled() -> bool:
	var s: Sfx = _node()
	return s != null and s.enabled


## A.mute(m): fade the master to 0 (m true) or back to 0.8 (m false and enabled).
static func mute(m: bool) -> void:
	var s: Sfx = _node()
	if s != null:
		s._target = 0.0 if (m or not s.enabled) else MASTER_GAIN * s.volume


## Not in Inkbolt (its menu has only the on/off switch): an extra master volume, 0..1, default 1.
static func set_volume(v: float) -> void:
	var s: Sfx = _node()
	if s != null:
		s.volume = clampf(v, 0.0, 1.0)
		s._target = MASTER_GAIN * s.duck * s.volume if s.enabled else 0.0


## A.init(): Inkbolt builds its audio on the first key or click (browser autoplay rules). Here it happens on first
## use; call this at boot to load the samples and build the buses before the first sound is needed.
static func init() -> void:
	_node()


## A.resume(): a browser needs its AudioContext resumed after a gesture; nothing to do here.
static func resume() -> void:
	pass


## A.ready
static func is_ready() -> bool:
	return _inst != null and is_instance_valid(_inst) and _inst.loaded


## Number of voices sounding now (A.voices.length).
static func voice_count() -> int:
	return _inst.voices.size() if _inst != null and is_instance_valid(_inst) else 0


## Not in Inkbolt: cut every voice now (scene changes, tests). Queued play_later calls are dropped too.
static func stop_all() -> void:
	if _inst == null or not is_instance_valid(_inst):
		return
	for v: Dictionary in _inst.voices:
		_inst._players[int(v["i"])].stop()
	_inst.voices.clear()
	_inst._free.clear()
	for i in MAX_VOICES:
		_inst._free.append(i)
	_inst._later.clear()
	_inst._pending.clear()


## The node doing the work (made on first use).
static func node() -> Sfx:
	return _node()


static func _node() -> Sfx:
	if _inst != null and is_instance_valid(_inst):
		return _inst
	var tree: SceneTree = Engine.get_main_loop() as SceneTree
	if tree == null or tree.root == null:
		return null
	var s: Sfx = Sfx.new()
	s.name = "SfxPlayer"
	_inst = s
	s._setup()
	# the root can be busy adding children (a call from some node's _ready on the first frame): then the node joins
	# the tree at the end of this frame, and the sounds asked for until then start at that moment
	tree.root.add_child.call_deferred(s)
	return s


# ---------------------------------------------------------------- the node

var enabled: bool = true          # A.enabled
var loaded: bool = false          # A.ready
var duck: float = 1.0             # A.duck (Inkbolt never changes it)
var volume: float = 1.0           # extra master volume (not in Inkbolt)
var gem_chain: int = 0            # A.gemChain
var gem_t: float = 0.0            # A.gemT
## When no listener was set with set_listener, use the viewport's current Camera3D (position and yaw).
var auto_listener: bool = true
## A.voices: each {"i": player index, "g": gain after distance, "t": start time in seconds}
var voices: Array[Dictionary] = []
## counts for tests and tuning
var stats := {"played": 0, "stolen": 0, "skipped_far": 0, "unknown": 0}

var _streams: Dictionary = {}
var _players: Array[AudioStreamPlayer] = []
var _panners: Array[AudioEffectPanner] = []
var _free: Array[int] = []
var _pending: Array = []
var _later: Array = []
var _listener_set: bool = false
var _lx: float = 0.0
var _lz: float = 0.0
var _lyaw: float = 0.0
var _gain: float = MASTER_GAIN    # the master gain now
var _target: float = MASTER_GAIN  # ... and where it is heading
var _master_idx: int = -1
var _setup_done: bool = false


func _enter_tree() -> void:
	# added by hand or as an autoload: this node becomes the one the static functions use
	if _inst == null or not is_instance_valid(_inst):
		_inst = self
	_setup()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if _inst != self:
		queue_free()   # a second copy (the static functions already made one): one set of voices only
		return
	var p: Array = _pending
	_pending = []
	for e: Array in p:
		_play(e[0], e[1])


func _exit_tree() -> void:
	if _inst == self:
		_inst = null


func _setup() -> void:
	if _setup_done:
		return
	_setup_done = true
	process_mode = Node.PROCESS_MODE_ALWAYS
	for n: String in NAMES:
		var st: AudioStream = load(DIR + n + ".wav") as AudioStream
		if st == null:
			push_error("Sfx: missing sample " + DIR + n + ".wav")
			continue
		_streams[n] = st
	_build_buses()
	for i in MAX_VOICES:
		var pl := AudioStreamPlayer.new()
		pl.name = "V%d" % i
		pl.bus = StringName(BUS_VOICE + str(i))
		pl.finished.connect(_on_finished.bind(i))
		add_child(pl)
		_players.append(pl)
		_free.append(i)
	loaded = _streams.size() == NAMES.size()


## Master chain. Web Audio: voice gain -> StereoPanner -> master gain 0.8 -> DynamicsCompressor -> output.
## Here: voice player (volume) -> SfxV<i> (panner) -> SfxMaster (bus volume 0.8) -> SfxComp (compressor) -> Master.
## A Godot bus applies its volume after its effects, so the 0.8 gain sits on its own bus ahead of the compressor.
func _build_buses() -> void:
	if AudioServer.get_bus_index(BUS_COMP) < 0:
		AudioServer.add_bus()
		var ci: int = AudioServer.bus_count - 1
		AudioServer.set_bus_name(ci, BUS_COMP)
		AudioServer.set_bus_send(ci, &"Master")
		var comp := AudioEffectCompressor.new()
		comp.threshold = COMP_THRESHOLD_DB
		comp.ratio = COMP_RATIO
		comp.attack_us = COMP_ATTACK_US
		comp.release_ms = COMP_RELEASE_MS
		comp.gain = COMP_MAKEUP_DB
		comp.mix = COMP_MIX
		AudioServer.add_bus_effect(ci, comp)
	if AudioServer.get_bus_index(BUS_MASTER) < 0:
		AudioServer.add_bus()
		var mi: int = AudioServer.bus_count - 1
		AudioServer.set_bus_name(mi, BUS_MASTER)
		AudioServer.set_bus_send(mi, BUS_COMP)
	_master_idx = AudioServer.get_bus_index(BUS_MASTER)
	AudioServer.set_bus_volume_db(_master_idx, linear_to_db(_gain))
	_panners.clear()
	for i in MAX_VOICES:
		var bn := StringName(BUS_VOICE + str(i))
		var bi: int = AudioServer.get_bus_index(bn)
		if bi < 0:
			AudioServer.add_bus()
			bi = AudioServer.bus_count - 1
			AudioServer.set_bus_name(bi, bn)
			AudioServer.set_bus_send(bi, BUS_MASTER)
			AudioServer.add_bus_effect(bi, AudioEffectPanner.new())
		_panners.append(AudioServer.get_bus_effect(bi, 0) as AudioEffectPanner)


func _process(delta: float) -> void:
	# setTargetAtTime(target, now, 0.02): the master gain eases to its target (enable, mute)
	if _gain != _target:
		_gain += (_target - _gain) * (1.0 - exp(-delta / GAIN_TAU))
		if absf(_gain - _target) < 0.0005:
			_gain = _target
		_master_idx = AudioServer.get_bus_index(BUS_MASTER)
		if _master_idx >= 0:
			AudioServer.set_bus_volume_db(_master_idx, linear_to_db(maxf(_gain, 0.00001)))
			AudioServer.set_bus_mute(_master_idx, _gain <= 0.0)
	if not _later.is_empty():
		var now: int = Time.get_ticks_usec()
		var k: int = 0
		while k < _later.size():
			var e: Array = _later[k]
			if int(e[0]) <= now:
				_later.remove_at(k)
				_play(e[1], e[2])
			else:
				k += 1


func _on_finished(i: int) -> void:
	# src.onended: the voice leaves the list
	for k in voices.size():
		if int(voices[k]["i"]) == i:
			voices.remove_at(k)
			break
	if not _free.has(i):
		_free.append(i)


func _gem(now: float) -> void:
	if now - gem_t < GEM_WINDOW:
		gem_chain = mini(GEM_CAP, gem_chain + 1)
	else:
		gem_chain = 0
	gem_t = now
	_play("gem", {"pitch": pow(2.0, gem_chain / 12.0)})


## The positional part of A.play: Vector2(gain after distance, pan). Distance on the XZ plane, gain to 0 at 40 m,
## pan = the direction to the sound projected on the listener's right vector (cos yaw, -sin yaw), centred within 0.5 m.
static func spatial(gain: float, x: float, z: float, lx: float, lz: float, lyaw: float) -> Vector2:
	var dx: float = x - lx
	var dz: float = z - lz
	var d: float = sqrt(dx * dx + dz * dz)
	var g: float = gain * maxf(0.0, 1.0 - d / FALLOFF_M)
	var rx: float = cos(lyaw)
	var rz: float = -sin(lyaw)
	var pan: float = clampf((dx * rx + dz * rz) / d, -1.0, 1.0) if d > PAN_MIN_DIST else 0.0
	return Vector2(g, pan)


## Vector2(player volume as a linear gain, bus panner position) that reproduce Web Audio's equal-power StereoPanner
## for a mono source: L = gain * cos(a), R = gain * sin(a) with a = (pan + 1) / 2 * PI / 2.
static func pan_law(gain: float, pan: float) -> Vector2:
	var ang: float = (clampf(pan, -1.0, 1.0) + 1.0) * 0.25 * PI
	var sa: float = sin(ang)
	var ca: float = cos(ang)
	return Vector2(gain * (sa + ca) * 0.5, clampf((sa - ca) / (sa + ca), -1.0, 1.0))


## x and z of a position given as Vector3, Vector2 (x, z), Node3D, Dictionary or object with x / z.
static func _xz(pos: Variant) -> Variant:
	match typeof(pos):
		TYPE_VECTOR3:
			var v3: Vector3 = pos
			return Vector2(v3.x, v3.z)
		TYPE_VECTOR2:
			return pos
		TYPE_DICTIONARY:
			var d: Dictionary = pos
			if d.has("x") and d.has("z"):
				return Vector2(float(d["x"]), float(d["z"]))
			return null
		TYPE_OBJECT:
			if not is_instance_valid(pos):
				return null
			if pos is Node3D:
				var n3: Node3D = pos
				var gp: Vector3 = n3.global_position if n3.is_inside_tree() else n3.position
				return Vector2(gp.x, gp.z)
			var o: Object = pos
			var ox: Variant = o.get("x")
			var oz: Variant = o.get("z")
			if ox != null and oz != null:
				return Vector2(float(ox), float(oz))
			return null
	return null


## The listener as [x, z, yaw], or an empty array when there is none.
func _listener() -> Array:
	if _listener_set:
		return [_lx, _lz, _lyaw]
	if auto_listener and is_inside_tree():
		var cam: Camera3D = get_viewport().get_camera_3d()
		if cam != null:
			var gt: Transform3D = cam.global_transform
			return [gt.origin.x, gt.origin.z, gt.basis.get_euler(EULER_ORDER_YXZ).y]
	return []


func _play(sound: String, opts: Dictionary) -> void:
	if not loaded or not enabled:
		return
	if not _streams.has(sound):
		stats["unknown"] += 1
		if OS.is_debug_build() and not _warned.has(sound):
			_warned[sound] = true
			push_warning("Sfx: no sound named '%s'" % sound)
		return
	if not is_inside_tree():
		_pending.append([sound, opts])
		return
	var gain: float = 1.0
	var gv: Variant = opts.get("gain")
	if gv != null:
		gain = float(gv)
	var pitch: float = 1.0
	var pv: Variant = opts.get("pitch")
	if pv != null and float(pv) != 0.0:
		pitch = float(pv)
	var pan: float = 0.0
	var pos: Variant = opts.get("pos")
	if pos != null:
		var xz: Variant = _xz(pos)
		var lis: Array = _listener()
		if xz != null and not lis.is_empty():
			var p2: Vector2 = xz
			var sp: Vector2 = spatial(gain, p2.x, p2.y, float(lis[0]), float(lis[1]), float(lis[2]))
			gain = sp.x
			pan = sp.y
			if gain <= MIN_GAIN:
				stats["skipped_far"] += 1
				return
	# voice stealing: drop the quietest voice, the oldest of equals
	if voices.size() >= MAX_VOICES:
		var vi: int = 0
		for i in voices.size():
			var a: Dictionary = voices[i]
			var b: Dictionary = voices[vi]
			if float(a["g"]) < float(b["g"]) or (float(a["g"]) == float(b["g"]) and float(a["t"]) < float(b["t"])):
				vi = i
		var old: int = int(voices[vi]["i"])
		_players[old].stop()
		voices.remove_at(vi)
		if not _free.has(old):
			_free.append(old)
		stats["stolen"] += 1
	if _free.is_empty():
		return
	var idx: int = _free.pop_front()
	var pl: AudioStreamPlayer = _players[idx]
	# StereoPanner on a mono source is equal power: L = g cos(a), R = g sin(a), a = (pan + 1) / 2 * PI / 2.
	# A mono stream reaches the voice bus as (s, s); the bus panner at p gives L = s (1 - p), R = s (1 + p).
	# So p = (sin a - cos a) / (sin a + cos a) and a player volume of g (sin a + cos a) / 2 give exactly that.
	var law: Vector2 = pan_law(gain, pan)
	_panners[idx].pan = law.y
	pl.stream = _streams[sound]
	pl.pitch_scale = pitch
	pl.volume_db = linear_to_db(maxf(law.x, 0.00001))
	pl.play()
	voices.append({"i": idx, "g": gain, "t": Time.get_ticks_usec() / 1000000.0})
	stats["played"] += 1
