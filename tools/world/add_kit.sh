#!/usr/bin/env bash
# Bring Inkbolt kit GLBs into the Godot project: de-quantize (tools/dequantize_glb.mjs) into
# game/assets/models/kits/ and write the import settings (no LODs, no tangents, no compression, no node-type name
# suffixes; palette PNG lossless, no mipmaps, never re-imported as a VRAM texture). Then run: tools/gd.sh import
#   tools/world/add_kit.sh kit-toytown kit-mountains ...      (family names as in data/inkbolt/world/kits.json)
#   GT=<dir with node_modules/@gltf-transform>  SRC=<Inkbolt Source dir>
set -euo pipefail
HERE="$(cd "$(dirname "$0")/../.." && pwd)"
SRC="${SRC:-/home/user/inkbolt_/Source}"
GT="${GT:?set GT to a directory holding node_modules/@gltf-transform (core, extensions, functions)}"
DST="$HERE/game/assets/models/kits"
mkdir -p "$DST"
for fam in "$@"; do
  f="fps-$fam.glb"
  (cd "$GT" && node "$HERE/tools/dequantize_glb.mjs" "$SRC/assets/$f" "$DST/$f")
  if [ ! -f "$DST/$f.import" ]; then cat > "$DST/$f.import" <<EOF
[remap]

importer="scene"
importer_version=1
type="PackedScene"

[params]

nodes/root_type=""
nodes/root_name=""
nodes/apply_root_scale=true
nodes/root_scale=1.0
nodes/import_as_skeleton_bones=false
nodes/use_node_type_suffixes=false
meshes/ensure_tangents=false
meshes/generate_lods=false
meshes/create_shadow_meshes=false
meshes/light_baking=0
meshes/lightmap_texel_size=0.2
meshes/force_disable_compression=true
skins/use_named_skins=true
animation/import=false
animation/fps=30
animation/trimming=false
animation/remove_immutable_tracks=true
animation/import_rest_as_RESET=false
import_script/path=""
_subresources={}
gltf/naming_version=1
gltf/embedded_image_handling=1
EOF
  fi
  png="fps-${fam}_PAL_${fam}.png"
  if [ ! -f "$DST/$png.import" ]; then cat > "$DST/$png.import" <<EOF
[remap]

importer="texture"
type="CompressedTexture2D"

[params]

compress/mode=0
compress/high_quality=false
compress/lossy_quality=0.7
compress/hdr_compression=1
compress/normal_map=0
compress/channel_pack=0
mipmaps/generate=false
mipmaps/limit=-1
roughness/mode=0
roughness/src_normal=""
process/fix_alpha_border=false
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/hdr_clamp_exposure=false
process/size_limit=0
detect_3d/compress_to=0
EOF
  fi
done
# an import that ran before these settings existed leaves Godot's defaults behind: correct them in place
for f in "$DST"/*.glb.import; do sed -i -e 's/^nodes\/use_node_type_suffixes=true/nodes\/use_node_type_suffixes=false/' -e 's/^meshes\/generate_lods=true/meshes\/generate_lods=false/' \
  -e 's/^meshes\/create_shadow_meshes=true/meshes\/create_shadow_meshes=false/' -e 's/^meshes\/force_disable_compression=false/meshes\/force_disable_compression=true/' \
  -e 's/^meshes\/ensure_tangents=true/meshes\/ensure_tangents=false/' -e 's/^animation\/import=true/animation\/import=false/' "$f"; done
for f in "$DST"/*.png.import; do sed -i -e 's/^mipmaps\/generate=true/mipmaps\/generate=false/' -e 's/^detect_3d\/compress_to=1/detect_3d\/compress_to=0/' "$f"; done
echo "now run: tools/gd.sh import"
