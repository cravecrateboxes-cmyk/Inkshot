// Blending as Inkbolt does it. three.js blends the effects into a buffer of display values; Godot's 3D buffer holds
// linear light, where "ink at 50 % over a pale floor" comes out much lighter and an added glow much dimmer. These
// helpers return a premultiplied value for render_mode blend_premul_alpha that lands on the display value Inkbolt
// would show: the shader reads what is behind it (the screen copy taken after the opaque pass), blends in display
// space and hands back the difference in linear light.
// With InkLook.display_buffer on (the buffer itself holds display values) FxAssets compiles the shaders with
// FX_DISPLAY_BUFFER: plain premultiplied display values, no screen read.
#ifndef FX_DISPLAY_BUFFER
uniform sampler2D u_fx_screen : hint_screen_texture, filter_nearest, repeat_disable;
#endif

// colour c (display value) with coverage a over the background: three's NormalBlending
vec4 fx_over(vec3 c, float a, vec2 suv) {
#ifdef FX_DISPLAY_BUFFER
	return vec4(max(c, vec3(0.0)) * a, a);
#else
	vec3 bl = textureLod(u_fx_screen, suv, 0.0).rgb;
	vec3 bd = ink_to_display(bl);
	return vec4(ink_to_linear(c * a + bd * (1.0 - a)) - bl * (1.0 - a), a);
#endif
}

// premultiplied glow: emission e (display value, already faded) plus cover of what is behind
// (three: CustomBlending One / OneMinusSrcAlpha); cover 0 = AdditiveBlending
vec4 fx_glow(vec3 e, float cover, vec2 suv) {
#ifdef FX_DISPLAY_BUFFER
	return vec4(max(e, vec3(0.0)), cover);
#else
	vec3 bl = textureLod(u_fx_screen, suv, 0.0).rgb;
	vec3 bd = ink_to_display(bl);
	return vec4(ink_to_linear(e + bd * (1.0 - cover)) - bl * (1.0 - cover), cover);
#endif
}
