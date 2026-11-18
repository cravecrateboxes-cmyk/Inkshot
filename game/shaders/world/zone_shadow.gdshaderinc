// Sun shadow lookup of the tactical look: three.js r128 shadowmap chunks (PCFSoftShadowMap) + the box-edge fade of
// surface.js, reading the map ZoneShadows renders (game/scripts/zones/zone_shadows.gd, port of shadows.js).
//   three: vDirectionalShadowCoord = directionalShadowMatrix * (worldPosition + worldNormal * shadowNormalBias)
//          getShadow(map, mapSize, shadowBias, radius, coord)  with SHADOWMAP_TYPE_PCF_SOFT
//          ibSh = mix(1.0, ibSh, smoothstep(0.0, uShEdge, distance to the box edge in map space))
// The map holds the light's linear depth (0 at the near plane, 1 at the far plane) of the casters' back faces as two
// half-float channels: R = floor(d * 1024) / 1024, G = fract(d * 1024) (three packs the same depth into RGBA8).
// Row 0 of a Godot viewport texture is the top of the picture, three's v = 0 is the bottom: rows are flipped on fetch.
uniform sampler2D u_sh_map : filter_nearest, repeat_disable, hint_default_white;
uniform float u_sh_on = 0.0;
uniform mat4 u_sh_mat = mat4(1.0);                 // world -> (u, v, depth), three's shadow.matrix
uniform vec2 u_sh_size = vec2(4096.0);
uniform float u_sh_bias = -0.0006;
uniform float u_sh_normal_bias = 0.03;
uniform float u_sh_edge = 0.0571428;               // uShEdge = 8 / (2 * span)

// three: texture2DCompare(depths, uv, compare) = step(compare, unpackRGBAToDepth(texture2D(depths, uv)))
float zone_sh_cmp(ivec2 t, float z) {
	ivec2 sz = ivec2(u_sh_size);
	t = clamp(t, ivec2(0), sz - 1);
	vec2 hl = texelFetch(u_sh_map, ivec2(t.x, sz.y - 1 - t.y), 0).rg;
	return step(z, hl.r + hl.g / 1024.0);
}

float zone_sun_shadow(vec3 wp, vec3 nw) {
	if (u_sh_on < 0.5) return 1.0;
	vec4 sc4 = u_sh_mat * vec4(wp + nw * u_sh_normal_bias, 1.0);
	vec3 sc = sc4.xyz / sc4.w;
	float shadow = 1.0;
	float z = sc.z + u_sh_bias;
	if (sc.x >= 0.0 && sc.x <= 1.0 && sc.y >= 0.0 && sc.y <= 1.0 && z <= 1.0) {
		// PCF soft: the sample points uv - f * texel land on texel centres, so they are fetched by index
		vec2 s = sc.xy * u_sh_size + 0.5;
		vec2 f = fract(s);
		ivec2 b = ivec2(floor(s)) - 1;
		shadow = (
			zone_sh_cmp(b, z) + zone_sh_cmp(b + ivec2(1, 0), z) + zone_sh_cmp(b + ivec2(0, 1), z) + zone_sh_cmp(b + ivec2(1, 1), z) +
			mix(zone_sh_cmp(b + ivec2(-1, 0), z), zone_sh_cmp(b + ivec2(2, 0), z), f.x) +
			mix(zone_sh_cmp(b + ivec2(-1, 1), z), zone_sh_cmp(b + ivec2(2, 1), z), f.x) +
			mix(zone_sh_cmp(b + ivec2(0, -1), z), zone_sh_cmp(b + ivec2(0, 2), z), f.y) +
			mix(zone_sh_cmp(b + ivec2(1, -1), z), zone_sh_cmp(b + ivec2(1, 2), z), f.y) +
			mix(mix(zone_sh_cmp(b + ivec2(-1, -1), z), zone_sh_cmp(b + ivec2(2, -1), z), f.x),
				mix(zone_sh_cmp(b + ivec2(-1, 2), z), zone_sh_cmp(b + ivec2(2, 2), z), f.x), f.y)
		) * (1.0 / 9.0);
	}
	// surface.js: fade out over the box's last 8 m
	float e = min(min(sc.x, 1.0 - sc.x), min(sc.y, 1.0 - sc.y));
	return mix(1.0, shadow, smoothstep(0.0, u_sh_edge, e));
}
