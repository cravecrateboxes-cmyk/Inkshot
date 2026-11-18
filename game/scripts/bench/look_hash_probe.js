// node look_hash_probe.js <outdir> [N]   (then: cd <outdir> && python3 .../look_hash_check.py)
// Dumps, from the same GL backend the Inkbolt reference shots use (ANGLE on SwiftShader):
//   sin.bin  : float32 pairs (x, sin(x)) for a spread of x
//   dot.bin  : float32 of dot(p, vec3(127.1, 311.7, 74.7)) for a few integer p
//   hash.bin : float32 ibH(i) for lattice i in [-N, N)^3 ; hash2.bin : float32 ibH2(i.xy) for [-N, N)^2
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
const ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];
(async () => {
  const out = process.argv[2], N = +(process.argv[3] || 48);
  const browser = await chromium.launch({ args: ARGS });
  const pg = await browser.newPage();
  pg.on('console', m => console.log('[page]', m.text()));
  await pg.setContent('<canvas id=c width=16 height=16></canvas>');
  const res = await pg.evaluate(async (N) => {
    const gl = document.getElementById('c').getContext('webgl2');
    if (!gl.getExtension('EXT_color_buffer_float')) return { err: 'no float buffers' };
    const dbg = gl.getExtension('WEBGL_debug_renderer_info');
    const info = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?';
    function prog(fs) {
      const p = gl.createProgram();
      const v = gl.createShader(gl.VERTEX_SHADER); gl.shaderSource(v, '#version 300 es\nin vec2 a; void main(){ gl_Position = vec4(a, 0.0, 1.0); }'); gl.compileShader(v);
      const f = gl.createShader(gl.FRAGMENT_SHADER); gl.shaderSource(f, '#version 300 es\nprecision highp float; precision highp int;\n' + fs); gl.compileShader(f);
      if (!gl.getShaderParameter(f, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(f));
      gl.attachShader(p, v); gl.attachShader(p, f); gl.linkProgram(p); return p;
    }
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    function target(w, h) {
      const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, w, h, 0, gl.RGBA, gl.FLOAT, null);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
      const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
      return fb;
    }
    function draw(p, w, h) {
      gl.viewport(0, 0, w, h); gl.useProgram(p);
      const a = gl.getAttribLocation(p, 'a'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      const px = new Float32Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.FLOAT, px); return px;
    }
    const HASH = 'float ibH( vec3 p ) { return fract( sin( dot( p, vec3( 127.1, 311.7, 74.7 ) ) ) * 43758.5453 ); }\n' +
      'float ibH2( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }\n';
    // 1. lattice: one 2D target per z slice
    const W = 2 * N, hash = [];
    target(W, W);
    const ph = prog(HASH + 'uniform float uZ; uniform float uN; out vec4 o; void main(){ vec3 i = vec3( floor( gl_FragCoord.xy ) - uN, uZ ); o = vec4( ibH( i ), dot( i, vec3( 127.1, 311.7, 74.7 ) ), sin( dot( i, vec3( 127.1, 311.7, 74.7 ) ) ), ibH2( i.xy + vec2( uZ * 7.0, 0.0 ) ) ); }');
    gl.useProgram(ph); gl.uniform1f(gl.getUniformLocation(ph, 'uN'), N);
    const all = new Float32Array(W * W * W), dots = [], sins = [], h2 = [];
    for (let z = -N; z < N; z++) {
      gl.uniform1f(gl.getUniformLocation(ph, 'uZ'), z);
      const px = draw(ph, W, W);
      for (let k = 0; k < W * W; k++) all[(z + N) * W * W + k] = px[k * 4];
      if (z === 0) for (let k = 0; k < W * W; k++) h2.push(px[k * 4 + 3]);
      if (z === 3 || z === -17) for (let k = 0; k < W * W; k++) { dots.push(px[k * 4 + 1]); sins.push(px[k * 4 + 2]); }
    }
    // 2. sin of exact inputs given through a float texture
    const SW = 1024, SH = 64, xs = new Float32Array(SW * SH);
    for (let k = 0; k < SW * SH; k++) xs[k] = k < 16384 ? (k - 8192) * 0.001 : (k < 32768 ? (k - 24576) * 0.37 : (k - 49152) * 2.911);
    const tx = gl.createTexture(); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, tx);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.R32F, SW, SH, 0, gl.RED, gl.FLOAT, xs);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    gl.activeTexture(gl.TEXTURE0);
    target(SW, SH);
    const ps = prog('uniform sampler2D t; out vec4 o; void main(){ float x = texelFetch( t, ivec2( gl_FragCoord.xy ), 0 ).r; o = vec4( x, sin( x ), fract( sin( x ) * 43758.5453 ), sin( x ) * 43758.5453 ); }');
    gl.useProgram(ps); gl.uniform1i(gl.getUniformLocation(ps, 't'), 1);
    const sp = draw(ps, SW, SH);
    const b64 = (f32) => { const u = new Uint8Array(f32.buffer); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); };
    return { info, hash: b64(all), sin: b64(sp), dots: b64(new Float32Array(dots)), sins: b64(new Float32Array(sins)), hash2: b64(new Float32Array(h2)) };
  }, N);
  if (res.err) { console.log(res.err); process.exit(1); }
  console.log('renderer', res.info);
  for (const k of ['hash', 'sin', 'dots', 'sins', 'hash2']) fs.writeFileSync(out + '/' + k + '.bin', Buffer.from(res[k], 'base64'));
  await browser.close();
})();
