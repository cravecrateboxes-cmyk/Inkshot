// Farmlands wheat and maize: blades and ears as single cards seen from both sides, edges inked from UV2.y, bending in
// the wind and thinning out by ordered dither before their draw range ends (FARM_CARD, FARM_SWAY, FARM_FADE in
// farm_surface.gdshaderinc).
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_disabled, fog_disabled;
#define INK_WORLD
#define INK_DETAIL 1
#define FARM_CARD
#define FARM_SWAY
#define FARM_FADE
#include "res://shaders/farmlands/farm_surface.gdshaderinc"
