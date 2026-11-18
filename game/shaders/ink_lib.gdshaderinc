// Shared helpers of the Inkbolt look port.
//
// Colour management. Inkbolt (three.js r128, outputEncoding = LinearEncoding, no tone mapping) does all of its maths
// on raw display values: a palette hex colour goes through the light maths and lands in the framebuffer as it is.
// Godot shades in linear light and encodes to sRGB at the end, so every shader of the port computes the Inkbolt
// display value first and hands Godot ink_to_linear(value); the engine's own linear -> sRGB step then puts exactly
// that value on screen. Values above 1.0 (emissive cells, glints: the bloom source) keep their headroom.
// Textures are sampled WITHOUT source_color for the same reason (three: texture.encoding = LinearEncoding).

vec3 ink_to_linear(vec3 c) {
	c = max(c, vec3(0.0));
	return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), c));
}

// u_display_out (InkLook.display_buffer): the camera's colour buffer holds Inkbolt display values instead of linear
// light, exactly as Inkbolt's own render target does. Multisample resolve and alpha / additive blending then happen
// on display values as in Inkbolt; InkPost converts to linear at the very end. Off by default (standard Godot).
uniform bool u_display_out = false;
vec3 ink_out(vec3 c) { return u_display_out ? max(c, vec3(0.0)) : ink_to_linear(c); }

vec3 ink_to_display(vec3 c) {
	c = max(c, vec3(0.0));
	return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(vec3(0.0031308), c));
}

// ---- ink outline (render.js VERT_PROJECT, surface.js INK_LOOK) ----
// A shell vertex carries its outline direction as NORMAL * UV2.x (tools/dequantize_glb.mjs); UV2.x == 0 on every
// other vertex. u_out_px is the outline width in Inkbolt CSS pixels: three.js feeds uOutK = px * 2 tan(fov / 2) / H.
uniform vec3 u_ink = vec3(0.08235, 0.07059, 0.10980);   // PAL.ink 0x15121C (display value)
uniform float u_out_base = 0.012;
uniform float u_out_px = 3.2;
uniform float u_out_px_scale = 1.0;                      // device pixels per CSS pixel
uniform float u_baked = 0.0;                             // shell thickness already modelled into the mesh (m)
uniform float u_out_max = 1000000.0;
uniform float u_hull_k = 1.0;
uniform vec2 u_ink_fade = vec2(45.0, 110.0);             // look materials: the shell fades out between these depths

float ink_out_k(float proj11, float viewport_h) {
	return u_out_px * u_out_px_scale * 2.0 / (abs(proj11) * viewport_h);
}
// classic: only ever adds to the baked shell
float ink_width_classic(float depth, float out_k) {
	return max(0.0, min(u_out_max, max(u_out_base, out_k * depth) * u_hull_k) - u_baked);
}
// tactical look: can pull the shell back toward the surface, fades with distance
float ink_width_look(float depth, float out_k) {
	return max(min(u_out_max, max(u_out_base, out_k * depth) * u_hull_k) * (1.0 - smoothstep(u_ink_fade.x, u_ink_fade.y, depth) * step(u_hull_k, 1.0)), 0.001) - u_baked;
}

// ---- fog (atmo.js FOG_FN; three's stock linear fog on ?look=classic) ----
uniform bool u_fog_on = false;
uniform bool u_fog_look = true;                          // true: atmo.js haze (near = haze length); false: three.js linear fog
uniform vec3 u_fog_color = vec3(1.0, 0.94510, 0.83922);
uniform float u_fog_near = 45.0;
uniform float u_fog_far = 120.0;

float ink_fog_amount(float depth, float world_y, float haze_len, float wall_far) {
	float wall = smoothstep(wall_far * 0.72, wall_far, depth);
	float thin = exp(-max(world_y - 2.0, 0.0) * 0.045);
	float haze = (1.0 - exp(-depth / max(haze_len, 1.0) * thin)) * 0.92;
	return max(wall, haze);
}
float ink_fog_factor(float depth, float world_y) {
	return u_fog_look ? ink_fog_amount(depth, world_y, u_fog_near, u_fog_far) : smoothstep(u_fog_near, u_fog_far, depth);
}

// ---- Undercover (render.js CLOAK_WORLD / CLOAK_ROBOT) ----
uniform float u_cloak = 0.0;

vec3 ink_cloak_world(vec3 c, float hull, vec2 frag_coord) {
	if (u_cloak > 0.0) {
		float lum = dot(c, vec3(0.299, 0.587, 0.114));
		vec3 g = vec3(pow(lum, 1.35) * 0.55);
		float hatch = step(0.5, fract((frag_coord.x - frag_coord.y) * 0.25)) * step(lum, 0.32) * 0.05;
		g = g - hatch;
		if (hull > 0.5) g = vec3(0.02);
		c = mix(c, g, u_cloak);
	}
	return c;
}
vec3 ink_cloak_robot(vec3 c, float hull) {
	if (u_cloak > 0.0) {
		if (hull > 0.5) c = mix(c, u_ink, u_cloak);
		else c = mix(c, c * 0.55 + vec3(0.85, 0.12, 0.10), u_cloak * 0.55);
	}
	return c;
}

// ---- noise (gunskins.js ibH / ibN, surface.js ibH2 / ibN2) ----
// Inkbolt's hash is fract(sin(dot(p, k)) * 43758.5453). Its value depends on the last bits of sin(): every GL / Vulkan
// / Metal driver gives a different lattice from the same formula (same statistics, other placement of camo blocks,
// molten veins, wood grain, grime, floor blotches). The Inkbolt reference pictures come from Chromium's software GL
// (ANGLE on SwiftShader), whose sin() is a 5th order polynomial after a range reduction, all in separate float32
// operations. ib_sin() below repeats exactly those operations (checked bit for bit on 65 536 arguments and on
// 884 736 lattice points: scripts/bench/look_hash_probe.js + look_hash_check.py), so the patterns of the port sit
// where the reference pictures have them, on every GPU.
// ib_x() is a barrier: it keeps each multiply and add a separate float32 operation (a driver must not fuse them into
// a multiply-add or reorder them: one changed last bit of the argument gives another lattice value).
// To use the GPU's own sin() instead (the picture then differs per machine, as Inkbolt in a browser does), define
// IB_NATIVE_SIN here.
// #define IB_NATIVE_SIN
float ib_x(float v) { return max(v, -1.0e30); }
#ifdef IB_NATIVE_SIN
float ib_sin(float x) { return sin(x); }
#else
float ib_sin(float x) {
	float x2 = ib_x(ib_x(x * -0.15915494) + 0.25);
	float z = ib_x(0.25 - abs(x2 - roundEven(x2)));
	float zz = ib_x(z * z);
	return ib_x(ib_x(ib_x(ib_x(ib_x(74.4388908503519 * zz) + -41.16936742016338) * zz) + 6.28230854637602) * z);
}
#endif
float ib_fract1(float v) { v = ib_x(v); return v - floor(v); }
float ib_h(vec3 p) { return ib_fract1(ib_sin(ib_x(ib_x(ib_x(p.x * 127.1) + ib_x(p.y * 311.7)) + ib_x(p.z * 74.7))) * 43758.5453); }
float ib_n(vec3 p) {
	vec3 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(ib_h(i), ib_h(i + vec3(1.0, 0.0, 0.0)), f.x), mix(ib_h(i + vec3(0.0, 1.0, 0.0)), ib_h(i + vec3(1.0, 1.0, 0.0)), f.x), f.y),
		mix(mix(ib_h(i + vec3(0.0, 0.0, 1.0)), ib_h(i + vec3(1.0, 0.0, 1.0)), f.x), mix(ib_h(i + vec3(0.0, 1.0, 1.0)), ib_h(i + vec3(1.0, 1.0, 1.0)), f.x), f.y), f.z);
}
float ib_h2(vec2 p) { return ib_fract1(ib_sin(ib_x(ib_x(p.x * 127.1) + ib_x(p.y * 311.7))) * 43758.5453); }
float ib_n2(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(ib_h2(i), ib_h2(i + vec2(1.0, 0.0)), f.x), mix(ib_h2(i + vec2(0.0, 1.0)), ib_h2(i + vec2(1.0, 1.0)), f.x), f.y);
}
