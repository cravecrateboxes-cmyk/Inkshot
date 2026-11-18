// Is the HDR headroom of Inkbolt's post target kept in this headless browser? A plane of value 1.8 is drawn through
// the post pipeline with exposure 0.5 and a neutral grade: 214 on screen = kept, 128 = clamped to 1.0 before the composite.
const path = require('path'), fs = require('fs');
const { session, takeOverLoop, clearRobots, hideUI } = require('/home/user/inkshot/tools/ref/lib.js');
const OUT = process.argv[2];
(async () => {
  const S = await session(OUT, { category: 'look', script: 'hdr_test.js', w: 640, h: 360 });
  const pg = await S.open({ plan: 'mountains', extra: '&shadows=0', w: 640, h: 360 });
  await pg.waitForTimeout(1500);
  await clearRobots(pg); await hideUI(pg);
  await takeOverLoop(pg);
  const info = await pg.evaluate(() => {
    const R = IB.Render, P = IB.Post, gl = R.renderer.getContext();
    const m = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.5), new THREE.MeshBasicMaterial({ fog: false, depthTest: false }));
    m.material.color.setRGB(1.8, 1.8, 1.8); m.position.set(0, 0, -1); m.renderOrder = 999; R.camera.add(m);
    const u = P.M.comp.uniforms;
    u.uExpo.value = 0.5; u.uSat.value = 1; u.uCon.value = 0; u.uLo.value.set(1, 1, 1); u.uHi.value.set(1, 1, 1); u.uVig.value = 0; u.uGrain.value = 0; P.bloomAmt = 0;
    const draw0 = R.render; R.render = function () { return draw0.call(this, false); };
    __step(2);
    const out = { mode: P.mode, samples: P.samples, exts: ['EXT_color_buffer_float', 'EXT_color_buffer_half_float', 'EXT_float_blend'].map(e => e + ':' + !!gl.getExtension(e)),
      renderer: (gl.getExtension('WEBGL_debug_renderer_info') ? gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL) : '?') };
    try {
      const props = R.renderer.properties.get(P.target);
      gl.bindFramebuffer(gl.FRAMEBUFFER, props.__webglFramebuffer);
      const f = new Float32Array(4); gl.readPixels(P.w >> 1, P.h >> 1, 1, 1, gl.RGBA, gl.FLOAT, f); out.readFloat = Array.from(f); out.err = gl.getError();
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.bindRenderbuffer(gl.RENDERBUFFER, props.__webglColorRenderbuffer);
      out.rbFormat = gl.getRenderbufferParameter(gl.RENDERBUFFER, gl.RENDERBUFFER_INTERNAL_FORMAT); out.rbSamples = gl.getRenderbufferParameter(gl.RENDERBUFFER, gl.RENDERBUFFER_SAMPLES);
      out.rbRed = gl.getRenderbufferParameter(gl.RENDERBUFFER, gl.RENDERBUFFER_RED_SIZE);
    } catch (e) { out.readErr = e.message; }
    return out;
  });
  await pg.screenshot({ path: path.join(OUT, 'hdr_test.png'), type: 'png' });
  console.log(JSON.stringify(info));
  await S.close();
})().catch(e => { console.error('FATAL', e); process.exit(1); });
