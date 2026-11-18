// Farmlands ground: game/shaders/world/zone_surface.gdshaderinc (surface.js + the sun shadow map of shadows.js)
// with additions for an open painted heightfield, each marked "FARM:"; everything else is kept line for line.
//   FARM_GROUND   per-corner weights of four surface classes in CUSTOM0 (r grass: the moor floor class 0 of the
//                 windfarm look, g soil 6, b rock 8, a concrete 1). Per pixel the two strongest classes are blended through an organic threshold on
//                 the macro noise: their detail layers (surface.js DETAIL: albedo, gloss, normal) cross-fade, and
//                 the class that wins the pixel gives roughness, gloss and the vegetation light wrap. Albedo is the
//                 vertex colour (display value), as Inkbolt's code-built ground.
//   FARM_WATER    the stream's surface: class 14 (water) on the vertex colour, a slow drift of the detail normal,
//                 a light band and an ink line where the water meets the bank (water depth from the depth buffer)
//   FARM_SWAY     crops: the plant bends in the wind (offset growing with the square of the height)
//   FARM_CARD     crop blades drawn as single cards seen from both sides: UV2.y runs -1 .. 1 across each blade
//                 (0 on its spine) and the blade's edges are inked from it (an ink line without a shell), the
//                 line thinning out between 8 and 30 m
//   FARM_FADE     small things (grass, crops, clutter): an ordered-dither fade between u_fade.x and u_fade.y metres
//                 so they thin out instead of popping where their draw range ends
// Map surfaces of the tactical look WITH Inkbolt's own sun shadow map (shadows.js + three.js r128 PCFSoftShadowMap).
// This file is game/shaders/ink_surface.gdshaderinc (the port of surface.js, owned by the look stage) with three
// additions, each marked "ZONE:" below; everything else is kept line for line so the two can be merged back:
//   1. the shadow map uniforms and three's getShadow() (zone_shadow.gdshaderinc), fed by ZoneShadows
//   2. fragment() passes that shadow term into ib_fragment() (the original passes 1.0)
//   3. decals: a small pull toward the camera in place of three's polygonOffset(-2, -4)
// Surface light model of the tactical look. Port of Inkbolt src/game/surface.js (PARS, DETAIL_PARS, LIGHT, FOG) on
// top of render.js toonMaterial, plus the robot / trooper patches of ai.js and trooperrig.js (INK_ACTOR).
// Variants (the including file sets the defines and the render modes):
//   INK_WORLD   map kits, code-built floors and walls        (surface.js kind 'world')
//   INK_ACTOR   robots, troopers, drops, launchers, pickups  (kind 'actor': cool rim, per-instance flash / tint)
//   INK_DECAL   dress.js decals                              (kind 'decal': tint in the vertex colour, alpha blended)
//   INK_DETAIL n  world only: the tiling detail texture array, 2 = three projections, 1 = the dominant one
//   INK_LIT     the sun shadow comes from Godot's DirectionalLight3D: the whole colour is written in light()
// Light maths runs in linear light on pow(albedo, 2.2) and is written back as Inkbolt display values with headroom
// above 1.0 (emissive cells, glints). See ink_lib.gdshaderinc for how display values reach the screen.
#include "res://shaders/ink_lib.gdshaderinc"
#include "res://shaders/world/zone_shadow.gdshaderinc"   // ZONE: 1

#ifdef INK_DECAL
uniform sampler2D u_map : filter_linear_mipmap_anisotropic, repeat_disable, hint_default_white;
#else
uniform sampler2D u_map : filter_nearest, repeat_enable, hint_default_white;
#endif
uniform bool u_has_map = true;
uniform bool u_vertex_colors = true;
uniform vec3 u_color = vec3(1.0);
uniform vec3 u_emissive = vec3(0.0);
// 8 x 8 surface texture of the family: R gloss, G metal, B class / 15, A 1 on emissive cells (surface.js texFor);
// materials without a palette use the flat vector
uniform sampler2D u_surf : filter_nearest, repeat_enable;
uniform vec4 u_surf_flat = vec4(0.14, 0.0, 0.0666667, 0.0);

// IB.Look.U (defaults: data/looks.js LOOKS.defaults)
uniform vec3 u_sun_dir_w = vec3(0.42, 0.82, 0.38);
uniform vec3 u_sun_color = vec3(1.0);
uniform float u_sun_i = 1.5;
uniform vec3 u_amb_sky = vec3(0.55, 0.66, 0.85);
uniform vec3 u_amb_ground = vec3(0.34, 0.30, 0.27);
uniform float u_amb_i = 0.40;
uniform float u_amb_floor = 0.03;
uniform float u_indoor_amb = 0.20;
uniform float u_alb_sat = 0.96;
uniform float u_alb_gain = 0.90;
uniform float u_alb_ceil = 0.80;
uniform float u_indoor = 0.0;
uniform float u_em_boost = 1.8;
uniform vec3 u_sun_fog = vec3(1.0, 0.86, 0.66);
// light volume: a 2D atlas of Y slices (lightgrid.js)
uniform sampler2D u_grid : filter_linear, repeat_disable;
uniform vec4 u_grid_o = vec4(0.0, 0.0, 1.0, 1.0);
uniform vec4 u_grid_y = vec4(0.9, 2.6, 1.0, 0.01);
uniform float u_grid_i = 0.0;
uniform float u_grid_on = 0.0;
// flash lights (look.js Look.flash): xyz + radius, rgb + intensity
uniform vec4 u_flash_p[4];
uniform vec4 u_flash_c[4];
uniform float u_wet = 0.0;
uniform float u_caustic = 0.0;
uniform float u_time = 0.0;
uniform float u_water_body = 0.16;
uniform float u_water_flat = 0.0;
uniform vec3 u_water_refl = vec3(1.0);
uniform vec3 u_water_col = vec3(0.5);
// tiers without the post pass grade in the material (surface.js IB_GRADE_IN_MATERIAL)
uniform bool u_grade_in_material = false;
uniform float u_g_expo = 1.0;
uniform float u_g_sat = 1.0;
uniform float u_g_con = 0.0;
uniform vec3 u_g_lo = vec3(1.0);
uniform vec3 u_g_hi = vec3(1.0);

#ifdef INK_DETAIL
uniform sampler2DArray u_detail : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float u_detail_on = 0.0;
// per class: layer (-1 none), tile size m, normal strength, albedo amount
const vec4 IB_CD[16] = {
	vec4(13.0, 1.5, 0.35, 0.6), vec4(1.0, 2.4, 0.6, 0.6), vec4(2.0, 1.0, 0.5, 0.7), vec4(3.0, 1.5, 0.5, 0.8),
	vec4(4.0, 1.2, 0.7, 0.9), vec4(5.0, 0.5, 0.6, 0.8), vec4(6.0, 2.0, 0.7, 0.75), vec4(7.0, 0.8, 0.6, 0.9),
	vec4(8.0, 3.0, 0.9, 1.0), vec4(9.0, 1.25, 0.8, 1.0), vec4(10.0, 0.6, 0.6, 0.9), vec4(-1.0, 1.0, 0.0, 0.0),
	vec4(11.0, 2.0, 0.6, 0.75), vec4(12.0, 2.5, 0.5, 0.6), vec4(-1.0, 1.0, 0.0, 0.0), vec4(-1.0, 1.0, 0.0, 0.0) };
vec4 ib_det(vec2 uv, float layer) {
	vec4 t = texture(u_detail, vec3(uv, layer));
	return vec4((t.rg * 255.0 - 128.0) / 320.0, (t.ba * 255.0 - 128.0) / 127.0);
}
#endif

#ifdef INK_ACTOR
// per instance (three: instanced attributes aFx, aTint, aTint2, instanceColor; trooperrig uTrFx)
instance uniform vec4 u_fx = vec4(0.0, 0.0, 0.0, 1.0);        // x flash, y ink, z tint kind (1 rogue, 2 wet), w tint amount
instance uniform vec3 u_tint = vec3(1.0);                     // key-colour recolour of the 'plate' texels
instance uniform vec3 u_tint2 = vec3(1.0);                    // 'plate2' (u_key_tint == 2)
instance uniform vec3 u_inst_color = vec3(1.0);               // instanceColor (robot lights)
instance uniform vec3 u_tr_fx = vec3(0.0);                    // troopers: x flash, y rogue
uniform int u_key_tint = 0;                                   // 0 none, 1 plate + plate2 = tint * 0.66, 2 two colours
uniform bool u_hide_mask = false;                             // clip vertices whose colour alpha is 0 (the Soldier's carbine)
#endif

varying float v_hull;
varying vec3 v_wp;
#ifdef FARM_SWAY
uniform float u_sway = 0.05;   // FARM
#endif
#ifdef FARM_CARD
varying float v_edge;   // FARM
#endif
#ifdef FARM_FADE
uniform vec2 u_fade = vec2(1.0e6, 2.0e6);   // FARM
#endif
#ifdef FARM_WATER
uniform sampler2D u_depth : hint_depth_texture, filter_nearest;   // FARM
#endif
#ifdef FARM_GROUND
varying vec4 v_cw;   // FARM: class weights
#endif
#ifdef INK_LIT
varying vec4 v_color;
varying vec3 v_view;
#endif

void vertex() {
	v_wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
#ifdef FARM_SWAY
	// FARM: wind, phase by the plant's place, strength by the square of the height above its foot
	vec3 farm_o = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float farm_h = max(VERTEX.y, 0.0);
	VERTEX.xz += vec2(sin(u_time * 1.6 + farm_o.x * 0.21 + farm_o.z * 0.13), cos(u_time * 1.25 + farm_o.z * 0.19 - farm_o.x * 0.07)) * u_sway * farm_h * farm_h;
	v_wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
#endif
#ifdef FARM_GROUND
	v_cw = CUSTOM0;      // FARM
#endif
#ifdef FARM_CARD
	v_edge = UV2.y;      // FARM
#endif
	vec4 mv = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	v_hull = 0.0;
	if (UV2.x > 0.0) {
		vec3 hd = (MODELVIEW_MATRIX * vec4(NORMAL * UV2.x, 0.0)).xyz;
		mv.xyz += hd * ink_width_look(-mv.z, ink_out_k(PROJECTION_MATRIX[1][1], VIEWPORT_SIZE.y));
		v_hull = 1.0;
#ifdef INK_LIT
		// the shadow pass of a directional light is orthographic: the inverted shell must not shadow its own object
		// (shadows.js depthMat throws the shell away)
		if (PROJECTION_MATRIX[3][3] != 0.0) mv.xyz = vec3(0.0, 0.0, 1.0e6);
#endif
	}
#ifdef INK_ACTOR
	if (u_hide_mask && COLOR.a < 0.5) mv.xyz = vec3(0.0, 0.0, 1.0e6);   // behind the camera: clipped
#endif
	NORMAL = normalize(MODELVIEW_NORMAL_MATRIX * NORMAL);
#ifdef INK_DECAL
	// ZONE: 3. three: polygonOffset(-2, -4) keeps the decal in front of the floor / wall it lies on at any distance.
	// Godot has no polygon offset: the vertex moves toward the eye by a fraction of its distance (2 mm at 10 m).
	mv.xyz *= 1.0 - 0.0002;
#endif
	VERTEX = mv.xyz;
#ifdef INK_LIT
	v_color = COLOR;
	v_view = mv.xyz;
#endif
}

vec4 ib_grid_at(vec3 p) {
	float n = u_grid_y.z, f = clamp((p.y - u_grid_y.x) / u_grid_y.y, 0.0, n - 1.0), s0 = floor(f), s1 = min(s0 + 1.0, n - 1.0);
	float u = (p.x - u_grid_o.x) * u_grid_o.z, vz = clamp((p.z - u_grid_o.y) * u_grid_o.w, u_grid_y.w, 1.0 - u_grid_y.w);
	return mix(texture(u_grid, vec2(u, (vz + s0) / n)), texture(u_grid, vec2(u, (vz + s1) / n)), f - s0);
}
float ib_mirror0(float c) { return (c == 11.0 || c == 14.0) ? 1.0 : 0.0; }

const vec3 IB_LUMA = vec3(0.2126, 0.7152, 0.0722);


// surface.js LIGHT. diffuse: diffuseColor.rgb after the map and the vertex colour; vcol: vColor;
// nv_in: view-space normal; view_pos: three's vViewPosition (= -view position); shadow: 1 lit .. 0 shadowed.
vec3 ib_surface(vec3 diffuse, vec3 vcol, vec4 ib_s, vec3 nv_in, vec3 view_pos, vec3 wp, mat4 view_m, mat4 inv_view_m, float shadow, out float sky_out, vec2 farm2) {   // FARM: farm2 = second ground class, its share
	float farm_c2 = farm2.x, farm_t = farm2.y;
	vec3 alb = diffuse;
	float ao = 1.0, aos = 1.0, wear = 0.5;
#ifndef INK_DECAL
	// kit vertex colour: R classic two-step AO, G smooth ground-contact AO, B edge wear
	if (u_has_map && u_vertex_colors) {
		alb = diffuse / max(vcol.rrr, vec3(0.001));
		ao = vcol.r; aos = vcol.g; wear = vcol.b;
	}
#endif
	float cls = floor(ib_s.b * 15.0 + 0.5);
	float em = step(0.5, ib_s.a);
	float wf = u_water_flat * ib_mirror0(cls);
	alb = mix(alb, u_water_col, wf * (1.0 - smoothstep(0.10, 0.22, alb.g - max(alb.r, alb.b))));
	vec3 nv = normalize(nv_in);
	vec3 v = normalize(view_pos);
	vec3 nw = normalize((inv_view_m * vec4(nv, 0.0)).xyz);
	float dist = length(view_pos);
	// albedo grade: saturation, gain, ceiling (compress, never clip); emissive cells untouched
	vec3 a = alb;
	a = mix(vec3(dot(a, IB_LUMA)), a, mix(u_alb_sat, 1.0, em)) * mix(u_alb_gain, 1.0, em);
	a *= mix(min(1.0, u_alb_ceil / max(dot(a, IB_LUMA), 1e-4)), 1.0, em);
	// macro variation
	float rough = (cls == 1.0 || cls == 6.0 || cls == 8.0 || cls == 12.0) ? 1.0 : ((cls == 4.0 || cls == 5.0 || cls == 9.0 || cls == 13.0) ? 0.7 : ((cls == 11.0 || cls == 14.0 || cls == 15.0) ? 0.0 : 0.4));
	vec2 q = vec2(wp.x + wp.y * 0.71, wp.z - wp.y * 0.63);
	float gloss_k = 1.0;
	vec3 nwb = nw;
	float macro = 0.5;
#ifdef INK_DETAIL
	if (u_detail_on > 0.5) {
		macro = texture(u_detail, vec3(q / 6.0, 0.0)).r * 255.0 / 256.0;
		vec4 cd = IB_CD[int(cls)];
		float df = (1.0 - smoothstep(30.0, 80.0, dist)) * u_detail_on * step(0.0, cd.x);
		vec3 p = wp / cd.y;
		float lay = max(cd.x, 0.0);
		vec3 w3 = pow(abs(nw), vec3(4.0));
		w3 /= (w3.x + w3.y + w3.z);
#if INK_DETAIL > 1
		vec4 dx = ib_det(vec2(p.z * sign(nw.x), p.y), lay), dy = ib_det(p.xz, lay), dz = ib_det(vec2(-p.x * sign(nw.z), p.y), lay);
		vec4 d = dx * w3.x + dy * w3.y + dz * w3.z;
		vec3 dn = w3.x * vec3(0.0, dx.w, dx.z * sign(nw.x)) + w3.y * vec3(dy.z, 0.0, dy.w) + w3.z * vec3(-dz.z * sign(nw.z), dz.w, 0.0);
#else
		float ax = w3.x > max(w3.y, w3.z) ? 0.0 : (w3.y > w3.z ? 1.0 : 2.0);
		vec2 duv = ax < 0.5 ? vec2(p.z * sign(nw.x), p.y) : (ax < 1.5 ? p.xz : vec2(-p.x * sign(nw.z), p.y));
		vec4 d = ib_det(duv, lay);
		vec3 dn = ax < 0.5 ? vec3(0.0, d.w, d.z * sign(nw.x)) : (ax < 1.5 ? vec3(d.z, 0.0, d.w) : vec3(-d.z * sign(nw.z), d.w, 0.0));
#endif
#ifdef FARM_GROUND
		// FARM: the second class's layer (top projection) cross-faded in by the blend weight
		if (farm_t > 0.003) {
			vec4 cd2 = IB_CD[int(farm_c2)];
			vec4 d2 = ib_det(wp.xz / cd2.y, max(cd2.x, 0.0));
			vec3 dn2 = vec3(d2.z, 0.0, d2.w);
			float k2 = farm_t * step(0.0, cd2.x);
			d = mix(d * vec4(cd.w, 1.0, 1.0, 1.0), d2 * vec4(cd2.w, 1.0, 1.0, 1.0), k2);
			dn = mix(dn * cd.z, dn2 * cd2.z, k2);
			a *= 1.0 + d.x * df;
			gloss_k = 1.0 + d.y * df;
			nwb = normalize(nw + dn * df);
		} else {
			a *= 1.0 + d.x * cd.w * df;
			gloss_k = 1.0 + d.y * df;
			nwb = normalize(nw + dn * cd.z * df);
		}
#elif defined(FARM_WATER)
		a *= 1.0 + d.x * cd.w * df;
		gloss_k = 1.0 + d.y * df;
		vec4 dw = ib_det(wp.xz * 0.35 + vec2(u_time * 0.05, u_time * 0.11), 2.0);
		nwb = normalize(nw + vec3(dw.z, 0.0, dw.w) * 0.12 * (1.0 - smoothstep(20.0, 70.0, dist)));
#else
		a *= 1.0 + d.x * cd.w * df;
		gloss_k = 1.0 + d.y * df;
		nwb = normalize(nw + dn * cd.z * df);
#endif
	} else {
		macro = ib_n2(q * 0.33) * 0.6 + ib_n2(q * 0.89 + 5.3) * 0.4;
	}
#else
	macro = ib_n2(q * 0.33) * 0.6 + ib_n2(q * 0.89 + 5.3) * 0.4;
#endif
	a *= 1.0 + (macro - 0.5) * 0.22 * rough;
	// ground-contact grime (G) and edge wear (B)
	float wear_k = smoothstep(0.62, 0.95, wear) * (1.0 - em);
	a *= mix(mix(0.78, 1.0, smoothstep(0.0, 0.9, aos)), 1.0, wf);
	if (cls == 0.0 || cls == 3.0) a = mix(a, a * 1.18 + 0.03, wear_k * 0.45);
	if (cls == 1.0 || cls == 8.0) a *= 1.0 - wear_k * 0.08;
	// wetness
	float wet_k = u_wet * smoothstep(0.75, 0.95, nw.y) * smoothstep(0.42, 0.62, macro) * (1.0 - em) * (1.0 - ib_mirror0(cls));
	a *= 1.0 - wet_k * 0.35;
	vec3 al = pow(max(a, vec3(0.0)), vec3(2.2));
	vec3 nb = normalize((view_m * vec4(nwb, 0.0)).xyz);
	// light
	vec3 l = normalize((view_m * vec4(u_sun_dir_w, 0.0)).xyz);
	vec3 lc = u_sun_color;
	float sh = mix(shadow, 1.0, wf);
	// light volume sampled 0.35 m off the surface into the room it faces; alpha = sky visibility
	vec4 g = u_grid_on > 0.5 ? ib_grid_at(wp + nw * 0.35) : vec4(0.0, 0.0, 0.0, 1.0 - u_indoor);
	float sky = mix(g.a, 1.0, wf);
	float nl = cls == 7.0 ? clamp((dot(nb, l) + 0.45) / 1.45, 0.0, 1.0) : max(dot(nb, l), 0.0) * step(0.0, dot(nv, l) + 0.05);
	float hem = nwb.y * 0.5 + 0.5;
	float occ = mix(min(mix(0.5, 1.0, smoothstep(0.8, 1.0, ao)), mix(0.35, 1.0, aos)), 1.0, wf);
	float amb_k = sky + (1.0 - sky) * u_indoor_amb;
	vec3 amb = mix(u_amb_ground, u_amb_sky, hem) * u_amb_i * occ * amb_k + vec3(u_amb_floor);
	vec3 loc = g.rgb * g.rgb * 4.0 * u_grid_i * mix(0.5, 1.0, hem) * occ * (1.0 - wf);
	for (int i = 0; i < 4; i++) {
		if (u_flash_c[i].a > 0.0) {
			vec3 fd = u_flash_p[i].xyz - wp;
			float dd = dot(fd, fd), fr2 = u_flash_p[i].w;
			if (dd < fr2 * fr2) loc += u_flash_c[i].rgb * u_flash_c[i].a * 6.0 / (1.0 + dd) * (1.0 - sqrt(dd) / fr2) * (0.35 + 0.65 * max(dot(nwb, fd * inversesqrt(max(dd, 1e-4))), 0.0));
		}
	}
#ifdef INK_DETAIL
	if (u_caustic > 0.5 && u_detail_on > 0.5) {
		float ca = texture(u_detail, vec3(wp.xz * 0.21 + vec2(u_time * 0.02, 0.0), 0.0)).r * texture(u_detail, vec3(wp.zx * 0.27 - vec2(0.0, u_time * 0.025), 0.0)).r;
		loc *= 1.0 + (smoothstep(0.22, 0.32, ca) - 0.3) * 0.9 * max(nw.y, 0.0);
	}
#endif
	vec3 sun = lc * u_sun_i * nl * sh * sky;
	// glass and water: a dark body, the rest is reflection below
	float mirror = (cls == 11.0 || cls == 14.0) ? 1.0 : 0.0;
	vec3 col = al * (sun + amb + loc) * mix(1.0, u_water_body, mirror);
	// specular: sun Blinn-Phong + sky / lamp sheen with Fresnel; none on foliage
	float gloss_w = wet_k * 0.85;
	float gloss = max(gloss_w, clamp(ib_s.r * gloss_k * ((cls == 0.0 || cls == 3.0) ? 1.0 + wear_k * 0.4 : 1.0) * mix(1.0, 0.7, (1.0 - aos)), 0.0, 1.0) * (cls == 7.0 ? 0.0 : 1.0));
	vec3 spec_c = mix(vec3(0.04), al, ib_s.g);
	float nh = max(dot(nb, normalize(l + v)), 0.0);
	float pw = mix(6.0, 180.0, gloss * gloss);
	col += spec_c * pow(nh, pw) * (pw + 8.0) / 25.0 * lc * u_sun_i * sh * sky * nl * 4.0 * (0.15 + gloss) * step(0.01, gloss);
	float fr = pow(1.0 - max(dot(nb, v), 0.0), 5.0);
	vec3 rd = reflect(-normalize((inv_view_m * vec4(v, 0.0)).xyz), nwb);
	vec3 refl = mix(u_amb_ground, u_amb_sky * mix(1.0, 1.6, mirror), clamp(rd.y * 0.5 + 0.5, 0.0, 1.0)) * u_amb_i * amb_k + loc * 0.6;
	col += refl * mix(vec3(1.0), u_water_refl, mirror) * (spec_c + (1.0 - spec_c) * max(fr, mirror * 0.22)) * gloss * gloss * 1.4 * occ;
#ifdef INK_ACTOR
	// actors: a cool view-space rim, stronger where the local light is dark (readability)
	float lit = clamp(dot(sun + amb + loc, IB_LUMA), 0.0, 1.0);
	col += vec3(0.42, 0.50, 0.66) * pow(1.0 - max(dot(nb, v), 0.0), 2.6) * (0.12 + 0.42 * (1.0 - lit));
#endif
	col = pow(max(col, vec3(0.0)), vec3(1.0 / 2.2));
	col = mix(col, alb * u_em_boost, em);   // emissive cells: unlit, boosted (bloom source above 1.0)
	sky_out = sky;
	return col + u_emissive;
}

#ifdef FARM_GROUND
// FARM: surface vector (gloss, metal, class / 15, emissive) of a ground pixel from the corner weights: the two
// strongest classes, the threshold moved by the macro noise so class borders run organic, not along the grid
// grass takes the open-moor floor of Inkbolt's windfarm look (looks.js: floor class 0, gloss 0.03)
const float FARM_CLS[4] = { 0.0, 6.0, 8.0, 1.0 };
const float FARM_GLOSS[4] = { 0.03, 0.03, 0.08, 0.10 };
vec4 farm_ground_surf(vec3 wp, out vec2 farm2) {
	float farm_c2, farm_t;
	vec4 w = max(v_cw, vec4(0.0));
	int i1 = 0; float a1 = w.x;
	if (w.y > a1) { i1 = 1; a1 = w.y; }
	if (w.z > a1) { i1 = 2; a1 = w.z; }
	if (w.w > a1) { i1 = 3; a1 = w.w; }
	int i2 = -1; float a2 = 0.0;
	for (int k = 0; k < 4; k++) { if (k != i1 && w[k] > a2) { i2 = k; a2 = w[k]; } }
	float t = i2 >= 0 ? a2 / max(a1 + a2, 1e-4) : 0.0;
	float n = 0.5;
#ifdef INK_DETAIL
	if (u_detail_on > 0.5) n = texture(u_detail, vec3(wp.xz / 3.1, 0.0)).r * 0.65 + texture(u_detail, vec3(wp.xz / 0.9 + 0.37, 0.0)).r * 0.35;
#endif
	// share of the second class at this pixel: a soft threshold of t against the noise
	float k2 = smoothstep(n - 0.12, n + 0.12, t * 1.0);
	farm_c2 = i2 >= 0 ? FARM_CLS[i2] : FARM_CLS[i1];
	farm_t = i2 >= 0 ? k2 : 0.0;
	int iw = k2 > 0.5 && i2 >= 0 ? i2 : i1;
	if (iw != i1) { farm_c2 = FARM_CLS[i1]; farm_t = 1.0 - k2; }
	farm2 = vec2(farm_c2, farm_t);
	return vec4(FARM_GLOSS[iw], 0.0, FARM_CLS[iw] / 15.0, 0.0);
}
#endif

// the whole fragment: returns the Inkbolt display colour; alpha_out = diffuseColor.a
vec3 ib_fragment(vec2 uv, vec4 color, vec3 normal, vec3 view_vertex, vec3 wp, float hull, vec2 frag_coord, mat4 view_m, mat4 inv_view_m, vec3 cam_pos, float shadow,
		vec4 fx, vec3 tint, vec3 tint2, vec3 inst_color, vec3 tr_fx, out float alpha_out) {
	vec4 texel = u_has_map ? texture(u_map, uv) : vec4(1.0);
	vec3 diffuse = u_color * texel.rgb;
	alpha_out = texel.a;
#ifdef INK_ACTOR
	if (u_key_tint > 0 && u_has_map) {
		// texels of the two armour key swatches ('plate' #F4F6F9, 'plate2' #B8BEC7) take the instance colour
		float k1 = step(distance(texel.rgb, vec3(0.957, 0.965, 0.976)), 0.012);
		float k2 = step(distance(texel.rgb, vec3(0.722, 0.745, 0.780)), 0.012);
		diffuse = mix(diffuse, tint, k1);
		diffuse = mix(diffuse, u_key_tint == 2 ? tint2 : tint * 0.66, k2);
	}
#endif
	vec3 vcol = u_vertex_colors ? color.rgb * inst_color : inst_color;
#ifdef INK_DECAL
	diffuse *= vcol;
	alpha_out *= color.a;
#else
	if (u_has_map) diffuse *= vcol.rrr; else diffuse *= vcol;
#endif
	vec4 ib_s = u_has_map ? texture(u_surf, uv) : u_surf_flat;
	vec2 farm2 = vec2(7.0, 0.0);
#ifdef FARM_GROUND
	ib_s = farm_ground_surf(wp, farm2);
#endif
	float sky = 1.0;
	vec3 col = ib_surface(diffuse, vcol, ib_s, normal, -view_vertex, wp, view_m, inv_view_m, shadow, sky, farm2);
#ifdef INK_ACTOR
	col = mix(col, vec3(1.0), fx.x);
	col = mix(col, u_ink, fx.y);
	// ai.js TINT_GLSL: kind 1 = rogue (teal body and outline), kind 2 = wet (cold blue, rim sheen, comic glint)
	if (fx.z > 0.5 && fx.z < 1.5) {
		float lum = dot(col, vec3(0.333));
		col = mix(col, vec3(0.07, 0.78, 0.71) * (0.45 + 0.75 * lum), fx.w);
	} else if (fx.z > 1.5) {
		vec3 nwn = normalize(normal);
		float rim = pow(1.0 - abs(nwn.z), 2.0);
		float glint = step(0.9, dot(nwn, normalize(vec3(-0.35, 0.75, 0.55))));
		col = mix(col, col * vec3(0.55, 0.78, 1.2) + vec3(0.0, 0.04, 0.12), fx.w);
		col += fx.w * (rim * vec3(0.25, 0.55, 0.95) * 0.7 + glint * vec3(0.85, 0.95, 1.0));
	}
	// trooperrig.js soldierMat / launcherMat
	col = mix(col, vec3(1.0), tr_fx.x);
	col = mix(col, vec3(0.07, 0.78, 0.71), tr_fx.y);
	if (hull > 0.5) col = (fx.z > 0.5 && fx.z < 1.5) ? mix(u_ink, vec3(0.07, 0.85, 0.78), fx.w) : u_ink;
#else
	if (hull > 0.5) col = u_ink;
#endif
	// surface.js FOG: the shared haze + sun glow
	if (u_fog_on) {
		float ff = ink_fog_factor(-view_vertex.z, wp.y);
		vec3 vd = normalize(wp - cam_pos);
		vec3 fc = mix(u_fog_color, u_sun_fog, pow(max(dot(vd, normalize(u_sun_dir_w)), 0.0), 6.0) * 0.55 * sky);
		col = mix(col, fc, ff);
	}
	if (u_grade_in_material) {
		vec3 c = col * u_g_expo;
		float l = dot(c, IB_LUMA);
		c = mix(vec3(l), c, u_g_sat);
		c *= mix(u_g_lo, u_g_hi, smoothstep(0.05, 0.85, l));
		vec3 k = clamp(c, 0.0, 1.0);
		c = mix(c, k * k * (3.0 - 2.0 * k) + max(c - 1.0, 0.0), u_g_con);
		col = c / (1.0 + max(c - 0.82, 0.0) * 0.9);
	}
#ifdef INK_ACTOR
	col = ink_cloak_robot(col, hull);
#else
	col = ink_cloak_world(col, hull, frag_coord);
#endif
	return col;
}

#ifdef INK_ACTOR
#define IB_INST u_fx, u_tint, u_tint2, u_inst_color, u_tr_fx
#else
#define IB_INST vec4(0.0, 0.0, 0.0, 1.0), vec3(1.0), vec3(1.0), vec3(1.0), vec3(0.0)
#endif

#ifdef INK_LIT
void fragment() {
	ALBEDO = vec3(0.0);
	ROUGHNESS = 1.0;
	METALLIC = 0.0;
	SPECULAR = 0.0;
#ifdef INK_DECAL
	ALPHA = texture(u_map, UV).a * COLOR.a;
#endif
}
void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		float a = 1.0;
		vec3 col = ib_fragment(UV, v_color, NORMAL, v_view, v_wp, v_hull, FRAGCOORD.xy, VIEW_MATRIX, INV_VIEW_MATRIX, INV_VIEW_MATRIX[3].xyz, ATTENUATION, IB_INST, a);
		SPECULAR_LIGHT += ink_out(col);
	}
}
#else
void fragment() {
	float a = 1.0;
	// ZONE: 2. the sun shadow (three: receiveShadow ? getShadow(...) : 1.0, then the box-edge fade of surface.js LIGHT)
	float zone_sh = zone_sun_shadow(v_wp, normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz));
#ifdef FARM_FADE
	// FARM: 4 x 4 ordered dither against the distance fade
	float farm_f = clamp((length(v_wp - CAMERA_POSITION_WORLD) - u_fade.x) / max(u_fade.y - u_fade.x, 0.01), 0.0, 1.0);
	ivec2 farm_p = ivec2(FRAGCOORD.xy) & ivec2(3);
	const float FARM_BAYER[16] = { 0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0 };
	if (farm_f > (FARM_BAYER[farm_p.y * 4 + farm_p.x] + 0.5) / 16.0) discard;
#endif
	vec3 col = ib_fragment(UV, COLOR, NORMAL, VERTEX, v_wp, v_hull, FRAGCOORD.xy, VIEW_MATRIX, INV_VIEW_MATRIX, CAMERA_POSITION_WORLD, zone_sh, IB_INST, a);
#ifdef FARM_CARD
	// FARM: the blade's own edges in ink (the cards have no shell)
	col = mix(col, u_ink, smoothstep(0.72, 0.97, abs(v_edge)) * (1.0 - smoothstep(6.0, 22.0, length(v_wp - CAMERA_POSITION_WORLD))) * 0.8);
#endif
#ifdef FARM_WATER
	// FARM: how deep the water is in front of what lies under it: a light band, then an ink line at the bank
	float farm_dz = texture(u_depth, SCREEN_UV).r;
	vec4 farm_vp = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, farm_dz, 1.0);
	vec3 farm_bed = (INV_VIEW_MATRIX * vec4(farm_vp.xyz / farm_vp.w, 1.0)).xyz;
	float farm_vd = v_wp.y - farm_bed.y;   // water depth straight down to what lies under this pixel
	float farm_rim = 1.0 - smoothstep(0.03, 0.09, farm_vd);
	float farm_band = 1.0 - smoothstep(0.08, 0.38, farm_vd);
	col = mix(col, vec3(0.80, 0.90, 0.88), farm_band * 0.5);
	col = mix(col, u_ink, farm_rim);
	ALPHA = 1.0;
#endif
	ALBEDO = ink_out(col);
#ifdef INK_DECAL
	ALPHA = a;
#endif
}
#endif
