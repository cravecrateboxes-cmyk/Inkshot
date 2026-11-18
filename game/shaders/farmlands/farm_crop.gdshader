// Farmlands crops (wheat, maize, cabbage): the kit surface model on the farm palette, bending in the wind, thinning
// out by ordered dither before their draw range ends (FARM_SWAY, FARM_FADE in farm_surface.gdshaderinc).
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_back, fog_disabled;
#define INK_WORLD
#define INK_DETAIL 1
#define FARM_SWAY
#define FARM_FADE
#include "res://shaders/farmlands/farm_surface.gdshaderinc"
