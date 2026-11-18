// additive glow companions (zones.js glowMat 'add': AdditiveBlending, DoubleSide, depthWrite false)
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled, blend_add, depth_draw_never;
#define ZONE_ADD
#include "res://shaders/world/zone_unlit.gdshaderinc"
