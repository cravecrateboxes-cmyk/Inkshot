extends Node
## Mixer check bench. Plays a timed scenario through Sfx and records what reaches the Master bus, so the result can
## be compared with the same scenario rendered by Inkbolt's own code in Chromium
## (tools/audio/render_inkbolt_sfx.js scenario ...; tools/audio/compare_mix.py does the comparison).
## Run: tools/gd.sh run res://scenes/test/audio_mix_capture.tscn -- --scenario=<abs scenario.json> --out=<abs out.wav>
##        [--comp=threshold,ratio,attack_us,release_ms,gain_db,mix]   try other compressor settings
##        [--nocomp]                                                 take the compressor out (reference: ratio 1)
## Writes <out.wav> (32-bit float stereo at the mix rate) and <out.wav>.json (the capture position of every event).
## scenario.json: {"length": seconds, "listener": {"x","z","yaw"} or null, "events": [{"t", "name", "opts"} | {"t", "gem"}]}

var cap: AudioEffectCapture
var frames: PackedVector2Array = PackedVector2Array()
var events: Array = []
var marks: Array = []
var length_s: float = 1.0
var out_path: String = ""
var rate: float = 44100.0
var next_ev: int = 0
var done: bool = false
var ticks: int = 0


func _arg(key: String) -> String:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--" + key + "="):
			return a.substr(key.length() + 3)
		if a == "--" + key:
			return "1"
	return ""


func _ready() -> void:
	var sc_path: String = _arg("scenario")
	out_path = _arg("out")
	if sc_path == "" or out_path == "":
		print("usage: -- --scenario=<file.json> --out=<file.wav>")
		get_tree().quit(2)
		return
	var sc: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(sc_path))
	length_s = float(sc["length"])
	events = sc["events"]
	events.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["t"]) < float(b["t"]))
	rate = AudioServer.get_mix_rate()
	Sfx.init()
	var s: Sfx = Sfx.node()
	s.auto_listener = false
	var lis: Variant = sc.get("listener")
	if lis != null:
		var ld: Dictionary = lis
		Sfx.set_listener(float(ld["x"]), float(ld["z"]), float(ld["yaw"]))
	var ci: int = AudioServer.get_bus_index(Sfx.BUS_COMP)
	var comp: AudioEffectCompressor = AudioServer.get_bus_effect(ci, 0) as AudioEffectCompressor
	var cs: String = _arg("comp")
	if cs != "":
		var p: PackedStringArray = cs.split(",")
		comp.threshold = float(p[0])
		comp.ratio = float(p[1])
		comp.attack_us = float(p[2])
		comp.release_ms = float(p[3])
		comp.gain = float(p[4])
		comp.mix = float(p[5])
	if _arg("nocomp") != "":
		AudioServer.set_bus_effect_enabled(ci, 0, false)
	cap = AudioEffectCapture.new()
	cap.buffer_length = 2.0
	AudioServer.add_bus_effect(0, cap)
	print("capture: mix rate %d, %d events, %.2f s, compressor %s" % [int(rate), events.size(), length_s,
		"off" if _arg("nocomp") != "" else "%.2f dB ratio %.2f attack %d us release %d ms gain %.2f dB mix %.2f" % [comp.threshold, comp.ratio, int(comp.attack_us), int(comp.release_ms), comp.gain, comp.mix]])


func _process(_dt: float) -> void:
	if done or cap == null:
		return
	ticks += 1
	var n: int = cap.get_frames_available()
	if n > 0:
		frames.append_array(cap.get_buffer(n))
	var t: float = frames.size() / rate
	while next_ev < events.size() and float(events[next_ev]["t"]) <= t:
		var e: Dictionary = events[next_ev]
		next_ev += 1
		if e.has("gem"):
			Sfx.gem(float(e["gem"]))
		else:
			var opts: Dictionary = e.get("opts", {})
			Sfx.play(str(e["name"]), opts)
		marks.append({"t": e["t"], "frame": frames.size()})
	if t >= length_s:
		done = true
		_save()
		get_tree().quit(0)


func _save() -> void:
	var n: int = frames.size()
	var data := PackedByteArray()
	data.resize(n * 8)
	for i in n:
		data.encode_float(i * 8, frames[i].x)
		data.encode_float(i * 8 + 4, frames[i].y)
	var f: FileAccess = FileAccess.open(out_path, FileAccess.WRITE)
	f.store_buffer("RIFF".to_ascii_buffer())
	f.store_32(36 + data.size())
	f.store_buffer("WAVEfmt ".to_ascii_buffer())
	f.store_32(16)
	f.store_16(3)
	f.store_16(2)
	f.store_32(int(rate))
	f.store_32(int(rate) * 8)
	f.store_16(8)
	f.store_16(32)
	f.store_buffer("data".to_ascii_buffer())
	f.store_32(data.size())
	f.store_buffer(data)
	f.close()
	var j: FileAccess = FileAccess.open(out_path + ".json", FileAccess.WRITE)
	j.store_string(JSON.stringify({"rate": rate, "frames": n, "marks": marks, "stats": Sfx.node().stats}))
	j.close()
	print("capture: wrote %d frames to %s (played %d, stolen %d, %d process ticks)" % [n, out_path, Sfx.node().stats["played"], Sfx.node().stats["stolen"], ticks])
