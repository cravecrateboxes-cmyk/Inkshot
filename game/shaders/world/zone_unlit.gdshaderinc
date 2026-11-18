// three.js MeshBasicMaterial as the map uses it (zones.js): theme.glow companions on the kit palette (opaque, or
// additive + double sided + no depth write), the trail arrows (vertex colours). Colours are display values; the fog
// is the look's shared haze (atmo.js replaces three's fog chunks for every material) or three's linear fog (classic).
#include "res://shaders/ink_lib.gdshaderinc"
uniform sampler2D u_map : filter_nearest, repeat_enable, hint_default_white;
uniform bool u_has_map = false;
uniform bool u_vertex_colors = false;
uniform vec3 u_color = vec3(1.0);
uniform float u_opacity = 1.0;
varying vec3 v_wp;
void vertex() {
	v_wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 c = u_color;
	if (u_has_map) c *= texture(u_map, UV).rgb;
	if (u_vertex_colors) c *= COLOR.rgb;
	if (u_fog_on) c = mix(c, u_fog_color, ink_fog_factor(-VERTEX.z, v_wp.y));
	ALBEDO = ink_out(c);
#ifdef ZONE_ADD
	ALPHA = u_opacity;
#endif
}
