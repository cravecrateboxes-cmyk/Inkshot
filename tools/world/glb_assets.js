// IB.Assets for Node: the same interface and the same numbers as Inkbolt's src/game/assets.js, without a browser.
// Reads the kit GLBs (KHR_mesh_quantization: float positions, normalized int8 / uint16 / uint8 for the rest) straight
// from Source/assets. prepGeometry / placed / merge are copied from assets.js; placed geometries carry `_ib`
// ({ name, m }) and merged ones `_ibPieces`, so a dump can list the kit pieces a mesh was merged from.
'use strict';
const fs = require('fs'), path = require('path');
const COMP = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
const NUM = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };

function readGlb(file) {
  const b = fs.readFileSync(file);
  if (b.readUInt32LE(0) !== 0x46546C67) throw new Error('not a GLB: ' + file);
  const jl = b.readUInt32LE(12), json = JSON.parse(b.slice(20, 20 + jl).toString('utf8'));
  const bo = 20 + jl, bl = b.readUInt32LE(bo), bin = b.slice(bo + 8, bo + 8 + bl);
  return { json, bin };
}
// accessor -> { array (plain typed array, tightly packed), itemSize, count, normalized }
function accessor(G, i) {
  const a = G.json.accessors[i], v = G.json.bufferViews[a.bufferView], T = COMP[a.componentType], n = NUM[a.type];
  const off = (v.byteOffset || 0) + (a.byteOffset || 0), stride = v.byteStride || T.BYTES_PER_ELEMENT * n;
  const out = new T(a.count * n), dv = new DataView(G.bin.buffer, G.bin.byteOffset + off);
  const get = { 5120: 'getInt8', 5121: 'getUint8', 5122: 'getInt16', 5123: 'getUint16', 5125: 'getUint32', 5126: 'getFloat32' }[a.componentType];
  for (let k = 0; k < a.count; k++) for (let c = 0; c < n; c++) out[k * n + c] = dv[get](k * stride + c * T.BYTES_PER_ELEMENT, true);
  return { array: out, itemSize: n, count: a.count, normalized: !!a.normalized };
}
// assets.js toFloat
function toFloat(at) {
  const arr = at.array, out = new Float32Array(arr.length);
  let k = 1;
  if (at.normalized) k = arr instanceof Int8Array ? 1 / 127 : arr instanceof Uint8Array ? 1 / 255 : arr instanceof Int16Array ? 1 / 32767 : arr instanceof Uint16Array ? 1 / 65535 : 1;
  for (let i = 0; i < arr.length; i++) out[i] = arr[i] * k;
  if (at.normalized && arr instanceof Int8Array) for (let j = 0; j < out.length; j++) out[j] = Math.max(-1, out[j]);
  return out;
}

function install(IB, THREE, ASSET_DIR) {
  const A = IB.Assets = { gltf: {}, geo: {}, node: {}, mat: {}, skinMat: {}, family: {}, palette: {}, loaded: {} };
  A.BAKED = { common: 0.02, weapons: 0.0035, bots: 0.015, troopers: 0.011, 'kit-toytown': 0.02 };
  A.FILES = IB.ASSET_FILES;
  const HULL_SCALE = 3.0;
  function prep(G, prim) {
    const at = prim.attributes, out = new THREE.BufferGeometry();
    const ix = accessor(G, prim.indices);
    out.setIndex(new THREE.BufferAttribute(ix.array, 1));
    out.setAttribute('position', new THREE.BufferAttribute(toFloat(accessor(G, at.POSITION)), 3));
    out.setAttribute('normal', new THREE.BufferAttribute(toFloat(accessor(G, at.NORMAL)), 3));
    out.setAttribute('uv', new THREE.BufferAttribute(toFloat(accessor(G, at.TEXCOORD_0)), 2));
    const ca = accessor(G, at.COLOR_0), c = toFloat(ca), cc = new Float32Array(ca.count * 3), s = ca.itemSize;
    for (let i = 0; i < ca.count; i++) { cc[i * 3] = c[i * s]; cc[i * 3 + 1] = c[i * s + 1]; cc[i * 3 + 2] = c[i * s + 2]; }
    out.setAttribute('color', new THREE.BufferAttribute(cc, 3));
    const h = toFloat(accessor(G, at._HULL)), hh = new Float32Array(h.length);
    for (let k = 0; k < h.length; k += 3) { hh[k] = h[k] * HULL_SCALE; hh[k + 1] = h[k + 2] * HULL_SCALE; hh[k + 2] = -h[k + 1] * HULL_SCALE; }
    out.setAttribute('aHull', new THREE.BufferAttribute(hh, 3));
    out.computeBoundingSphere(); out.computeBoundingBox();
    return out;
  }
  A.loadFamily = function (fam) {
    if (A.loaded[fam]) return;
    if (!A.FILES[fam]) throw new Error('unknown asset family ' + fam);
    const G = readGlb(path.join(ASSET_DIR, A.FILES[fam])), J = G.json, objs = [];
    J.nodes.forEach(function (nd, i) {
      let o;
      if (nd.mesh !== undefined && !nd.skin) {
        const M = J.meshes[nd.mesh];
        if (M.primitives.length !== 1) throw new Error(fam + ': mesh with ' + M.primitives.length + ' primitives: ' + nd.name);
        o = new THREE.Mesh(prep(G, M.primitives[0]));
      } else o = new THREE.Object3D();
      o.name = nd.name || '';
      if (nd.translation) o.position.fromArray(nd.translation);
      if (nd.rotation) o.quaternion.fromArray(nd.rotation);
      if (nd.scale) o.scale.fromArray(nd.scale);
      if (nd.matrix) throw new Error(fam + ': node matrix not handled: ' + nd.name);
      objs.push(o);
    });
    J.nodes.forEach(function (nd, i) { (nd.children || []).forEach(function (c) { objs[i].add(objs[c]); }); });
    const mat = IB.Render.toonMaterial({ baked: A.BAKED[fam] !== undefined ? A.BAKED[fam] : 0.02, look: (fam === 'common' || fam.indexOf('kit-') === 0) ? 'world' : 'none' });
    mat.userData.family = fam; mat.map = { family: fam };
    A.mat[fam] = mat; A.palette[fam] = mat.map;
    objs.forEach(function (o) {
      if (!o.name) return;
      if (A.node[o.name] && A.family[o.name] !== fam) console.warn('asset name in two families: ' + o.name + ' (' + A.family[o.name] + ', ' + fam + ')');
      A.node[o.name] = o; A.family[o.name] = fam;
      if (o.isMesh) { A.geo[o.name] = o.geometry; o.geometry._ibSrc = o.name; o.material = mat; }
    });
    A.loaded[fam] = true;
  };
  A.load = function (families) { families.forEach(A.loadFamily); return Promise.resolve(); };
  A.pending = function () { return []; };
  A.isLazy = function () { return false; };
  A.lazyReady = function () { return true; };
  A.has = function (name) { return !!A.geo[name]; };
  A.get = function (name) { const g = A.geo[name]; if (!g) throw new Error('INKBOLT asset missing: ' + name); return g; };
  A.socket = function (name) { const n = A.node[name]; if (!n) throw new Error('INKBOLT socket missing: ' + name); return n.position.clone(); };
  A.material = function (name) { return A.mat[A.family[name]]; };
  const _n3 = new THREE.Matrix3(), _v = new THREE.Vector3();
  A.placed = function (name, m) {
    const g = A.get(name).clone();
    g.applyMatrix4(m);
    _n3.setFromMatrix4(m);
    const a = g.attributes.aHull.array;
    for (let i = 0; i < a.length; i += 3) {
      if (a[i] === 0 && a[i + 1] === 0 && a[i + 2] === 0) continue;
      _v.set(a[i], a[i + 1], a[i + 2]).applyMatrix3(_n3);
      a[i] = _v.x; a[i + 1] = _v.y; a[i + 2] = _v.z;
    }
    g._ib = { name: name, m: m.clone() };
    return g;
  };
  // every merge of placed pieces remembers its pieces (A.merge and the trail arrows call this)
  const merge0 = THREE.BufferGeometryUtils.mergeBufferGeometries;
  THREE.BufferGeometryUtils.mergeBufferGeometries = function (list, groups) {
    const g = merge0.call(this, list, groups);
    if (g && list.length && list.every(function (x) { return x._ib; })) g._ibPieces = list.map(function (x) { return { name: x._ib.name, m: x._ib.m, paint: paintOf(x), piece: x }; });
    return g;
  };
  // the palette-cell remap zones.js repaint() applied to a placed copy, read back from its UVs: [[from, to], ...] or null
  function paintOf(g) {
    const src = A.geo[g._ib.name].attributes.uv.array, uv = g.attributes.uv.array, map = {};
    let any = false;
    for (let i = 0; i < uv.length; i += 2) {
      if (uv[i] === src[i] && uv[i + 1] === src[i + 1]) continue;
      const from = Math.floor(src[i] * 8) + 8 * Math.floor((1 - src[i + 1]) * 8), to = Math.floor(uv[i] * 8) + 8 * Math.floor((1 - uv[i + 1]) * 8);
      map[from] = to; any = true;
    }
    return any ? Object.keys(map).map(function (k) { return [+k, map[k]]; }) : null;
  }
  A.merge = function (list) {
    if (!list.length) return null;
    const g = THREE.BufferGeometryUtils.mergeBufferGeometries(list, false);
    if (g._ibPieces) g._ibPieces.forEach(function (p) { delete p.piece; });
    list.forEach(function (x) { x.dispose(); });
    return g;
  };
  return A;
}
module.exports = { install, readGlb, accessor, toFloat };
