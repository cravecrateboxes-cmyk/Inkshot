// Inkbolt GLB -> Godot-ready GLB.
//   cd <dir with node_modules/@gltf-transform> && node /home/user/inkshot/tools/dequantize_glb.mjs <src.glb> <dst.glb> [<src> <dst> ...]
// (one argument = convert that file in place; kept for the old usage)
// Godot cannot read KHR_mesh_quantization and drops custom vertex attributes, so this tool
//   1. de-quantizes every attribute to plain floats (as Inkbolt's assets.js toFloat does at load time);
//   2. moves the ink-outline shell direction (_HULL, stored / 3 in Blender axes) into attributes Godot keeps:
//        outline-shell vertices:  NORMAL      = the unit shell direction in glTF axes (x, z, -y)
//                                 TEXCOORD_1.x = the direction's length (HULL_SCALE 3 applied), always > 0
//        every other vertex:      TEXCOORD_1   = (0, 0), NORMAL untouched
//      Inkbolt never lights a shell vertex (its fragments are flat ink), so its own normal is free to carry this.
//      game/shaders/ink_hull.gdshaderinc rebuilds aHull = NORMAL * UV2.x.
// Everything else (node names, skins, animations, COLOR_0 RGBA, TEXCOORD_0, the palette image) is kept as is.
import { createRequire } from 'module';
import path from 'path';
const require = createRequire(path.join(process.cwd(), 'x.js'));
const { NodeIO } = require('@gltf-transform/core');
const { ALL_EXTENSIONS } = require('@gltf-transform/extensions');
const { dequantize } = require('@gltf-transform/functions');
const HULL_SCALE = 3.0;   // quantize_glb.py stores _HULL / 3 (assets.js)
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const args = process.argv.slice(2);
const jobs = [];
if (args.length === 1) jobs.push([args[0], args[0]]); else for (let i = 0; i + 1 < args.length; i += 2) jobs.push([args[i], args[i + 1]]);
for (const [src, dst] of jobs) {
  const doc = await io.read(src);
  await doc.transform(dequantize());
  for (const e of doc.getRoot().listExtensionsUsed()) if (e.extensionName === 'KHR_mesh_quantization') e.dispose();
  let prims = 0, hullVerts = 0, noHull = 0;
  for (const mesh of doc.getRoot().listMeshes()) for (const prim of mesh.listPrimitives()) {
    prims++;
    const hull = prim.getAttribute('_HULL'), nor = prim.getAttribute('NORMAL');
    const n = prim.getAttribute('POSITION').getCount();
    const uv2 = new Float32Array(n * 2);
    if (hull && nor) {
      const h = hull.getArray(), na = new Float32Array(nor.getArray());
      for (let i = 0; i < n; i++) {
        // Blender axes (Z up) -> glTF axes (Y up): (x, z, -y), as assets.js prepGeometry
        const x = h[i * 3] * HULL_SCALE, y = h[i * 3 + 2] * HULL_SCALE, z = -h[i * 3 + 1] * HULL_SCALE;
        const L = Math.hypot(x, y, z);
        if (L > 0) { na[i * 3] = x / L; na[i * 3 + 1] = y / L; na[i * 3 + 2] = z / L; uv2[i * 2] = L; hullVerts++; }
      }
      // accessors can be shared between primitives: give this primitive its own normal accessor
      prim.setAttribute('NORMAL', doc.createAccessor().setType('VEC3').setArray(na).setBuffer(nor.getBuffer()));
      prim.setAttribute('_HULL', null);
    } else noHull++;
    prim.setAttribute('TEXCOORD_1', doc.createAccessor().setType('VEC2').setArray(uv2).setBuffer(prim.getAttribute('POSITION').getBuffer()));
  }
  // drop accessors nothing uses any more
  for (const a of doc.getRoot().listAccessors()) if (a.listParents().length <= 1) a.dispose();
  await io.write(dst, doc);
  console.log('ok', dst, 'primitives', prims, 'shell vertices', hullVerts, 'primitives without _HULL', noHull);
}
