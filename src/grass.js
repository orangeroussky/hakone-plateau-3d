import * as THREE from 'three';
import { patch, U, CORE, BASE } from './shared.js';
import { HQ } from './quality.js';
// 草むら: 歩いている周りの草地にだけ、地面の色に合わせた草の葉を生やす。区画ごとに少しずつ作り、離れたら使い回す
const S = 4, G = 5, R = HQ ? 26 : 17, DEN = HQ ? 34 : 30, N = DEN * S * S, WN = HQ ? 16 : 8, NR = HQ ? 5 : 4, MS = HQ ? 2.2 : 1.3;
let sd = 1; const rnd = () => (sd = sd * 16807 % 2147483647) / 2147483647, ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
function geo(p, o, n, c) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('off', new THREE.Float32BufferAttribute(o, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); return g; }
/** 株: 根元から先へ細くしなる葉。off=葉の幅の向き(遠いほど少し広げてちらつきを防ぐ) */
function tuft() {
  const p = [], o = [], n = [], c = [], K = HQ ? 15 : 10, M = HQ ? 3 : 2; sd = 41;
  for (let i = 0; i < K; i++) { const a = rnd() * 6.283, C = Math.cos(a), Z = Math.sin(a), h = .45 + rnd() * .65, l = .12 + rnd() * .55, w = .011 + rnd() * .012, x = (rnd() - .5) * 1.1, z = (rnd() - .5) * 1.1, dry = rnd() < .16 ? [1.4, 1.2, 1.05] : [.85 + rnd() * .3, 1, .8 + rnd() * .3];
    const v = (t, s) => { const r = l * t * t; p.push(x + C * r, h * t * (1 - .22 * l * t), z + Z * r); const q = s * w * (1 - t * t * .96); o.push(-Z * q, 0, C * q); n.push(C * .35, .9, Z * .35); const k = .62 + .78 * Math.pow(t, .8); c.push(dry[0] * k, dry[1] * k, dry[2] * k); };
    for (let k = 0; k < M; k++) { const t = k / M, u = (k + 1) / M; v(t, -1); v(t, 1); v(u, 1); if (k < M - 1) { v(t, -1); v(u, 1); v(u, -1); } } }
  return geo(p, o, n, c);
}
/** 広い葉の雑草(オオバコやシロツメクサのような低い草) */
function weed() {
  const p = [], o = [], n = [], c = []; sd = 9; const tri = (a, b, d, k, C, Z) => { for (const [q, e] of [[a, k * .55], [b, k], [d, k * 1.1]]) { p.push(...q); o.push(0, 0, 0); n.push(C * .3, .92, Z * .3); c.push(e * .82, e * 1.02, e * .7); } };
  for (let i = 0; i < 11; i++) { const a = i * 2.4 + rnd() * .5, C = Math.cos(a), Z = Math.sin(a), L = .35 + rnd() * .55, w = L * (.2 + rnd() * .1), y = .1 + rnd() * .35, k = .8 + rnd() * .35, at = (r, s, h) => [C * r - Z * s, h, Z * r + C * s], b = at(.03, 0, .02), m = at(L * .55, 0, y * .8), e = at(L, 0, y * .72), l = at(L * .5, w, y), r = at(L * .5, -w, y); tri(b, m, l, k, C, Z); tri(l, m, e, k * 1.06, C, Z); tri(b, r, m, k * .9, C, Z); tri(m, r, e, k * .95, C, Z); }
  return geo(p, o, n, c);
}
export async function makeGrass(scene, ctl, mesh) {
  const no = await new THREE.ImageLoader().loadAsync(BASE + 'nograss.png').then(im => { const c = document.createElement('canvas'); c.width = 2880; c.height = 2304; const g = c.getContext('2d', { willReadFrequently: true }), o = new Uint8Array(2880 * 2304); g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, 2880, 2304).data; for (let i = 0; i < o.length; i++) o[i] = d[i * 4] > 99; return o; });
  const W = CORE.w, H = CORE.h, read = im => { const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0, W, H); return g.getImageData(0, 0, W, H).data; };
  const A = new Uint8Array(W * H * 7), a = read(mesh.terrain_core.material.map.image), li = read(U.uLight.value.image), fl = read(U.uFlow.value.image), wy = read(U.uWays.value.image); for (let i = 0; i < W * H; i++) { A.set([a[i * 4], a[i * 4 + 1], a[i * 4 + 2], li[i * 4 + 1], fl[i * 4 + 2], wy[i * 4], 0], i * 7); }
  const nd = U.uNoise.value.image.data, nz = (x, z, f, k) => nd[((((z * f % 1) + 1) % 1 * 256 | 0) * 256 + (((x * f % 1) + 1) % 1 * 256 | 0)) * 4 + k] / 255;
  const terr = mesh.terrain_core, tops = [...new Set([...ctl.ground, ...ctl.walls, mesh.mason, mesh.water, mesh.roof_core].filter(Boolean))]; tops.forEach(m => m.geometry.boundsTree || m.geometry.computeBoundsTree());
  const ray = new THREE.Raycaster(), D = new THREE.Vector3(0, -1, 0), o = new THREE.Vector3(); ray.firstHitOnly = true;
  const vert = `{vec3 iw=instanceMatrix[3].xyz;float d=distance(iw,cameraPosition),h=fract(iw.x*7.31+iw.z*3.17);transformed+=off*(1.+d*.13);transformed*=1.-smoothstep(${(R * .5).toFixed(1)},${(R * .97).toFixed(1)},d+h*${(R * .28).toFixed(1)});float w=sin(uTime*1.5+iw.x*.55+iw.z*.4)+.5*sin(uTime*3.7+iw.x*2.1+iw.z);transformed.x+=w*.09*position.y*position.y;transformed.z+=w*.05*position.y*position.y;vGN=normal;}`;
  const mat = patch(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .82, side: THREE.DoubleSide, envMapIntensity: 1 }), 'gfield', { vPars: 'attribute vec3 off;varying vec3 vGN;', vert, pars: 'varying vec3 vGN;', normal: 'normal=normalize((viewMatrix*vec4(vGN,0.)).xyz);', spec: '.35', emis: 'totalEmissiveRadiance+=diffuseColor.rgb*lampGlow(0.)*1.7;' });
  const group = new THREE.Group(), T = tuft(), Wd = weed(), pool = [], tiles = new Map(), m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = new THREE.Vector3(), c = new THREE.Color(); scene.add(group);
  const mk = (g, n) => { const i = new THREE.InstancedMesh(g, mat, n); i.setColorAt(0, c); i.receiveShadow = true; i.castShadow = false; i.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 4); group.add(i); return i; };
  const Y = new Float32Array((G + 1) ** 2), OK = new Uint8Array((G + 1) ** 2);
  const mk_ = mesh.mason?.geometry.attributes.uv1, soil = h => h && (h.object === terr || h.object === mesh.mason && mk_ && Math.abs(mk_.getX(h.face.a) - 5) < .3); // 地面か、河原の石張り(水際の石の上は流れの地図で除く)
  function build(ix, iz, top) {
    const x0 = ix * S, z0 = iz * S, px0 = Math.floor(x0 - CORE.x0), pz0 = Math.floor(z0 - CORE.z0); if (px0 < 1 || pz0 < 1 || px0 + S >= W - 1 || pz0 + S >= H - 1) return null;
    { let any = false; for (let i = 0; i <= S && !any; i++) for (let j = 0; j <= S; j++) { const k = ((pz0 + j) * W + px0 + i) * 7; if (A[k + 1] > 62 || A[k + 4] < 251) { any = true; break; } } if (!any) return null; }
    let nk = 0, y0 = 0; for (let j = 0; j <= G; j++) for (let i = 0; i <= G; i++) { ray.far = 400; ray.set(o.set(x0 + i * S / G, top, z0 + j * S / G), D); const h = ray.intersectObjects(tops, false)[0], k = j * (G + 1) + i; OK[k] = soil(h) ? 1 : 0; if (OK[k]) { Y[k] = h.point.y; nk++; y0 += h.point.y; } } if (!nk) return null; y0 /= nk;
    const t = pool.pop() || { g: mk(T, N), w: mk(Wd, WN) }; let n = 0, wn = 0; sd = (Math.abs(ix * 7349 + iz * 9151) % 2147483000) + 17; rnd(); rnd();
    for (let k = 0; k < N + WN; k++) {
      const u = rnd() * G, v = rnd() * G, r1 = rnd(), r2 = rnd(), r3 = rnd(), r4 = rnd(), i = u | 0, j = v | 0, a0 = j * (G + 1) + i, ids = [a0, a0 + 1, a0 + G + 1, a0 + G + 2]; let cn = 0, sy = 0, lo = 1e9, hi = -1e9; for (const d of ids) if (OK[d]) { cn++; sy += Y[d]; lo = Math.min(lo, Y[d]); hi = Math.max(hi, Y[d]); } if (!cn || hi - lo > 1.9) continue; const av = sy / cn, f = u - i, w = v - j, H4 = ids.map(d => OK[d] ? Y[d] : av), y0_ = mix(mix(H4[0], H4[1], f), mix(H4[2], H4[3], f), w);
      let y = y0_; const x = x0 + u * S / G, z = z0 + v * S / G, blk = no[Math.floor((z - CORE.z0) * 2) * 2880 + Math.floor((x - CORE.x0) * 2)], p = (Math.floor(z - CORE.z0) * W + Math.floor(x - CORE.x0)) * 7, kg = A[p + 1] / 255, kb = A[p + 2] / 255, n1r = nz(x, z, .021, 0), n1g = nz(x, z, .021, 1), n2r = nz(x, z, .23, 0), n2g = nz(x, z, .23, 1), n3r = nz(x, z, 1.7, 0), n3g = nz(x, z, 1.7, 1), lum = Math.max(0, Math.min(1, (kb - .12) * 3.2)), edge = (A[p + 5] - 128) * .08;
      if (blk) continue; let gr = ss(.34, .62, kg + (n2r - .5) * .5 + (n3g - .5) * .22); const b0 = A[p + 3] / 255, flat = hi - lo < .1, pv = flat ? ss(.22, .45, b0) * (1 - gr * .85) : 0; gr *= 1 - pv;
      let k1 = Math.max(0, Math.min(1, n2r * .6 + lum * .7 - .1)), dr = ss(.5, .75, n1g + .25 * (n3r - .5)) * lum * .7, cr = mix(mix(.030, .098, k1), .15, dr), cg = mix(mix(.052, .125, k1), .135, dr), cb = mix(mix(.015, .036, k1), .058, dr), tall = .7 + .9 * n2g;
      const fw = (A[p + 4] / 255 * 2 - 1) * 31.9; if (fw > -2 && fw < 31) { const rb = ss(-245, -225, x) * (1 - ss(330, 360, x)) * (x < -60 && z > 270 ? 0 : 1), rs = rb * (1 - ss(-6, 14, x)), cw = (1 - ss(mix(mix(6, 3.5, rb), 1, rs), mix(mix(8.5, 4.7, rb), 2.3, rs), fw + (n2r - .5) * mix(5, 1, rb))); if (cw > .3) continue; const gw = Math.max((1 - ss(20, 31, fw)) * ss(.2, .5, n1g * .5 + n2r * .7) * (1 - pv), rb * (1 - ss(17, 24, fw)) * (1 - pv) * .9) * .85, gd = rb * (1 - ss(.40, .62, n1r * .55 + n2g * .45)) * .85, t2 = Math.min(1, n2g * .7 + n3r * .5); cr = mix(cr, mix(mix(.045, .13, t2), .20, gd), gw); cg = mix(cg, mix(mix(.07, .155, t2), .17, gd), gw); cb = mix(cb, mix(mix(.018, .05, t2), .072, gd), gw); gr = Math.max(gr, gw); }
      if (gr < .12 + r1 * .75) continue; if (cn < 4) { ray.far = 400; ray.set(o.set(x, top, z), D); const h = ray.intersectObjects(tops, false)[0]; if (!soil(h)) continue; y = h.point.y; } // 道の際は1株ずつ確かめる
      if (edge > -1.4 && edge < .3) tall *= 1.25; const yd = 1 - ss(30, 40, Math.hypot(x + 10, z - 318)); if (yd > 0) { if (r3 < yd * .45) continue; tall *= 1 - .75 * yd; } /* 早雲寺の境内は手入れされた低い草 */ const sc = (.13 * (1 - .45 * yd) + .15 * r2 * tall) * (.55 + .45 * gr) * (r3 > .97 ? 1.7 : 1), l = 1.5 * (.78 + .45 * r4); e.set((r3 - .5) * .3, r4 * 6.283, (r1 - .5) * .3); q.setFromEuler(e);
      if (k < N) { m.compose(o.set(x, y - .012, z), q, s.set(sc * 1.25, sc, sc * 1.25)); t.g.setMatrixAt(n, m); t.g.setColorAt(n++, c.setRGB(cr * l, cg * l, cb * l)); } else { m.compose(o.set(x, y - .005, z), q, s.setScalar(.12 + .13 * r2)); t.w.setMatrixAt(wn, m); t.w.setColorAt(wn++, c.setRGB(cr * .5 + .025, cg * .6 + .05, cb * .6 + .012)); }
    }
    for (const [i, k] of [[t.g, n], [t.w, wn]]) { i.userData.n = k; i.count = k; i.visible = k > 0; i.boundingSphere.center.set(x0 + S / 2, y0, z0 + S / 2); i.boundingSphere.radius = 4 + Math.abs(y0 - Y[0]) * (OK[0] ? 1 : 0); i.instanceMatrix.needsUpdate = i.instanceColor.needsUpdate = true; } return t;
  }
  const at = new THREE.Vector3(1e9, 0, 0); let todo = [];
  return { group, tiles, get left() { return todo.length; }, update(p, alt) {
    group.visible = alt < R * .8; if (!group.visible) return;
    if (at.distanceTo(p) > 1) { at.copy(p); const cx = Math.floor(p.x / S), cz = Math.floor(p.z / S), r = Math.ceil(R / S), d = (i, j) => Math.hypot((i + .5) * S - p.x, (j + .5) * S - p.z); for (const [k, t] of tiles) { if (d(t.i, t.j) > R + S * 1.6) { tiles.delete(k); if (t.t) { t.t.g.visible = t.t.w.visible = false; pool.push(t.t); } } } todo = []; for (let i = cx - r; i <= cx + r; i++) for (let j = cz - r; j <= cz + r; j++) { const l = d(i, j); if (l < R + S * .4 && !tiles.has(i + ',' + j)) todo.push([l, i, j]); } todo.sort((a, b) => b[0] - a[0]); }
    for (const t of tiles.values()) if (t.t) { const g = t.t.g, d = Math.max(0, Math.hypot((t.i + .5) * S - p.x, (t.j + .5) * S - p.z) - S * .7), f = d < NR ? 1 : Math.max(.22, 1 - (d - NR) / (R - NR) * 1.15); g.count = Math.ceil(g.userData.n * f); }
    const t0 = performance.now(); while (todo.length && performance.now() - t0 < MS) { const [, i, j] = todo.pop(); tiles.set(i + ',' + j, { i, j, t: build(i, j, ctl.groundY + 45) }); }
  } };
}
