p='dom_dump.js'; s=open(p).read()
a=s.index('const DUMP = () => {'); b=s.index('(async () => {')
NEW = r'''const DUMP = () => {
  const P = ['color', 'backgroundColor', 'backgroundImage', 'backgroundSize', 'backgroundPosition', 'backgroundRepeat', 'fontFamily', 'fontSize', 'fontWeight', 'fontStyle', 'letterSpacing', 'lineHeight', 'textTransform', 'textAlign',
    'borderTopWidth', 'borderRightWidth', 'borderBottomWidth', 'borderLeftWidth', 'borderTopColor', 'borderRightColor', 'borderBottomColor', 'borderLeftColor', 'borderTopStyle', 'borderRadius', 'boxShadow', 'textShadow', 'opacity', 'clipPath', 'filter', 'webkitTextStrokeWidth', 'webkitTextStrokeColor',
    'paintOrder', 'paddingTop', 'paddingRight', 'paddingBottom', 'paddingLeft', 'display', 'position', 'overflowX', 'overflowY', 'zIndex', 'mixBlendMode', 'backdropFilter', 'outlineStyle', 'outlineWidth', 'outlineColor', 'outlineOffset', 'maskImage', 'webkitMaskImage', 'animationName', 'objectFit', 'objectPosition', 'whiteSpace', 'textOverflow', 'flexDirection', 'justifyContent', 'alignItems', 'gap', 'verticalAlign', 'isolation'];
  const DEF = { backgroundColor: 'rgba(0, 0, 0, 0)', backgroundImage: 'none', fontStyle: 'normal', letterSpacing: 'normal', textTransform: 'none', borderTopWidth: '0px', borderRightWidth: '0px', borderBottomWidth: '0px', borderLeftWidth: '0px', borderTopStyle: 'none', borderRadius: '0px', boxShadow: 'none', textShadow: 'none', opacity: '1', clipPath: 'none', filter: 'none', webkitTextStrokeWidth: '0px', paintOrder: 'normal', paddingTop: '0px', paddingRight: '0px', paddingBottom: '0px', paddingLeft: '0px', overflowX: 'visible', overflowY: 'visible', zIndex: 'auto', mixBlendMode: 'normal', backdropFilter: 'none', outlineStyle: 'none', outlineWidth: '0px', maskImage: 'none', webkitMaskImage: 'none', animationName: 'none', objectFit: 'fill', objectPosition: '50% 50%', whiteSpace: 'normal', textOverflow: 'clip', backgroundSize: 'auto', backgroundPosition: '0% 0%', backgroundRepeat: 'repeat', position: 'static', flexDirection: 'row', justifyContent: 'normal', alignItems: 'normal', gap: 'normal', verticalAlign: 'baseline', isolation: 'auto' };
  window.__imgs = window.__imgs || {};
  const keepUrl = (v) => v.replace(/url\("data:image\/png;base64,[^"]+"\)/g, (m) => { let h = 0; for (let i = 0; i < m.length; i += 37) h = (h * 31 + m.charCodeAt(i)) | 0; const k = 'png' + (h >>> 0).toString(36); window.__imgs[k] = m.slice(5, -2); return 'url("@' + k + '")'; });
  const sty = (cs, pseudo) => { const o = {}; P.forEach(p => { let v = cs[p]; if (v == null || v === '' || DEF[p] === v) return; if (p === 'outlineWidth' && cs.outlineStyle === 'none') return; if (typeof v === 'string' && v.indexOf('data:image/png') >= 0) v = keepUrl(v); o[p] = v; }); if (pseudo) { ['content', 'left', 'top', 'right', 'bottom', 'width', 'height', 'flexGrow', 'marginLeft', 'marginRight', 'marginTop'].forEach(p => { o[p] = cs[p]; }); } return o; };
  const all = [...document.querySelectorAll('body *')].filter(e => e.tagName !== 'SCRIPT' && e.tagName !== 'STYLE');
  // phase A: as shown (transforms on)
  const A = new Map();
  all.forEach(el => { const cs = getComputedStyle(el); const r = el.getBoundingClientRect(); const a = { r: [+r.left.toFixed(2), +r.top.toFixed(2), +r.width.toFixed(2), +r.height.toFixed(2)], tf: cs.transform, to: cs.transformOrigin, persp: cs.perspective, po: cs.perspectiveOrigin };
    ['::before', '::after'].forEach(ps => { const pc = getComputedStyle(el, ps); if (pc.content && pc.content !== 'none' && pc.transform !== 'none') a[ps] = [pc.transform, pc.transformOrigin]; });
    A.set(el, a); });
  // phase B: every transform off: pure layout boxes
  const st = document.createElement('style'); st.textContent = '*, *::before, *::after { transform: none !important; }'; document.head.appendChild(st);
  const out = [];
  const svgInline = (el) => {   // serialise with the CSS-computed paint inlined
    const c = el.cloneNode(true), src = [el, ...el.querySelectorAll('*')], dst = [c, ...c.querySelectorAll('*')];
    src.forEach((s, i) => { const cs = getComputedStyle(s), d = dst[i]; if (i === 0) { d.setAttribute('color', cs.color); d.removeAttribute('class'); d.removeAttribute('style'); return; }
      ['fill', 'stroke', 'strokeWidth', 'strokeLinejoin', 'strokeLinecap', 'opacity', 'fillOpacity', 'strokeOpacity', 'strokeDasharray', 'strokeDashoffset'].forEach(p => { const v = cs[p]; if (v != null && v !== '') d.setAttribute(p.replace(/[A-Z]/g, m => '-' + m.toLowerCase()), v); });
      if (cs.color) d.setAttribute('color', cs.color); if (cs.display === 'none') d.setAttribute('display', 'none'); if (cs.vectorEffect && cs.vectorEffect !== 'none') d.setAttribute('vector-effect', cs.vectorEffect); if (cs.filter && cs.filter !== 'none') d.setAttribute('data-filter', cs.filter); d.removeAttribute('class'); d.removeAttribute('style'); });
    return c.outerHTML;
  };
  const walk = (el, depth, parentIdx) => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || el.hidden) return;
    const a = A.get(el), l = el.getBoundingClientRect();
    const rec = { i: out.length, p: parentIdx, d: depth, tag: el.tagName.toLowerCase(), id: el.id || undefined, cls: (el.getAttribute('class') || '') || undefined,
      r: a ? a.r : [0, 0, 0, 0], l: [+l.left.toFixed(2), +l.top.toFixed(2), +l.width.toFixed(2), +l.height.toFixed(2)], vis: cs.visibility === 'hidden' ? 0 : undefined, s: sty(cs) };
    if (a && a.tf !== 'none') { rec.tf = a.tf; rec.to = a.to; }
    if (a && a.persp !== 'none') { rec.persp = a.persp; rec.po = a.po; }
    if (el.scrollTop || el.scrollHeight > el.clientHeight + 1) rec.scroll = [el.scrollLeft, el.scrollTop, el.scrollWidth, el.scrollHeight, el.clientWidth, el.clientHeight];
    let own = ''; el.childNodes.forEach(n => { if (n.nodeType === 3) own += n.textContent; }); own = own.replace(/\s+/g, ' ').trim();
    if (own) { rec.t = own; const tr = [], parts = []; el.childNodes.forEach(n => { if (n.nodeType === 3 && n.textContent.trim()) { const rg = document.createRange(); rg.selectNodeContents(n); const qs = []; for (const q of rg.getClientRects()) qs.push([+q.left.toFixed(2), +q.top.toFixed(2), +q.width.toFixed(2), +q.height.toFixed(2)]); tr.push(qs); parts.push(n.textContent.replace(/\s+/g, ' ')); } }); rec.tr = tr; rec.tp = parts; }
    if (el.tagName === 'IMG') { rec.src = (el.getAttribute('src') || '').slice(0, 40) + '|' + el.naturalWidth + 'x' + el.naturalHeight; }
    if (el.tagName === 'INPUT') { rec.input = { type: el.type, value: el.value, min: el.min, max: el.max, checked: el.checked }; }
    if (el.dataset) { const ds = {}; for (const k in el.dataset) ds[k] = el.dataset[k]; if (Object.keys(ds).length) rec.data = ds; if (el.dataset.thumb) rec.thumb = el.dataset.thumb; }
    ['aria-selected', 'aria-pressed', 'disabled', 'aria-label', 'role'].forEach(k => { if (el.hasAttribute && el.hasAttribute(k)) { rec.attr = rec.attr || {}; rec.attr[k] = el.getAttribute(k); } });
    if (el.getAttribute('style')) rec.style = el.getAttribute('style').slice(0, 300);
    if (el.tagName.toLowerCase() === 'svg') { rec.svg = svgInline(el); out.push(rec); return; }
    ['::before', '::after'].forEach(ps => { const pc = getComputedStyle(el, ps); if (pc.content && pc.content !== 'none' && pc.content !== 'normal' && pc.display !== 'none') { const o = sty(pc, true); o.color = pc.color; o.fontSize = pc.fontSize; o.fontFamily = pc.fontFamily; if (a && a[ps]) { o.tf = a[ps][0]; o.to = a[ps][1]; } rec[ps === '::before' ? 'bf' : 'af'] = o; } });
    out.push(rec);
    const me = rec.i;
    if (el.tagName === 'CANVAS') { rec.canvas = [el.width, el.height]; return; }
    for (const c of el.children) walk(c, depth + 1, me);
  };
  try { for (const c of document.body.children) { if (c.tagName === 'SCRIPT' || c.tagName === 'STYLE') continue; walk(c, 0, -1); } } finally { st.remove(); }
  return { w: innerWidth, h: innerHeight, els: out };
};
const IMGS = () => { const o = window.__imgs || {}; const g = getComputedStyle(document.documentElement).getPropertyValue('--grunge'); if (g) o.grunge = g.trim().replace(/^url\(["']?/, '').replace(/["']?\)$/, ''); return o; };
'''
s=s[:a]+NEW+s[b:]
s=s.replace("      S.log('dump', name, d.els.length);","      const im = await pg.evaluate(IMGS); for (const k in im) { const f = path.join(OUT, 'img_' + k + '.png'); if (!fs.existsSync(f) && im[k].startsWith('data:image/png;base64,')) fs.writeFileSync(f, Buffer.from(im[k].split(',')[1], 'base64')); }\n      S.log('dump', name, d.els.length);")
# the loot card needs stepped frames: skip its wait here (a separate stepped run shoots it)
s=s.replace("await pg.waitForFunction(() => { const c = document.getElementById('lootCard'); return c && !c.hidden; }, null, { timeout: 120000 }).catch(() => console.log('no lootCard'));","await pg.waitForFunction(() => { const c = document.getElementById('lootCard'); return c && !c.hidden; }, null, { timeout: 20000 }).catch(() => console.log('no lootCard'));")
open(p,'w').write(s)
