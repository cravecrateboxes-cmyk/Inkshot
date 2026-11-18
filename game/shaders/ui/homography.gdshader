shader_type canvas_item;
render_mode blend_premul_alpha, unshaded;
// A CSS 3D-transformed layer (perspective + rotateY ...): the layer is painted flat into u_tex (premultiplied) and
// shown through the inverse of its projective map. u_inv takes a point of this quad (CSS px, parent space) to the
// layer's own box coordinates; u_box = (margin, layer width, layer height) of the flat picture in CSS px.
uniform sampler2D u_tex : filter_linear, repeat_disable;
uniform mat3 u_inv;
uniform vec2 u_origin;      // parent-space position of this node's (0, 0)
uniform vec3 u_box;
uniform float u_alpha = 1.0;
varying vec2 v_p;
void vertex() {
	v_p = VERTEX + u_origin;
}
void fragment() {
	vec3 q = u_inv * vec3(v_p, 1.0);
	vec2 loc = q.xy / q.z;
	vec2 uv = (loc + vec2(u_box.x)) / (u_box.yz + vec2(2.0 * u_box.x));
	if (q.z <= 0.0 || uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0) discard;
	COLOR = texture(u_tex, uv) * u_alpha;
}
