// hpbars.js: one instanced quad per health bar, billboarded and sized in screen pixels in the vertex shader; the
// fragment shader draws the frame, segments, chip and anti-aliased slanted ends from pixel coordinates.
// Instance data (MultiMesh): origin = iPos, basis x = iCol, COLOR = iVal (hp, chip, shield or -1, alpha),
// INSTANCE_CUSTOM = iMeta (width scale, segments, flash, ally).
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix, shadows_disabled, fog_disabled, skip_vertex_transform;
#include "res://shaders/ink_lib.gdshaderinc"
uniform float u_px = 500.0;
uniform float u_s = 1.0;
uniform float u_aa = 1.25;
varying vec2 v_p;
varying vec2 v_sz;
varying vec4 v_val;
varying vec4 v_meta;
varying vec3 v_col;

void vertex() {
	vec3 ipos = MODEL_MATRIX[3].xyz;
	v_col = MODEL_MATRIX[0].xyz;
	vec4 ival = COLOR;
	vec4 imeta = INSTANCE_CUSTOM;
	vec4 mv = VIEW_MATRIX * vec4(ipos, 1.0);
	float d = max(0.5, -mv.z);
	// width: 0.9 m in the world (scaled per type), clamped to a pixel range so far bars stay legible, near ones calm
	float w = clamp(1.0 * imeta.x * u_px / d, 64.0 * imeta.x * u_s, 132.0 * imeta.x * u_s);
	float h = (ival.z >= 0.0 ? 15.0 : 11.0) * u_s * mix(1.0, 1.18, step(1.25, imeta.x));
	w = floor(w + 0.5); h = floor(h + 0.5);
	v_sz = vec2(w, h); v_p = (VERTEX.xy + 0.5) * v_sz;
	v_val = ival; v_meta = imeta;
	mv.xy += (VERTEX.xy + vec2(0.0, 0.5)) * v_sz * (d / u_px) + vec2(0.0, 5.0 * u_s * d / u_px);   // anchor = bar bottom, 5 px clear
	mv.z += min(0.35, d * 0.1);   // a little toward the camera: never sinks into its own robot
	VERTEX = mv.xyz;
	POSITION = PROJECTION_MATRIX * mv;
}

// coverage of the slanted parallelogram [x0, x1] x [y0, y1] (ends lean like "/"), with a 1 px soft edge
float para(vec2 p, float x0, float x1, float y0, float y1, float sl) {
	float xs = p.x - (p.y - y0) * sl;
	float a = clamp((xs - x0) / u_aa + 0.5, 0.0, 1.0) * clamp((x1 - (y1 - y0) * sl - xs) / u_aa + 0.5, 0.0, 1.0);
	return a * clamp((p.y - y0) / u_aa + 0.5, 0.0, 1.0) * clamp((y1 - p.y) / u_aa + 0.5, 0.0, 1.0);
}

void fragment() {
	vec2 p = v_p; float W = v_sz.x, H = v_sz.y, sl = 0.75;
	float hp = v_val.x, chip = v_val.y, sh = v_val.z, A = v_val.w, flash = v_meta.z, segs = v_meta.y;
	// ink backing (comic outline) and a dark glass face
	float outer = para(p, 0.0, W, 0.0, H, sl);
	if (outer <= 0.0) discard;
	vec3 col = vec3(0.03, 0.025, 0.06); float al = 0.92;
	float face = para(p, 2.0, W - 2.0, 2.0, H - 2.0, sl);
	col = mix(col, vec3(0.10, 0.10, 0.16), face * 0.85);
	// type tab at the left end
	float tab = para(p, 2.0, 6.5, 2.0, H - 2.0, sl);
	col = mix(col, v_col, tab);
	// rows: health (bottom) and, with a shield, a thinner shield row on top
	float x0 = 8.0, x1 = W - 2.5;
	float hy1 = sh >= 0.0 ? H * 0.6 : H - 2.5;
	float hRow = para(p, x0, x1, 2.5, hy1, sl);
	float xs = p.x - (p.y - 2.5) * sl;
	float iw = (x1 - x0) - (hy1 - 2.5) * sl;
	float u = (xs - x0) / iw;
	// segment gaps (1 px)
	float segW = iw / segs;
	float gap = step(segW - 1.0, mod(xs - x0, segW)) * step(0.5, segs - 1.0) * step(xs - x0, iw - 2.0);
	float topHi = smoothstep(2.5, hy1, p.y);
	float ally = v_meta.w;   // rogue robots (Handy Helpers) fight for the player: teal bar
	vec3 hpCol = mix(mix(vec3(0.93, 0.20, 0.17), vec3(1.0, 0.45, 0.36), topHi), mix(vec3(0.07, 0.72, 0.66), vec3(0.36, 0.95, 0.88), topHi), ally);
	hpCol = mix(hpCol, vec3(1.0), flash * 0.75);
	vec3 chipCol = vec3(1.0, 0.93, 0.72);
	vec3 empty = vec3(0.11, 0.10, 0.16);
	vec3 fill = u < hp ? hpCol : (u < chip ? chipCol : empty);
	fill = mix(fill, fill * 0.35, gap);
	col = mix(col, fill, hRow);
	// shield row
	if (sh >= 0.0) {
		float sy0 = hy1 + 1.0, sy1 = H - 2.5;
		float sRow = para(p, x0 + (sy0 - 2.5) * sl, x1 + (sy0 - 2.5) * sl, sy0, sy1, sl);
		float su = (p.x - (p.y - sy0) * sl - x0 - (sy0 - 2.5) * sl) / iw;
		vec3 sc = su < sh ? mix(mix(vec3(0.27, 0.78, 1.0), vec3(0.92, 1.0, 0.98), ally), vec3(0.80, 0.96, 1.0), flash * 0.6) : vec3(0.12, 0.17, 0.26);
		col = mix(col, sc, sRow);
	}
	// hairline highlight along the top edge (glassy)
	float rim = para(p, 2.0, W - 2.0, H - 3.0, H - 2.0, sl);
	col = mix(col, col + vec3(0.18), rim * 0.6);
	ALBEDO = ink_out(col);
	ALPHA = outer * A * mix(al, 1.0, max(hRow, tab));
}
