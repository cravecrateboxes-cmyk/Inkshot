shader_type canvas_item;
render_mode blend_disabled, unshaded;
// thumbs.js toUrl(): the 2x render target scaled down to the picture size (canvas drawImage, quality 'high': a 2 x 2
// box on premultiplied pixels). The 3D viewport texture holds alpha 0 / 1 only, so its values are already premultiplied.
uniform sampler2D u_src : filter_linear, repeat_disable;
void fragment() {
	COLOR = texture(u_src, UV);
}
