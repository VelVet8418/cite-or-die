/* cite-or-die asset kit: seeded rough.js helpers + shared characters.
   Classic script (no modules) so it works from file://. Requires vendor/rough.js first. */
(function () {
  const PAL = {
    light: {
      bg: '#F7F1E3', card: '#FFFBF0', paper2: '#EDE4D0', ink: '#1F1B16', soft: '#6B6255',
      rattan: '#D9A23A', rattanInk: '#8A6213', red: '#C8372D', green: '#6F8A55', border: '#DDD0B2', faint: '#D9CDB0'
    },
    dark: {
      bg: '#191612', card: '#26211A', paper2: '#2F2920', ink: '#EFE7D4', soft: '#BDB3A0',
      rattan: '#D9A23A', rattanInk: '#E8B85A', red: '#E4483C', green: '#8FAE72', border: '#3A3226', faint: '#3A3226'
    }
  };
  const NS = 'http://www.w3.org/2000/svg';
  const HAND = "'Excalifont','LXGW WenKai',sans-serif";
  const CJK = "'LXGW WenKai','Excalifont',sans-serif";
  let svg, rc, pal, seed = 1, theme;

  const CD = { NS, HAND, CJK };
  CD.init = function (svgEl, th, base) {
    svg = svgEl; theme = th; pal = PAL[th]; rc = rough.svg(svg); seed = base || 11; CD.pal = pal; CD.theme = th;
    return pal;
  };
  CD.root = () => svg;
  function nx() { seed = (seed * 16807) % 2147483647; return seed % 100000 + 1; }
  function opts(o) {
    return Object.assign({ roughness: 1.25, bowing: 1, strokeWidth: 2.3, stroke: pal.ink, seed: nx(), disableMultiStroke: false }, o);
  }
  function add(n, p) { (p || svg).appendChild(n); return n; }
  CD.g = function (p, attrs) {
    const g = document.createElementNS(NS, 'g');
    if (attrs) for (const k in attrs) g.setAttribute(k, attrs[k]);
    return add(g, p);
  };
  CD.line = (x1, y1, x2, y2, o, p) => add(rc.line(x1, y1, x2, y2, opts(o)), p);
  CD.path = (d, o, p) => add(rc.path(d, opts(o)), p);
  CD.curve = (pts, o, p) => add(rc.curve(pts, opts(o)), p);
  CD.dot = (x, y, d, color, p) => add(rc.circle(x, y, d, { fill: color || pal.ink, fillStyle: 'solid', stroke: color || pal.ink, strokeWidth: 1, roughness: 0.6, seed: nx() }), p);

  CD.rr = function (x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    return `M${x + r} ${y} L${x + w - r} ${y} Q${x + w} ${y} ${x + w} ${y + r} L${x + w} ${y + h - r} Q${x + w} ${y + h} ${x + w - r} ${y + h} L${x + r} ${y + h} Q${x} ${y + h} ${x} ${y + h - r} L${x} ${y + r} Q${x} ${y} ${x + r} ${y} Z`;
  };
  CD.ell = (cx, cy, rx, ry) => `M${cx - rx} ${cy} a${rx} ${ry} 0 1 0 ${2 * rx} 0 a${rx} ${ry} 0 1 0 ${-2 * rx} 0`;

  /* filled shape with a mis-registered colour layer (print offset) + hand outline on top */
  CD.shape = function (d, o, p) {
    o = o || {};
    const g = CD.g(p);
    if (o.fill) {
      const f = CD.g(g, { transform: `translate(${o.dx == null ? 4 : o.dx},${o.dy == null ? 3 : o.dy})` });
      CD.path(d, { fill: o.fill, fillStyle: 'solid', stroke: 'none', roughness: 0.9 }, f);
    }
    if (o.stroke !== 'none') CD.path(d, { stroke: o.stroke || pal.ink, strokeWidth: o.sw || 2.3, roughness: o.rough || 1.25 }, g);
    return g;
  };

  CD.text = function (str, x, y, o, p) {
    o = o || {};
    const t = document.createElementNS(NS, 'text');
    t.setAttribute('x', x); t.setAttribute('y', y);
    t.setAttribute('font-family', o.font || HAND);
    t.setAttribute('font-size', o.size || 16);
    t.setAttribute('fill', o.fill || pal.ink);
    if (o.anchor) t.setAttribute('text-anchor', o.anchor);
    if (o.weight) t.setAttribute('font-weight', o.weight);
    if (o.rotate) t.setAttribute('transform', `rotate(${o.rotate} ${x} ${y})`);
    if (o.ls) t.setAttribute('letter-spacing', o.ls);
    t.textContent = str;
    return add(t, p);
  };
  const mctx = document.createElement('canvas').getContext('2d');
  CD.measure = function (str, size, font) { mctx.font = `${size}px ${font || HAND}`; return mctx.measureText(str).width; };
  /* greedy wrap; breaks on spaces, and between CJK characters */
  CD.wrap = function (str, maxW, size, font) {
    const toks = str.match(/[　-鿿＀-￯]|[^\s　-鿿＀-￯]+|\s+/g) || [];
    const lines = []; let cur = '';
    for (const t of toks) {
      const trial = cur + t;
      if (CD.measure(trial.trimEnd(), size, font) > maxW && cur.trim()) { lines.push(cur.trimEnd()); cur = t.trimStart(); }
      else cur = trial;
    }
    if (cur.trim()) lines.push(cur.trimEnd());
    return lines;
  };

  CD.fonts = async function () {
    await Promise.all([document.fonts.load("22px Excalifont"), document.fonts.load("22px 'LXGW WenKai'"), document.fonts.load("22px 'LXGW WenKai'", '每一句')]);
    await document.fonts.ready;
  };

  /* paper grain, deterministic */
  CD.grain = function (w, h, opacity) {
    const defs = document.createElementNS(NS, 'defs');
    defs.innerHTML = `<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="4" result="n"/><feColorMatrix type="matrix" values="0 0 0 0 ${theme === 'dark' ? 1 : 0.35}  0 0 0 0 ${theme === 'dark' ? 0.95 : 0.28}  0 0 0 0 ${theme === 'dark' ? 0.85 : 0.2}  0 0 0 1.1 -0.35"/></filter>`;
    svg.appendChild(defs);
    const r = document.createElementNS(NS, 'rect');
    r.setAttribute('width', w); r.setAttribute('height', h); r.setAttribute('filter', 'url(#grain)'); r.setAttribute('opacity', opacity == null ? 0.18 : opacity);
    svg.appendChild(r);
  };

  /* ---------- shared drawing ---------- */
  /* little squiggle "text" line standing in for writing */
  CD.scribble = function (x, y, w, o, p) {
    o = o || {};
    const n = Math.max(3, Math.round(w / 9)); const pts = [];
    for (let i = 0; i <= n; i++) pts.push([x + (w * i) / n, y + (i % 2 ? -2.2 : 2.2) * (o.amp || 1)]);
    return CD.curve(pts, { stroke: o.stroke || pal.soft, strokeWidth: o.sw || 1.8, roughness: 0.7 }, p);
  };
  CD.slip = function (x, y, w, h, o, p) { /* note slip centred at x,y */
    o = o || {};
    const g = CD.g(p, { transform: `translate(${x},${y}) rotate(${o.rot || 0})` });
    CD.shape(CD.rr(-w / 2, -h / 2, w, h, 3), { fill: o.fill === undefined ? undefined : o.fill, stroke: pal.ink, sw: o.sw || 2 }, g);
    return g;
  };
  CD.check = function (x, y, s, color, sw, p) {
    return CD.path(`M${x - s * 0.5} ${y} L${x - s * 0.12} ${y + s * 0.4} L${x + s * 0.55} ${y - s * 0.45}`, { stroke: color || pal.ink, strokeWidth: sw || 3, roughness: 1 }, p);
  };
  CD.cross = function (x, y, s, color, sw, p) {
    const g = CD.g(p);
    CD.line(x - s / 2, y - s / 2, x + s / 2, y + s / 2, { stroke: color || pal.red, strokeWidth: sw || 3 }, g);
    CD.line(x + s / 2, y - s / 2, x - s / 2, y + s / 2, { stroke: color || pal.red, strokeWidth: sw || 3 }, g);
    return g;
  };
  CD.arrow = function (x1, y1, x2, y2, o, p) {
    o = o || {};
    const g = CD.g(p);
    const mx = (x1 + x2) / 2, my = (y1 + y2) / 2 + (o.bend || -6);
    CD.curve([[x1, y1], [mx, my], [x2, y2]], { stroke: o.stroke || pal.ink, strokeWidth: o.sw || 2.4, roughness: 1 }, g);
    const a = Math.atan2(y2 - my, x2 - mx), L = o.head || 11;
    [0.5, -0.5].forEach(s => CD.line(x2, y2, x2 - L * Math.cos(a + s), y2 - L * Math.sin(a + s), { stroke: o.stroke || pal.ink, strokeWidth: o.sw || 2.4, roughness: 0.8 }, g));
    return g;
  };

  /* A character. opts: {x (centre), ground (y of feet), s (scale), role:'reporter'|'checker'|'editor', face: 1 (right) | -1 }
     Returns anchor points (hand etc.) in absolute coords. */
  CD.person = function (o, p) {
    const s = o.s || 1, cx = o.x, gy = o.ground, f = o.face || 1;
    const bw = 80 * s, bh = 92 * s, hr = 30 * s;
    const g = CD.g(p);
    const bodyTop = gy - bh, headY = bodyTop - hr * 0.55 - 2 * s;
    const sw = Math.max(1.7, 2.3 * s);
    const lw = (v) => v * s;
    // body
    CD.shape(CD.rr(cx - bw / 2, bodyTop, bw, bh, 28 * s), { fill: o.bodyFill, stroke: pal.ink, sw }, g);
    // collar / scarf accent
    if (o.scarf) CD.shape(CD.rr(cx - 26 * s, bodyTop - 3 * s, 52 * s, 15 * s, 7 * s), { fill: pal.rattan, sw: sw }, g);
    // head
    CD.path(CD.ell(cx, headY, hr, hr * 1.02), { fill: o.headFill || pal.card, fillStyle: 'solid', stroke: 'none', roughness: 0.6 }, g);
    CD.shape(CD.ell(cx, headY, hr, hr * 1.02), { fill: undefined, stroke: pal.ink, sw }, g);
    // eyes
    const ex = 10 * s * 1.0, ey = headY - 3 * s, look = 3 * s * f;
    if (o.glasses) {
      [-1, 1].forEach(k => {
        CD.path(CD.ell(cx + k * ex * 1.15 + look * 0.4, ey, 8.5 * s, 8.5 * s), { stroke: pal.ink, strokeWidth: Math.max(1.5, 2 * s), roughness: 0.9 }, g);
        CD.dot(cx + k * ex * 1.15 + look, ey + 0.5 * s, 4.2 * s, pal.ink, g);
      });
      CD.line(cx - ex * 1.15 + 8.5 * s + look * 0.4, ey, cx + ex * 1.15 - 8.5 * s + look * 0.4, ey, { strokeWidth: Math.max(1.3, 1.8 * s), roughness: 0.6 }, g);
    } else {
      [-1, 1].forEach(k => CD.dot(cx + k * ex + look, ey, 4.6 * s, pal.ink, g));
    }
    // mouth
    const my = headY + 15 * s;
    if (o.mouth === 'flat') CD.line(cx - 7 * s + look, my, cx + 8 * s + look, my + 0.8 * s, { strokeWidth: Math.max(1.5, 2 * s), roughness: 0.8 }, g);
    else CD.path(`M${cx - 9 * s + look} ${my - 2 * s} Q${cx + look} ${my + 9 * s} ${cx + 10 * s + look} ${my - 2 * s}`, { strokeWidth: Math.max(1.5, 2 * s), roughness: 0.8 }, g);
    // hair tuft
    if (o.hair) {
      CD.path(`M${cx - 14 * s} ${headY - hr * 0.9} q${6 * s} ${-9 * s} ${13 * s} ${-3 * s} q${5 * s} ${-8 * s} ${14 * s} ${-1 * s}`, { strokeWidth: sw, roughness: 1 }, g);
    }
    // pencil behind ear (reporter): sits on the rear side of the head
    if (o.pencil) {
      const px = cx - f * (hr - 2 * s), py = headY - 2 * s;
      CD.line(px - f * 1 * s, py - 4 * s, px - f * 9 * s, py - 30 * s, { stroke: pal.rattan, strokeWidth: 6 * s, roughness: 0.5 }, g);
      CD.line(px - f * 1 * s, py - 4 * s, px - f * 9 * s, py - 30 * s, { stroke: pal.ink, strokeWidth: 1.3, roughness: 0.4 }, g);
      CD.dot(px - f * 9.4 * s, py - 31 * s, 3.2 * s, pal.red, g);
    }
    // eyeshade visor (checker)
    if (o.visor) {
      const vy = headY - 11 * s;
      const dome = `M${cx - 28 * s} ${vy + 2 * s} Q${cx - 27 * s} ${vy - 18 * s} ${cx} ${vy - 18 * s} Q${cx + 27 * s} ${vy - 18 * s} ${cx + 28 * s} ${vy + 2 * s} Z`;
      CD.shape(dome, { fill: pal.green, sw: sw, dx: 3, dy: 3 }, g);
      const bx = cx + f * 26 * s;
      CD.path(`M${cx + f * 6 * s} ${vy + 2 * s} L${bx + f * 20 * s} ${vy + 2 * s} L${bx + f * 20 * s} ${vy + 6 * s} L${cx + f * 6 * s} ${vy + 6 * s}`, { strokeWidth: sw * 0.9, roughness: 0.8 }, g);
    }
    return { g, headY, bodyTop, shoulder: [cx + f * 24 * s, bodyTop + 22 * s], bw, bh, hr };
  };

  CD.ready = async function (fn) {
    await CD.fonts();
    fn();
    window.__done = true;
  };
  window.CD = CD;
})();
