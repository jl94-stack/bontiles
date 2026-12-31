import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
export { THREE, RoundedBoxGeometry, mergeGeometries };
export const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, u) => a + (b - a) * u;
export const smooth = u => { u = clamp(u); return u * u * (3 - 2 * u); };
export const back = u => { u = clamp(u); const c = 2.2; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2; };
export const C = { pink: '#ff2e88', cyan: '#19e3ff', lime: '#7dff2a', gold: '#ffc21a', violet: '#8b3dff', red: '#ff2233', white: '#ffffff', ink: '#120a2a' };
export const LIMBCOL = { LF: C.pink, RF: C.cyan, LH: C.gold, RH: C.lime, HD: C.violet };
export function canvasTex(w, h, draw, rep) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
export const glow = (col, k = 2) => { const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(col).multiplyScalar(k) }); m.userData = { col: new THREE.Color(col), k }; return m; };
export const std = (col, r = .5, m = 0, em = 0) => new THREE.MeshStandardMaterial({ color: col, roughness: r, metalness: m, emissive: col, emissiveIntensity: em });
export const lam = (col, em = 0) => new THREE.MeshLambertMaterial({ color: col, emissive: col, emissiveIntensity: em });
export const mesh = (g, m, x = 0, y = 0, z = 0, p) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); if (p) p.add(o); return o; };
export const box = (w, h, d) => new THREE.BoxGeometry(w, h, d), rbox = (w, h, d, r = .06, s = 3) => new RoundedBoxGeometry(w, h, d, s, r);
// lofted body: rings of superellipse sections along -z  [z, cy, halfW, halfH, exponent, cx]
export function loft(secs, N = 28) {
  const P = [], I = [];
  secs.forEach(([z, cy, w, h, e = 2.5, cx = 0]) => { for (let i = 0; i < N; i++) { const a = i / N * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); P.push(cx + w * Math.sign(c) * Math.abs(c) ** (2 / e), cy + h * Math.sign(s) * Math.abs(s) ** (2 / e), z); } });
  const M = secs.length;
  for (let j = 0; j < M - 1; j++) for (let i = 0; i < N; i++) { const a = j * N + i, b = j * N + (i + 1) % N, c = a + N, d = b + N; I.push(a, c, b, b, c, d); }
  for (const j of [0, M - 1]) { const o = P.length / 3; P.push(secs[j][5] || 0, secs[j][1], secs[j][0]); for (let i = 0; i < N; i++) { const a = j * N + i, b = j * N + (i + 1) % N; j ? I.push(b, a, o) : I.push(a, b, o); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
export function tube(pts, r, closed = false, seg = 60) { return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)), closed, 'catmullrom', .02), seg, r, 6, closed); }
export function polyRing(n, R, r, rot = 0) { // neon polygon frame
  const gs = []; for (let i = 0; i < n; i++) { const a = rot + i / n * 6.28318, b = rot + (i + 1) / n * 6.28318, p = new THREE.Vector3(Math.cos(a) * R, Math.sin(a) * R, 0), q = new THREE.Vector3(Math.cos(b) * R, Math.sin(b) * R, 0); const g = new THREE.CylinderGeometry(r, r, p.distanceTo(q), 6); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), q.clone().sub(p).normalize())); g.translate((p.x + q.x) / 2, (p.y + q.y) / 2, 0); gs.push(g); }
  return mergeGeometries(gs);
}
