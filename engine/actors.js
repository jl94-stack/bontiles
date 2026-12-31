import { THREE, mesh, box, rbox, loft, std, glow, lam, canvasTex, C, LIMBCOL, clamp, lerp, smooth, mergeGeometries, rng } from './lib.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0);
export function stretch(o, a, b) { o.position.copy(a).add(b).multiplyScalar(.5); const d = b.clone().sub(a); o.scale.y = d.length(); o.quaternion.setFromUnitVectors(UP, d.normalize()); }
// ---------- sneaker ----------
function shoe(col, side) {
  const g = new THREE.Group(), W = std('#e6e2f5', .55), K = std(col, .4, 0, .06), D = std('#1b1238', .5), G = glow(col, 1.7);
  const cx = z => side * .035 * Math.sin((z + .5) * 2.4);
  mesh(loft([[.40, .045, .13, .045, 3], [.37, .05, .165, .062, 3.4], [.1, .05, .165, .062, 3.4], [-.2, .05, .185, .062, 3.2], [-.45, .055, .175, .06, 2.8], [-.58, .062, .115, .05, 2.4], [-.62, .068, .05, .03, 2]].map(a => [...a, cx(a[0])])), W, 0, 0, 0, g);
  mesh(loft([[.408, .035, .125, .014, 3], [.375, .035, .172, .016, 3.4], [.1, .035, .172, .016, 3.4], [-.2, .035, .192, .016, 3.2], [-.45, .04, .182, .016, 2.8], [-.59, .045, .12, .014, 2.4]].map(a => [...a, cx(a[0])])), G, 0, 0, 0, g);
  mesh(loft([[.375, .17, .09, .09, 2.4], [.34, .19, .13, .13, 2.6], [.2, .21, .142, .15, 2.6], [.02, .2, .143, .145, 2.5], [-.15, .165, .158, .115, 2.4], [-.32, .14, .165, .09, 2.3], [-.46, .125, .148, .072, 2.2], [-.55, .11, .1, .05, 2], [-.59, .1, .05, .03, 2]].map(a => [...a, cx(a[0])])), K, 0, 0, 0, g);
  mesh(loft([[-.37, .136, .172, .097, 2.3], [-.46, .127, .16, .086, 2.2], [-.555, .112, .112, .064, 2], [-.605, .1, .06, .042, 2], [-.62, .1, .02, .015, 2]].map(a => [...a, cx(a[0])])), W, 0, .004, 0, g); // toe cap
  mesh(loft([[.392, .2, .06, .07, 2.6], [.37, .21, .1, .1, 2.6], [.33, .21, .13, .12, 2.6]].map(a => [...a, cx(a[0])])), W, 0, 0, 0, g); // heel tab
  const col2 = mesh(new THREE.TorusGeometry(.115, .04, 10, 28), D, 0, .335, .17, g); col2.rotation.x = Math.PI / 2 - .18; col2.scale.set(1, 1.2, 1);
  mesh(loft([[.02, .335, .06, .03, 2.5], [-.12, .29, .07, .028, 2.5], [-.26, .238, .065, .022, 2.5]].map(a => [...a, cx(a[0])])), D, 0, .012, 0, g);
  for (let i = 0; i < 4; i++) { const l = mesh(new THREE.CapsuleGeometry(.018, .13, 4, 8), W, cx(-.05), .378 - i * .031, .0 - i * .072, g); l.rotation.z = Math.PI / 2; l.rotation.y = (i % 2 ? 1 : -1) * .22; }
  for (const s of [-1, 1]) { const b = mesh(rbox(.012, .05, .22, .006), W, s * .148, .17, .06, g); b.rotation.x = -.5; }
  mesh(new THREE.CylinderGeometry(.092, .1, .2, 20), W, 0, .42, .18, g); mesh(new THREE.TorusGeometry(.099, .014, 8, 24), G, 0, .47, .18, g).rotation.x = Math.PI / 2;
  g.scale.setScalar(1.18); return g;
}
// ---------- glove ----------
function glove(col, side) {
  const g = new THREE.Group(), W = std('#ebe8f8', .6), K = std(col, .4, 0, .08), G = glow(col, 1.6);
  mesh(loft([[.24, .06, .09, .06], [.19, .065, .13, .078], [.05, .07, .175, .088, 2.8], [-.1, .07, .19, .08, 2.8], [-.19, .065, .175, .065, 2.6], [-.23, .06, .13, .045]]), W, 0, 0, 0, g);
  const fin = (x, z, len, r, yaw, curl) => { const f = new THREE.Group(); f.position.set(x, .06, z); f.rotation.y = yaw; g.add(f); const a = mesh(new THREE.CapsuleGeometry(r, len * .5, 6, 14), W, 0, .012, -len * .25, f); a.rotation.x = Math.PI / 2; const h = new THREE.Group(); h.position.set(0, .012, -len * .52); h.rotation.x = -curl; f.add(h); const b = mesh(new THREE.CapsuleGeometry(r * .97, len * .45, 6, 14), W, 0, 0, -len * .22, h); b.rotation.x = Math.PI / 2; };
  fin(-.128, -.17, .27, .054, .2, .35); fin(-.043, -.2, .32, .057, .05, .3); fin(.045, -.2, .31, .057, -.07, .3); fin(.128, -.17, .24, .052, -.24, .38);
  fin(-side * .15, .06, .25, .058, side * 1.02, .2);
  mesh(rbox(.2, .03, .15, .015), K, 0, .15, .0, g); for (let i = 0; i < 4; i++) mesh(new THREE.SphereGeometry(.036, 12, 10), K, -.125 + i * .084, .125, -.165, g).scale.y = .6;
  const cuff = mesh(new THREE.CylinderGeometry(.125, .118, .14, 24), K, 0, .065, .29, g); cuff.rotation.x = Math.PI / 2; mesh(new THREE.TorusGeometry(.124, .016, 8, 28), G, 0, .065, .355, g);
  g.scale.setScalar(1.12); return g;
}
export function makeBody(scene) {
  const L = {}, fabric = canvasTex(64, 256, (g, w, h) => { g.fillStyle = '#5b3fd6'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 4) { g.fillStyle = y % 8 ? 'rgba(255,255,255,.05)' : 'rgba(20,5,60,.10)'; g.fillRect(0, y, w, 2); } g.fillStyle = '#fff'; for (const x of [2, 34]) { g.fillRect(x, 0, 3, h); g.fillRect(x + 6, 0, 3, h); } });
  for (const id of ['LF', 'RF', 'LH', 'RH']) {
    const s = id[0] === 'L' ? -1 : 1, foot = id[1] === 'F', col = LIMBCOL[id], root = new THREE.Group(); root.add(foot ? shoe(col, -s) : glove(col, s)); scene.add(root);
    const m = new THREE.MeshStandardMaterial({ map: fabric, roughness: .85, envMapIntensity: .35, emissive: '#2a1680', emissiveIntensity: .35 }), limb = mesh(new THREE.CylinderGeometry(foot ? .2 : .165, foot ? .125 : .11, 1, 26), m, 0, 0, 0, scene);
    L[id] = { id, s, foot, root, limb };
  }
  const cap = new THREE.Group(); scene.add(cap); // cap brim framing the top of the view in HEAD levels
  const sh = new THREE.Shape(); sh.moveTo(-1, 0); sh.quadraticCurveTo(-.9, .72, 0, .78); sh.quadraticCurveTo(.9, .72, 1, 0); sh.closePath();
  const bg = new THREE.ExtrudeGeometry(sh, { depth: .05, bevelEnabled: true, bevelSize: .02, bevelThickness: .02, curveSegments: 24 }); const p = bg.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) + .32 * p.getX(i) ** 2); bg.computeVertexNormals();
  const br = mesh(bg, std(C.violet, .5, 0, .25), 0, 0, 0, cap); br.rotation.x = -Math.PI / 2; const st = mesh(new THREE.TorusGeometry(.8, .014, 6, 40, Math.PI), glow('#c9a2ff', 1.6), 0, -.03, 0, cap); st.visible = false;
  return { L, cap };
}
// limb choreography: pure function of time
export function poseLimb(o, t, notes, active, zHit, tileY, bobT) {
  let a = null, b = null; for (const n of notes) { if (n.t <= t) a = n; else { b = n; break; } }
  const homeX = o.s * (o.foot ? .42 : .75), rest = o.foot ? .34 : .5, ya = n => tileY(n), hov = rest + .05 * Math.sin(bobT * Math.PI * 2);
  let x, y, z = zHit, pitch = 0, press = 0;
  const xOf = n => n.x + (o.foot ? 0 : 0);
  if (a && t - a.t < .07) { const u = (t - a.t) / .07; x = xOf(a); y = ya(a) - .05 * Math.sin(u * Math.PI); z = zHit + (t - a.t) * 5; press = 1 - u; }
  else {
    const t0 = a ? a.t + .07 : -9, y0 = a ? ya(a) : hov, x0 = a ? xOf(a) : homeX, z0 = zHit + (a ? .35 : 0);
    if (b) {
      const dn = .085, up = Math.min(.16, (b.t - t0) * .5), left = b.t - t, el = t - t0, far = b.t - t0 > .9, top = Math.max(ya(b), y0) + (o.foot ? .42 : .5);
      const wait = far ? clamp((left - .28) / .2) : 0, px = far ? clamp(1 - (left - .1) / .32) : clamp(el / Math.max(.05, b.t - t0 - .05));
      const xm = far ? lerp(x0, homeX, smooth(el / .3)) : x0; x = lerp(xm, xOf(b), smooth(px));
      const yu = lerp(y0, lerp(top, hov, wait), smooth(el / up)); y = left < dn ? lerp(ya(b), yu, (left / dn) ** .55) : yu;
      z = lerp(z0, zHit - .1 * clamp(left / dn), smooth(el / up)); pitch = (left < dn ? left / dn : smooth(el / up)) * (o.foot ? .42 : .35);
    } else { const e = smooth((t - t0) / .25); x = lerp(x0, homeX, e); y = lerp(y0, hov, e); z = lerp(z0, zHit, e); pitch = .25 * e; }
  }
  const off = 1 - active; y -= off * 1.9; z += off * 1.2; const vis = active > .01; o.root.visible = o.limb.visible = vis; if (!vis) return { x, y, z };
  o.root.position.set(x, y, z); o.root.rotation.set(pitch, -(x - homeX) * .18 + (o.foot ? -o.s * .08 : o.s * .12), -(x - homeX) * .12);
  const q = press * (o.foot ? .22 : .16); o.root.scale.set(1 + q * .5, 1 - q, 1 + q * .4); o.root.updateMatrixWorld();
  const A = o.root.localToWorld(o.foot ? V(0, .5, .22) : V(0, .07, .36)), B = o.foot ? V(lerp(o.s * .5, x, .45), .62 - off * 1.5, .1) : V(o.s * 1.15 + x * .25, .55 - off * 1.6, -.5); stretch(o.limb, A, B); return { x, y, z };
}
// ---------- icons + tiles ----------
export function drawIcon(g, k, x, y, s, col = '#fff') {
  g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = col; g.beginPath();
  if (k === 'F' || k === 'LF' || k === 'RF') { if (k === 'LF') g.scale(-1, 1); g.ellipse(0, -.22, .25, .34, .08, 0, 7); g.fill(); g.beginPath(); g.ellipse(-.03, .36, .18, .19, 0, 0, 7); g.fill(); g.clearRect && 0; }
  else if (k === 'H' || k === 'LH' || k === 'RH') { if (k === 'LH') g.scale(-1, 1); g.roundRect(-.27, -.06, .54, .5, .18); for (let i = 0; i < 4; i++) g.roundRect(-.27 + i * .142, [-.42, -.52, -.5, -.38][i], .115, .55, .057); g.fill(); g.save(); g.translate(-.24, .22); g.rotate(-.75); g.beginPath(); g.roundRect(-.06, -.34, .125, .4, .06); g.fill(); g.restore(); }
  else if (k === 'HD') { g.arc(0, .02, .42, 0, 7); g.fill(); g.fillStyle = '#1a0f36'; g.beginPath(); g.ellipse(-.15, -.02, .055, .1, 0, 0, 7); g.ellipse(.15, -.02, .055, .1, 0, 0, 7); g.fill(); g.beginPath(); g.arc(0, .14, .16, .15, Math.PI - .15); g.closePath(); g.fill(); }
  else if (k === 'X') { g.rotate(.785); g.roundRect(-.12, -.5, .24, 1, .08); g.roundRect(-.5, -.12, 1, .24, .08); g.fill(); }
  g.restore();
}
const topTex = (k, W = 256, H = 300) => canvasTex(W, H, (g, w, h) => { g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 12; g.beginPath(); g.roundRect(14, 14, w - 28, h - 28, 34); g.stroke(); const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(255,255,255,.30)'); gr.addColorStop(.6, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fill(); drawIcon(g, k, w / 2, h / 2, k === 'X' ? 130 : 170); });
export function noteKit() {
  const T = {}; for (const k of ['LF', 'RF', 'LH', 'RH', 'X', 'F', '']) T[k] = topTex(k);
  const K = {}, slab = rbox(.8, .16, .96, .07, 3), top = new THREE.PlaneGeometry(.74, .9).rotateX(-Math.PI / 2), under = canvasTex(64, 64, (g) => { const r = g.createRadialGradient(32, 32, 4, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); }), up = new THREE.PlaneGeometry(1.5, 1.7).rotateX(-Math.PI / 2);
  const tmat = (k, c = 1.5) => new THREE.MeshBasicMaterial({ map: T[k], transparent: true, depthWrite: false, color: new THREE.Color(c, c, c) });
  const um = c => new THREE.MeshBasicMaterial({ map: under, color: new THREE.Color(c), transparent: true, opacity: .55, blending: THREE.AdditiveBlending, depthWrite: false });
  const tile = (col, k) => { const g = new THREE.Group(); mesh(slab, std(col, .28, 0, .55), 0, .09, 0, g); mesh(top, tmat(k), 0, .176, 0, g); mesh(up, um(col), 0, .012, 0, g); return g; };
  K.LF = () => tile(C.pink, 'LF'); K.RF = () => tile(C.cyan, 'RF');
  for (const c of ['pink', 'cyan', 'gold', 'lime', 'violet']) K['col_' + c] = () => tile(C[c], 'F');
  const drum = (col, k) => { const g = new THREE.Group(); mesh(new THREE.CylinderGeometry(.36, .4, .5, 28), std('#2a1a55', .3, .3), 0, .25, 0, g); mesh(new THREE.TorusGeometry(.385, .03, 8, 32), glow(col, 1.8), 0, .1, 0, g).rotation.x = Math.PI / 2; mesh(new THREE.CylinderGeometry(.41, .39, .13, 32), std(col, .25, 0, .55), 0, .53, 0, g); const t = mesh(new THREE.PlaneGeometry(.52, .6).rotateX(-Math.PI / 2), tmat(k), 0, .601, 0, g); mesh(up, um(col), 0, .012, 0, g); return g; };
  K.LH = () => drum(C.gold, 'LH'); K.RH = () => drum(C.lime, 'RH');
  const spike = new THREE.ConeGeometry(.075, .2, 10);
  K.X = () => { const g = new THREE.Group(); mesh(slab, std('#5a0014', .35, .2, .5), 0, .09, 0, g); mesh(top, tmat('X', 1.2), 0, .176, 0, g).material.color.set('#ff4055').multiplyScalar(1.8); for (const x of [-.31, .31]) for (const z of [-.38, 0, .38]) mesh(spike, std(C.red, .2, .3, .9), x, .27, z, g); mesh(up, um(C.red), 0, .012, 0, g); return g; };
  const eye = (g, x, y, z, r = .06) => { mesh(new THREE.SphereGeometry(r, 14, 12), std('#fff', .2), x, y, z, g); mesh(new THREE.SphereGeometry(r * .62, 12, 10), std('#110722', .1), x * 1.02, y, z + r * .55, g); };
  K.duck = () => { const g = new THREE.Group(), Y = std('#ffd21c', .22, 0, .25), O = std('#ff7a12', .3, 0, .25); mesh(new THREE.SphereGeometry(.3, 28, 22), Y, 0, -.12, -.05, g).scale.set(1.08, .82, 1.22); mesh(new THREE.SphereGeometry(.225, 26, 20), Y, 0, .2, .1, g); const t = mesh(new THREE.ConeGeometry(.13, .25, 14), Y, 0, .02, -.4, g); t.rotation.x = -.8; for (const s of [-1, 1]) { mesh(new THREE.SphereGeometry(.16, 16, 12), Y, s * .3, -.1, -.08, g).scale.set(.4, .7, 1.1); eye(g, s * .1, .27, .28, .05); } const b = mesh(new THREE.SphereGeometry(.1, 18, 12), O, 0, .17, .33, g); b.scale.set(1.15, .38, .95); return g; };
  K.donut = () => { const g = new THREE.Group(), r = rng(3); mesh(new THREE.TorusGeometry(.26, .15, 18, 40), std('#e09a4a', .5, 0, .15), 0, 0, 0, g); mesh(new THREE.TorusGeometry(.26, .152, 18, 40), std('#ff5fae', .2, 0, .3), 0, 0, .025, g); const s = new THREE.CapsuleGeometry(.014, .05, 3, 6), cs = ['#fff', C.cyan, C.gold, C.lime]; for (let i = 0; i < 34; i++) { const a = r() * 6.28, q = r() * 1.6 - .8, m = mesh(s, std(cs[i % 4], .4, 0, .4), Math.cos(a) * (.26 + Math.sin(q) * .15), Math.sin(a) * (.26 + Math.sin(q) * .15), .03 + Math.cos(q) * .152, g); m.rotation.z = r() * 6; } return g; };
  K.ball = () => { const g = new THREE.Group(), cs = [C.pink, '#fff', C.cyan, '#fff', C.gold, '#fff']; cs.forEach((c, i) => mesh(new THREE.SphereGeometry(.38, 10, 24, i * Math.PI / 3, Math.PI / 3), std(c, .22, 0, .25), 0, 0, 0, g)); mesh(new THREE.SphereGeometry(.07, 14, 10), std('#fff', .3), 0, .345, 0, g); g.children.forEach(c => { }); const w = new THREE.Group(); g.rotation.x = .9; w.add(g); return w; };
  K.melon = () => { const t = canvasTex(256, 128, (c, w, h) => { c.fillStyle = '#2fae3c'; c.fillRect(0, 0, w, h); c.strokeStyle = '#0d5a22'; c.lineWidth = 9; for (let i = 0; i < 9; i++) { c.beginPath(); for (let y = 0; y <= h; y += 6) c.lineTo(i * 29 + 12 + 5 * Math.sin(y * .25 + i), y); c.stroke(); } }); const g = new THREE.Group(); mesh(new THREE.SphereGeometry(.39, 30, 22), new THREE.MeshStandardMaterial({ map: t, roughness: .25, emissive: '#fff', emissiveMap: t, emissiveIntensity: .25 }), 0, 0, 0, g).scale.y = .9; return g; };
  K.halo = () => { const g = new THREE.Group(); mesh(new THREE.TorusGeometry(.56, .022, 8, 48), glow(C.violet, 2.2), 0, 0, 0, g); return g; };
  K.button = () => { const g = new THREE.Group(), s = canvasTex(512, 64, (c, w, h) => { c.fillStyle = '#ffc800'; c.fillRect(0, 0, w, h); c.fillStyle = '#17120a'; for (let i = -1; i < 9; i++) { c.beginPath(); c.moveTo(i * 64, h); c.lineTo(i * 64 + 32, h); c.lineTo(i * 64 + 64, 0); c.lineTo(i * 64 + 32, 0); c.fill(); } }, true); s.repeat.set(3, 1);
    mesh(new THREE.CylinderGeometry(1.2, 1.3, .3, 48), [new THREE.MeshStandardMaterial({ map: s, roughness: .4 }), std('#3a3550', .3, .7), std('#222')], 0, .15, 0, g); mesh(new THREE.TorusGeometry(1.02, .05, 10, 60), std('#c9c6dd', .2, .9), 0, .31, 0, g).rotation.x = Math.PI / 2;
    const d = new THREE.Group(); d.name = 'dome'; g.add(d); mesh(new THREE.CylinderGeometry(.96, .96, .3, 48), std('#d00018', .2, 0, .5), 0, .4, 0, d); mesh(new THREE.SphereGeometry(.96, 48, 16, 0, 6.2832, 0, Math.PI / 2), std('#ff1230', .14, 0, .65), 0, .54, 0, d).scale.y = .34;
    const sg = canvasTex(1024, 340, (c, w, h) => { c.fillStyle = '#ffd000'; c.beginPath(); c.roundRect(6, 6, w - 12, h - 12, 50); c.fill(); c.strokeStyle = '#17120a'; c.lineWidth = 18; c.beginPath(); c.roundRect(28, 28, w - 56, h - 56, 34); c.stroke(); c.fillStyle = '#17120a'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '150px Lilita'; c.fillText('DO NOT', w / 2, 108); c.font = '150px Lilita'; c.fillText('PRESS', w / 2, 238); });
    const SG = new THREE.Group(); SG.name = 'sign'; g.add(SG); mesh(new THREE.PlaneGeometry(2.7, .9), new THREE.MeshBasicMaterial({ map: sg, transparent: true, color: new THREE.Color(1.1, 1.1, 1.1) }), 0, 2.0, -1.2, SG).rotation.x = -.05; for (const x of [-1.05, 1.05]) mesh(new THREE.CylinderGeometry(.045, .045, 1.7), std('#888', .3, .8), x, .85, -1.25, SG); return g; };
  return K;
}
