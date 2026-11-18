extends Node
## Headless audio tests. Run: tools/gd.sh run res://scenes/test/audio_tests.tscn
## 1) every sample: loads, format, length and peak against the Inkbolt recipe (audio.js / gear.js), not silent,
##    not clipped; printed as a table
## 2) every event plays without errors; every Inkbolt call site (tools/audio/inkbolt_call_sites.json) names a sound
##    that exists
## 3) the playback rules of IB.Audio.play: gain, pitch, distance, pan, the 24-voice cap and its stealing rule,
##    the gem chain, enable / mute, the bus chain

## name: [seconds in the recipe (len(s)), peak the recipe normalises to (norm(o, peak))], from the JS source
const RECIPE := {
	"pip": [0.22, 0.8], "buzz": [0.14, 0.7], "gun": [0.3, 0.85], "dry": [0.03, 0.4], "magOut": [0.12, 0.45], "magIn": [0.12, 0.55],
	"slide": [0.16, 0.5], "draw": [0.08, 0.25], "hit": [0.07, 0.45], "core": [0.1, 0.5], "crunch": [0.5, 0.8], "bite": [0.12, 0.6],
	"hurt": [0.25, 0.8], "hop": [0.18, 0.45], "clank": [0.05, 0.25], "windup": [0.32, 0.35], "gate": [1.4, 0.75], "gateShut": [0.8, 0.8],
	"gem": [0.06, 0.35], "pickup": [0.2, 0.5], "step": [0.05, 0.12], "land": [0.1, 0.3], "ui": [0.025, 0.3], "uiBack": [0.03, 0.3],
	"hatch": [0.7, 0.7], "shove": [0.18, 0.5], "servo": [0.5, 0.25], "bolt": [0.2, 0.55], "boltHit": [0.14, 0.5], "fuse": [0.62, 0.5],
	"boom": [1.0, 0.95], "spinup": [0.9, 0.45], "swish": [0.15, 0.35], "slash": [0.32, 0.6], "rocket": [0.55, 0.85], "missile": [0.3, 0.5],
	"lock": [0.12, 0.3], "rotor": [0.45, 0.35], "shieldHit": [0.18, 0.5], "shieldBreak": [0.5, 0.6], "shieldUp": [0.55, 0.32],
	"shieldFull": [0.35, 0.3], "shieldNova": [0.7, 0.7], "overcharge": [0.4, 0.32], "lootDrop": [0.6, 0.55], "loot": [0.5, 0.45],
	"zap": [0.09, 0.25], "sizzle": [0.16, 0.2],
}
const MIN_CHECKS := 420

var checks: int = 0
var fails: Array[String] = []


func _ok(what: String, cond: bool, info: String = "") -> void:
	checks += 1
	if not cond:
		fails.append(what + ("  (" + info + ")" if info != "" else ""))
		print("FAIL ", what, "  ", info)


func _near(what: String, got: float, want: float, tol: float = 0.0001) -> void:
	_ok(what, absf(got - want) <= tol, "got %.6f want %.6f" % [got, want])


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _ready() -> void:
	await _run()
	print("")
	if checks < MIN_CHECKS:
		fails.append("test run aborted early: %d checks, expected at least %d" % [checks, MIN_CHECKS])
	for f: String in fails:
		print("FAIL ", f)
	print("AUDIO TESTS: %d checks, %d failed: %s" % [checks, fails.size(), "FAILED" if not fails.is_empty() else "ALL PASS"])
	get_tree().quit(1 if not fails.is_empty() else 0)


func _run() -> void:
	_samples()
	# first use from a _ready on the first frame: the node is made now, joins the tree at the end of the frame,
	# and the sound asked for before that starts then
	Sfx.play("ui")
	var s: Sfx = Sfx.node()
	var was_outside: bool = not s.is_inside_tree()
	await _frames(3)
	s.auto_listener = false
	_ok("node is in the tree", s.is_inside_tree())
	_ok("is_ready", Sfx.is_ready())
	_ok("a sound asked for before the node joined the tree was played", int(s.stats["played"]) == 1, "outside at first: %s, played %d" % [was_outside, int(s.stats["played"])])
	Sfx.stop_all()
	# a second copy (say the script also added as an autoload later) removes itself
	var dup := Sfx.new()
	add_child(dup)
	await _frames(2)
	_ok("a second Sfx node frees itself; the first stays in charge", not is_instance_valid(dup) and Sfx.node() == s)
	_buses()
	await _every_event(s)
	_call_sites()
	_spatial(s)
	_gain_pitch(s)
	_voices(s)
	_gem(s)
	_fire(s)
	await _enable(s)
	await _release(s)


# ---------------------------------------------------------------- 1) the samples
func _samples() -> void:
	_ok("48 sound names", Sfx.NAMES.size() == 48 and RECIPE.size() == 48, "%d names" % Sfx.NAMES.size())
	var manifest: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/audio/manifest.json"))
	var man: Dictionary = manifest["sounds"]
	_ok("manifest lists 48 sounds at 44.1 kHz", man.size() == 48 and int(manifest["sample_rate"]) == 44100)
	print("%-12s %7s %8s %8s %8s %8s %8s %6s %5s  %s" % ["sound", "samples", "seconds", "recipe s", "peak", "recipe", "rms", "rms dB", "clip", "format"])
	var total: int = 0
	for n: String in Sfx.NAMES:
		var st: AudioStreamWAV = load(Sfx.DIR + n + ".wav") as AudioStreamWAV
		_ok(n + ": loads as AudioStreamWAV", st != null)
		if st == null:
			continue
		var data: PackedByteArray = st.data
		var count: int = data.size() / 2
		total += count
		var peak: int = 0
		var sq: float = 0.0
		var clip: int = 0
		for i in count:
			var v: int = data.decode_s16(i * 2)
			var a: int = absi(v)
			peak = maxi(peak, a)
			if a >= 32767:
				clip += 1
			sq += float(v) * float(v)
		var pk: float = peak / 32767.0
		var rms: float = sqrt(sq / maxf(1.0, count)) / 32767.0
		var want_s: float = float(RECIPE[n][0])
		var want_pk: float = float(RECIPE[n][1])
		var fmt: String = "16-bit %s %d Hz%s" % ["stereo" if st.stereo else "mono", st.mix_rate, "" if st.loop_mode == AudioStreamWAV.LOOP_DISABLED else " LOOP"]
		print("%-12s %7d %8.4f %8.3f %8.4f %8.2f %8.4f %6.1f %5d  %s" % [n, count, count / 44100.0, want_s, pk, want_pk, rms, linear_to_db(rms), clip, fmt])
		_ok(n + ": 16-bit PCM, mono, 44100 Hz, no loop", st.format == AudioStreamWAV.FORMAT_16_BITS and not st.stereo and st.mix_rate == 44100 and st.loop_mode == AudioStreamWAV.LOOP_DISABLED, fmt)
		_ok(n + ": length = floor(recipe seconds * 44100)", absi(count - int(floor(want_s * 44100.0 + 0.000001))) <= 1, "%d samples" % count)
		_ok(n + ": length = manifest", man.has(n) and count == int(man[n]["samples"]))
		_ok(n + ": peak = the recipe's norm() level", absf(pk - want_pk) < 0.0005, "%.5f vs %.2f" % [pk, want_pk])
		_ok(n + ": not silent, not clipped", rms > 0.01 and clip == 0, "rms %.4f clip %d" % [rms, clip])
	print("total %d samples = %.2f s of audio, %d bytes of PCM" % [total, total / 44100.0, total * 2])


# ---------------------------------------------------------------- the bus chain
func _buses() -> void:
	var ci: int = AudioServer.get_bus_index(Sfx.BUS_COMP)
	var mi: int = AudioServer.get_bus_index(Sfx.BUS_MASTER)
	_ok("compressor bus exists and sends to Master", ci > 0 and AudioServer.get_bus_send(ci) == &"Master")
	_ok("master-gain bus exists and sends to the compressor bus", mi > 0 and AudioServer.get_bus_send(mi) == Sfx.BUS_COMP)
	_near("master gain 0.8", db_to_linear(AudioServer.get_bus_volume_db(mi)), 0.8, 0.0005)
	var comp: AudioEffectCompressor = AudioServer.get_bus_effect(ci, 0) as AudioEffectCompressor
	_ok("compressor on the compressor bus", comp != null and AudioServer.get_bus_effect_count(ci) == 1)
	if comp != null:
		_ok("compressor settings are the constants", is_equal_approx(comp.threshold, Sfx.COMP_THRESHOLD_DB) and is_equal_approx(comp.ratio, Sfx.COMP_RATIO)
			and is_equal_approx(comp.gain, Sfx.COMP_MAKEUP_DB) and is_equal_approx(comp.release_ms, Sfx.COMP_RELEASE_MS) and is_equal_approx(comp.attack_us, Sfx.COMP_ATTACK_US))
	var voice_ok: int = 0
	for i in Sfx.MAX_VOICES:
		var bi: int = AudioServer.get_bus_index(Sfx.BUS_VOICE + str(i))
		if bi > 0 and AudioServer.get_bus_send(bi) == Sfx.BUS_MASTER and AudioServer.get_bus_effect(bi, 0) is AudioEffectPanner:
			voice_ok += 1
	_ok("24 voice buses with a panner, sending to the master-gain bus", voice_ok == 24, "%d" % voice_ok)


# ---------------------------------------------------------------- 2) every event plays
func _every_event(s: Sfx) -> void:
	var played0: int = int(s.stats["played"])
	for n: String in Sfx.NAMES:
		Sfx.stop_all()
		Sfx.play(n)
		var ok: bool = s.voices.size() == 1
		if ok:
			var pl: AudioStreamPlayer = s._players[int(s.voices[0]["i"])]
			ok = pl.playing and pl.stream == s._streams[n] and is_equal_approx(pl.pitch_scale, 1.0)
		_ok("play('%s') starts one voice with that sample" % n, ok)
		await get_tree().process_frame
	_ok("48 events played", int(s.stats["played"]) - played0 == 48, "%d" % (int(s.stats["played"]) - played0))
	Sfx.stop_all()
	var unknown0: int = int(s.stats["unknown"])
	Sfx.play("no_such_sound")
	_ok("an unknown name plays nothing and raises nothing", s.voices.is_empty() and int(s.stats["unknown"]) == unknown0 + 1)


func _call_sites() -> void:
	var path: String = ProjectSettings.globalize_path("res://").path_join("../tools/audio/inkbolt_call_sites.json")
	if not FileAccess.file_exists(path):
		_ok("tools/audio/inkbolt_call_sites.json found", false, path)
		return
	var doc: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var sites: Array = doc["sites"]
	_ok("call-site table has at least 135 rows", sites.size() >= 135, "%d" % sites.size())
	var used: Dictionary = {}
	var bad: Array[String] = []
	var plays: int = 0
	for site: Dictionary in sites:
		var evs: Array = site["events"]
		for e: String in evs:
			plays += 1
			used[e] = true
			if not Sfx.NAMES.has(e):
				bad.append("%s:%d %s" % [site["file"], int(site["line"]), e])
	_ok("every sound named at an Inkbolt call site exists", bad.is_empty(), ", ".join(bad))
	var unused: Array[String] = []
	for n: String in Sfx.NAMES:
		if not used.has(n):
			unused.append(n)
	# 'gem' is only played through A.gem; 'windup' is synthesised by Inkbolt but never played
	_ok("only 'gem' and 'windup' are never named in a play call", unused == (["windup", "gem"] as Array[String]), ", ".join(unused))
	print("call sites: %d rows, %d sound references, %d distinct sounds" % [sites.size(), plays, used.size()])


# ---------------------------------------------------------------- 3) the playback rules
func _spatial(s: Sfx) -> void:
	# Sfx.spatial(gain, x, z, listener x, z, yaw) -> (gain, pan); expected values from audio.js A.play by hand
	var v: Vector2 = Sfx.spatial(1.0, 10.0, 0.0, 0.0, 0.0, 0.0)
	_near("10 m to the right: gain 0.75", v.x, 0.75)
	_near("10 m to the right: pan +1", v.y, 1.0)
	v = Sfx.spatial(1.0, -10.0, 0.0, 0.0, 0.0, 0.0)
	_near("10 m to the left: pan -1", v.y, -1.0)
	v = Sfx.spatial(1.0, 0.0, -10.0, 0.0, 0.0, 0.0)
	_near("10 m ahead (-z at yaw 0): pan 0", v.y, 0.0)
	v = Sfx.spatial(0.8, 3.0, -4.0, 0.0, 0.0, 0.0)
	_near("5 m away: gain 0.8 * (1 - 5/40)", v.x, 0.7)
	_near("3 right 4 ahead: pan 0.6", v.y, 0.6)
	v = Sfx.spatial(1.0, 0.0, -10.0, 0.0, 0.0, PI / 2.0)
	_near("yaw +90 deg (facing -x): a sound at -z is hard right", v.y, 1.0)
	v = Sfx.spatial(1.0, 0.3, 0.0, 0.0, 0.0, 0.0)
	_near("closer than 0.5 m: centred", v.y, 0.0)
	v = Sfx.spatial(1.0, 40.0, 0.0, 0.0, 0.0, 0.0)
	_near("40 m: gain 0", v.x, 0.0)
	v = Sfx.spatial(1.0, 7.0, 1.0, 5.0, 1.0, 0.0)
	_near("listener offset: 2 m away gain 0.95", v.x, 0.95)
	# equal-power law through player volume + bus panner: L = g cos(a), R = g sin(a)
	for pan: float in [-1.0, -0.6, -0.25, 0.0, 0.25, 0.6, 1.0]:
		var law: Vector2 = Sfx.pan_law(0.9, pan)
		var a: float = (pan + 1.0) * 0.25 * PI
		_near("pan %.2f: left = g cos(a)" % pan, law.x * (1.0 - law.y), 0.9 * cos(a), 0.00001)
		_near("pan %.2f: right = g sin(a)" % pan, law.x * (1.0 + law.y), 0.9 * sin(a), 0.00001)
	# through play(): position forms, the far cut-off, no listener
	Sfx.stop_all()
	Sfx.set_listener(0.0, 0.0, 0.0)
	var far0: int = int(s.stats["skipped_far"])
	Sfx.play("gun", {"pos": Vector3(39.7, 5.0, 0.0)})
	_ok("gain <= 0.01 after distance: not played", s.voices.is_empty() and int(s.stats["skipped_far"]) == far0 + 1)
	Sfx.play("gun", {"pos": Vector3(10.0, 2.0, 0.0)})
	_ok("Vector3 position: voice gain 0.75 (y ignored)", s.voices.size() == 1 and is_equal_approx(float(s.voices[0]["g"]), 0.75))
	if s.voices.size() == 1:
		var idx: int = int(s.voices[0]["i"])
		_near("hard right: bus panner at +1", s._panners[idx].pan, 1.0)
		_near("hard right: player volume g / 2", db_to_linear(s._players[idx].volume_db), 0.375, 0.0001)
	Sfx.stop_all()
	Sfx.play("gun", {"pos": Vector2(0.0, -20.0)})
	_ok("Vector2 (x, z) position: gain 0.5, centre", s.voices.size() == 1 and is_equal_approx(float(s.voices[0]["g"]), 0.5))
	if s.voices.size() == 1:
		_near("centre: player volume g * 0.7071", db_to_linear(s._players[int(s.voices[0]["i"])].volume_db), 0.5 * sqrt(0.5), 0.0001)
		_near("centre: bus panner 0", s._panners[int(s.voices[0]["i"])].pan, 0.0)
	Sfx.stop_all()
	Sfx.play("gun", {"pos": {"x": -4.0, "z": 0.0}, "gain": 0.5})
	_ok("Dictionary {x, z} position: gain 0.5 * 0.9", s.voices.size() == 1 and is_equal_approx(float(s.voices[0]["g"]), 0.45))
	Sfx.stop_all()
	var n3 := Node3D.new()
	add_child(n3)
	n3.global_position = Vector3(0.0, 0.0, 8.0)
	Sfx.play("gun", {"pos": n3})
	_ok("Node3D position: gain 0.8", s.voices.size() == 1 and is_equal_approx(float(s.voices[0]["g"]), 0.8))
	n3.queue_free()
	Sfx.stop_all()
	Sfx.clear_listener()
	Sfx.play("gun", {"pos": Vector3(30.0, 0.0, 0.0)})
	_ok("no listener: a positional sound plays centred at full gain", s.voices.size() == 1 and is_equal_approx(float(s.voices[0]["g"]), 1.0))
	Sfx.stop_all()
	# fallback when nobody called set_listener: the viewport's current Camera3D
	var cam := Camera3D.new()
	add_child(cam)
	cam.global_position = Vector3(2.0, 1.6, 0.0)
	cam.rotation = Vector3(-0.3, PI / 2.0, 0.0)
	cam.make_current()
	s.auto_listener = true
	Sfx.play("gun", {"pos": Vector3(2.0, 0.0, -10.0)})
	_ok("auto listener: camera position and yaw (10 m away, hard right)", s.voices.size() == 1 and is_equal_approx(float(s.voices[0]["g"]), 0.75)
		and absf(s._panners[int(s.voices[0]["i"])].pan - 1.0) < 0.0001)
	s.auto_listener = false
	cam.queue_free()
	Sfx.stop_all()
	Sfx.set_listener(0.0, 0.0, 0.0)


func _gain_pitch(s: Sfx) -> void:
	Sfx.stop_all()
	Sfx.play("shove", {"pitch": 0.65, "gain": 1.2})
	var pl: AudioStreamPlayer = s._players[int(s.voices[0]["i"])]
	_near("pitch 0.65 is the playback rate", pl.pitch_scale, 0.65)
	_near("gain 1.2, centred: player volume 1.2 * 0.7071", db_to_linear(pl.volume_db), 1.2 * sqrt(0.5), 0.0002)
	Sfx.stop_all()
	Sfx.play("ui", {"pitch": 0.0})
	_near("pitch 0 means 1 (opts.pitch || 1)", s._players[int(s.voices[0]["i"])].pitch_scale, 1.0)
	Sfx.stop_all()
	Sfx.at("boom", Vector3(0.0, 0.0, -4.0), 0.55, 1.4)
	_ok("Sfx.at(name, pos, gain, pitch)", s.voices.size() == 1 and is_equal_approx(float(s.voices[0]["g"]), 0.55 * 0.9) and is_equal_approx(s._players[int(s.voices[0]["i"])].pitch_scale, 1.4))
	Sfx.stop_all()


func _voices(s: Sfx) -> void:
	Sfx.stop_all()
	var stolen0: int = int(s.stats["stolen"])
	for i in 24:
		Sfx.play("servo", {"gain": 0.2 + 0.02 * ((i * 5) % 24)})   # 24 different gains, the quietest (0.2) is voice 0
	_ok("24 voices sounding", s.voices.size() == 24 and int(s.stats["stolen"]) == stolen0)
	Sfx.play("servo", {"gain": 0.9})
	var gains: Array[float] = []
	for v: Dictionary in s.voices:
		gains.append(float(v["g"]))
	_ok("25th sound: still 24 voices, one stolen", s.voices.size() == 24 and int(s.stats["stolen"]) == stolen0 + 1)
	_ok("the quietest voice (0.2) was the one stolen", not gains.has(0.2) and gains.has(0.9) and gains.has(0.22))
	var playing: int = 0
	for pl: AudioStreamPlayer in s._players:
		if pl.playing:
			playing += 1
	_ok("exactly 24 players playing", playing == 24, "%d" % playing)
	# equal gains: the oldest goes
	Sfx.stop_all()
	for i in 24:
		Sfx.play("servo", {"gain": 0.5})
	var first: int = int(s.voices[0]["i"])
	var second: int = int(s.voices[1]["i"])
	Sfx.play("ui", {"gain": 0.5})
	_ok("equal gains: the oldest voice is stolen", int(s.voices[0]["i"]) == second and int(s.voices[23]["i"]) == first)
	for i in 10:
		Sfx.play("ui")
	_ok("35 sounds in one frame: 24 voices", s.voices.size() == 24 and Sfx.voice_count() == 24)
	Sfx.stop_all()
	_ok("stop_all", s.voices.is_empty() and s._free.size() == 24)


func _gem(s: Sfx) -> void:
	Sfx.stop_all()
	s.gem_t = -100.0
	s.gem_chain = 0
	var want: Array[int] = [0, 1, 2, 3, 4, 5, 6, 6, 6]
	var ok: bool = true
	for k in want.size():
		Sfx.gem(50.0 + k * 0.3)
		var pl: AudioStreamPlayer = s._players[int(s.voices[s.voices.size() - 1]["i"])]
		if not is_equal_approx(pl.pitch_scale, pow(2.0, want[k] / 12.0)) or pl.stream != s._streams["gem"]:
			ok = false
	_ok("gem chain: +1 semitone per gem within 0.5 s, capped at +6", ok and s.gem_chain == 6)
	Sfx.gem(50.0 + 8 * 0.3 + 0.5)
	_ok("gem chain resets after 0.5 s", s.gem_chain == 0 and is_equal_approx(s._players[int(s.voices[s.voices.size() - 1]["i"])].pitch_scale, 1.0))
	Sfx.gem()
	_ok("gem() without a time uses the clock", s.voices.size() == 11)
	Sfx.stop_all()


func _fire(s: Sfx) -> void:
	_ok("FIRE_SND has the 18 entries of weapons.js", Sfx.FIRE_SND.size() == 18)
	var cases: Array = [["pistol", "pistol", "pip", 1.0], ["twintap", "pistol", "pip", 1.12], ["hornet", "smg", "buzz", 0.9], ["sniper", "sniper", "gun", 0.62],
		["railspike", "sniper", "gun", 1.3], ["murmur", "launcher", "rocket", 0.82], ["unknown_gun", "unknown_class", "gun", 1.0], ["newgun", "shotgun", "gun", 0.66]]
	for c: Array in cases:
		Sfx.stop_all()
		Sfx.fire(str(c[0]), str(c[1]))
		var ok: bool = s.voices.size() == 1
		if ok:
			var pl: AudioStreamPlayer = s._players[int(s.voices[0]["i"])]
			var base: float = float(c[3])
			ok = pl.stream == s._streams[str(c[2])] and pl.pitch_scale >= base * 0.96 - 0.0001 and pl.pitch_scale <= base * 1.04 + 0.0001
		_ok("fire('%s', '%s') -> '%s' at %.2f +/- 4 %%" % [c[0], c[1], c[2], float(c[3])], ok)
	Sfx.stop_all()
	Sfx.fire("shotgun", "shotgun", {"pitch": 0.945, "gain": 1.16, "ring": 0.22})
	var ok2: bool = s.voices.size() == 2
	if ok2:
		var p0: AudioStreamPlayer = s._players[int(s.voices[0]["i"])]
		var p1: AudioStreamPlayer = s._players[int(s.voices[1]["i"])]
		ok2 = p0.stream == s._streams["gun"] and is_equal_approx(float(s.voices[0]["g"]), 1.16) and absf(p0.pitch_scale / (0.66 * 0.945) - 1.0) <= 0.0401
		ok2 = ok2 and p1.stream == s._streams["pip"] and is_equal_approx(float(s.voices[1]["g"]), 0.22) and p1.pitch_scale >= 1.9 and p1.pitch_scale <= 2.0
	_ok("Legendary feel: deeper, louder, with the 'pip' ring at 1.9-2.0", ok2)
	Sfx.stop_all()


func _enable(s: Sfx) -> void:
	var mi: int = AudioServer.get_bus_index(Sfx.BUS_MASTER)
	Sfx.set_enabled(false)
	Sfx.play("gun")
	_ok("disabled: play() does nothing", s.voices.is_empty() and not Sfx.is_enabled())
	await get_tree().create_timer(0.3, true, false, true).timeout
	_ok("disabled: the master gain has faded out", AudioServer.is_bus_mute(mi) or db_to_linear(AudioServer.get_bus_volume_db(mi)) < 0.001)
	Sfx.set_enabled(true)
	await get_tree().create_timer(0.3, true, false, true).timeout
	_near("enabled again: master gain back at 0.8", db_to_linear(AudioServer.get_bus_volume_db(mi)), 0.8, 0.002)
	_ok("enabled again: bus not muted", not AudioServer.is_bus_mute(mi))
	Sfx.mute(true)
	await get_tree().create_timer(0.3, true, false, true).timeout
	_ok("mute(true): master gain 0", AudioServer.is_bus_mute(mi) or db_to_linear(AudioServer.get_bus_volume_db(mi)) < 0.001)
	Sfx.mute(false)
	await get_tree().create_timer(0.3, true, false, true).timeout
	_near("mute(false): master gain 0.8", db_to_linear(AudioServer.get_bus_volume_db(mi)), 0.8, 0.002)


func _release(s: Sfx) -> void:
	Sfx.stop_all()
	Sfx.play("ui")
	Sfx.play("dry")
	Sfx.play_later(0.15, "hit")
	_ok("two short sounds playing, one queued", s.voices.size() == 2)
	var saw_three: bool = false
	var t0: int = Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 2500:
		await get_tree().process_frame
		if int(s.stats["played"]) > 0 and s._later.is_empty():
			saw_three = true
		if saw_three and s.voices.is_empty():
			break
	_ok("play_later fired", saw_three)
	_ok("finished sounds leave the voice list", s.voices.is_empty() and s._free.size() == 24, "%d voices left" % s.voices.size())
