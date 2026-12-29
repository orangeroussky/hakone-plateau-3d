import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { patch, U, CORE } from './shared.js';
let seed = 5; const R = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const canvas = (w, h = w) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
export const glowTex = (() => { let t; return () => { if (t) return t; const [c, g] = canvas(128), r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.18, 'rgba(255,255,255,.5)'); r.addColorStop(.5, 'rgba(255,255,255,.12)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); return t = new THREE.CanvasTexture(c); }; })();

function leafTex() { const [c, g] = canvas(256); g.clearRect(0, 0, 256, 256);
  for (let i = 0; i < 230; i++) { const a = R() * 6.28, d = Math.sqrt(R()) * 104, x = 128 + Math.cos(a) * d, y = 128 + Math.sin(a) * d, v = 120 + R() * 135; g.fillStyle = `rgb(${v * .93},${v},${v * .8})`; g.save(); g.translate(x, y); g.rotate(R() * 6.28); g.beginPath(); g.ellipse(0, 0, 13 + R() * 7, 5 + R() * 4, 0, 0, 6.3); g.fill(); g.restore(); }
  g.fillStyle = '#7d6a58'; g.fillRect(0, 0, 18, 18); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
function nearGeo() { const G = [];
  for (let i = 0; i < 46; i++) { const y = R() * 2 - 1, f = R() * 6.28, q = Math.sqrt(1 - y * y), rad = .72 + R() * .3, n = new THREE.Vector3(q * Math.cos(f), y, q * Math.sin(f)), p = new THREE.PlaneGeometry(.3, .3); p.rotateZ(R() * 6); const o = new THREE.Object3D(); o.lookAt(n.clone().add(new THREE.Vector3(R() - .5, R() - .5, R() - .5).multiplyScalar(1.5))); o.position.set(n.x * .25 * rad, .62 + n.y * .33 * rad, n.z * .25 * rad); o.updateMatrix(); p.applyMatrix4(o.matrix);
    const N = p.attributes.normal, P = p.attributes.position; for (let k = 0; k < 4; k++) { const v = new THREE.Vector3(P.getX(k) * 1.4, (P.getY(k) - .55), P.getZ(k) * 1.4).normalize(); v.y = v.y * .8 + .25; v.normalize(); N.setXYZ(k, v.x, v.y, v.z); } G.push(p); }
  const t = new THREE.CylinderGeometry(.012, .026, .55, 6, 1, true); t.translate(0, .24, 0); const uv = t.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, .03, .97); G.push(t); return mergeGeometries(G); }
function blob(detail) { const g = new THREE.IcosahedronGeometry(1, detail), p = g.attributes.position, n = g.attributes.normal; for (let i = 0; i < p.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(p, i).normalize(), k = 1 + .2 * Math.sin(v.x * 5 + v.y * 4) * Math.cos(v.z * 5 - v.y * 3) + .12 * Math.sin(v.x * 11 + 1) * Math.sin(v.y * 9) * Math.cos(v.z * 12); n.setXYZ(i, v.x, v.y * .8 + .2, v.z); p.setXYZ(i, v.x * .36 * k, .58 + v.y * .42 * k, v.z * .36 * k); } g.deleteAttribute('uv'); return g; }

export class Trees {
  constructor(scene, buf) {
    const a = new Int16Array(buf), n = this.n = a.length / 8; this.a = a; const m = new THREE.Matrix4(), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), c = new THREE.Color(); this.mat = []; this.col = []; const chunks = new Map(), S = 150;
    for (let i = 0; i < n; i++) { const [x, y, z, h, hue, r, g, b] = a.subarray(i * 8, i * 8 + 8), H = h / 10; const kind = hue < 34 ? 1 : 0; q.setFromAxisAngle(Y, hue * 1.7); this.mat.push(new THREE.Matrix4().compose(new THREE.Vector3(x / 10, y / 10 - .25, z / 10), q, new THREE.Vector3(H * (kind ? .82 : 1.15), H * (kind ? 1.35 : 1), H * (kind ? .82 : 1.15))));
      c.setRGB(r / 255, g / 255, b / 255, THREE.SRGBColorSpace); const l = c.r * .3 + c.g * .6 + c.b * .1 + .003, k = (.045 + Math.min(l, .12) * .55) / l; c.multiplyScalar(k); c.lerp(new THREE.Color(kind ? .022 : .075, kind ? .052 : .098, kind ? .022 : .024), .5); c.multiplyScalar(.85 + (hue % 10) * .035); this.col.push(c.clone());
      const key = Math.floor(x / 10 / S) + ',' + Math.floor(z / 10 / S); (chunks.get(key) || chunks.set(key, []).get(key)).push(i); }
    const hi = blob(2), lo = blob(1), far = blob(0); this.g = [hi, lo, far];
    this.farMat = patch(new THREE.MeshStandardMaterial({ roughness: .95, envMapIntensity: .8 }), 'treefar', { vPars: 'varying float vTY;', vert: 'vTY=position.y;vec3 ip=instanceMatrix[3].xyz;float hid=step(distance(ip.xz,uNear.xy),uNear.z);float kn=step(1.45,length(instanceMatrix[1].xyz)/length(instanceMatrix[0].xyz));transformed.xz*=mix(1.,clamp(1.25-position.y,.06,1.),kn);{vec3 w=position*9.+ip;transformed+=vec3(sin(w.y+w.z*1.3),sin(w.x*1.2+w.z)*.6,cos(w.x+w.y*1.1))*.045;}transformed*=1.-hid;',
      color: 'vec4 a=nz(vWP.xz*.16+vWP.y*.11),b=nz(vWP.xy*.55+vWP.z*.31);diffuseColor.rgb*=mix(.32,1.25,smoothstep(.1,.95,vTY))*(.12+1.75*mix(a.g,b.g,.55));', normal: '{vec4 q=nz(vWP.xz*.3+vWP.y*.27);normal=normalize(normal+vec3(q.ba-.5,0.)*4.2);}', emis: 'totalEmissiveRadiance+=diffuseColor.rgb*lampGlow(vTY*9.)*1.6;', pars: 'varying float vTY;' });
    this.chunks = [...chunks.values()].map(ids => { const im = new THREE.InstancedMesh(lo, this.farMat, ids.length); ids.forEach((i, k) => { im.setMatrixAt(k, this.mat[i]); im.setColorAt(k, this.col[i]); }); im.computeBoundingSphere(); im.receiveShadow = true; scene.add(im); return im; });
    const nm = patch(new THREE.MeshStandardMaterial({ map: leafTex(), alphaTest: .42, side: THREE.DoubleSide, roughness: .85, envMapIntensity: .75 }), 'treenear', { vPars: 'varying float vTY;', vert: 'vTY=position.y;{vec3 ip=instanceMatrix[3].xyz;transformed.xz+=vec2(sin(uTime*1.3+ip.x+position.y*6.),cos(uTime*1.1+ip.z+position.x*7.))*.006*position.y;}', pars: 'varying float vTY;', color: 'diffuseColor.rgb*=1.75*mix(.42,1.2,smoothstep(.25,.95,vTY));', normal: 'if(!gl_FrontFacing)normal=-normal;', emis: 'totalEmissiveRadiance+=diffuseColor.rgb*lampGlow(vTY*9.)*1.6;' });
    this.near = new THREE.InstancedMesh(nearGeo(), nm, 1500); this.near.castShadow = this.near.receiveShadow = true; this.near.frustumCulled = false; this.near.count = 0; this.near.setColorAt(0, c); scene.add(this.near); this.at = new THREE.Vector2(1e9, 0);
  }
  update(p, groundH) { const v = new THREE.Vector3();
    for (const c of this.chunks) { const d = v.copy(c.boundingSphere.center).distanceTo(p) - 90; c.geometry = this.g[d < 160 ? 0 : d < 480 ? 1 : 2]; }
    const rad = groundH > 90 ? 0 : 105; if (Math.hypot(p.x - this.at.x, p.z - this.at.y) < 9 && rad === U.uNear.value.z) return false; this.at.set(p.x, p.z); let k = 0, ok = rad; const a = this.a;
    if (rad) for (let i = 0; i < this.n; i++) { const dx = this.mat[i].elements[12] - p.x, dz = this.mat[i].elements[14] - p.z; if (dx * dx + dz * dz <= rad * rad && k < 1500) { this.near.setMatrixAt(k, this.mat[i]); this.near.setColorAt(k++, this.col[i]); } }
    this.near.count = k; this.near.instanceMatrix.needsUpdate = this.near.instanceColor.needsUpdate = true; U.uNear.value.set(p.x, p.z, ok, 0); return true; }
}

export class Lamps {
  constructor(scene, s, goal) {
    // 街灯の光だまりを1枚のテクスチャに焼き、全材質から参照する
    const [c, g] = canvas(1024); g.fillStyle = '#000'; g.fillRect(0, 0, 1024, 1024); g.globalCompositeOperation = 'lighter'; const X = x => (x - CORE.x0) / CORE.w * 1024, Z = z => (z - CORE.z0) / CORE.h * 1024;
    const spot = (x, z, r, a) => { const q = g.createRadialGradient(X(x), Z(z), 0, X(x), Z(z), r * .87); for (let i = 0; i <= 8; i++) q.addColorStop(i / 8, `rgba(255,255,255,${a * (1 - i / 8) ** 2})`); g.fillStyle = q; g.fillRect(X(x) - r, Z(z) - r, 2 * r, 2 * r); };
    s.lamps.forEach(l => spot(l[0], l[2], 17, .8)); s.lanterns.forEach(l => spot(l[0], l[2], 8, .55)); s.buildings.forEach(b => spot(b[0], b[2], 24, .09)); spot(goal[0], goal[2], 45, .1);
    const t = new THREE.CanvasTexture(c); t.flipY = false; U.uLight.value = t;
    const P = [...s.lamps.map(l => new THREE.Vector3(l[0] + Math.cos(l[3]) * .9, l[1] + 4.55, l[2] - Math.sin(l[3]) * .9)), ...s.lanterns.map(l => new THREE.Vector3(l[0], l[1] + .62, l[2]))]; this.P = P;
    const pole = mergeGeometries([new THREE.CylinderGeometry(.045, .07, 4.7, 6).translate(0, 2.35, 0), new THREE.CylinderGeometry(.03, .03, .95, 5).rotateZ(Math.PI / 2).translate(.45, 4.68, 0), new THREE.CylinderGeometry(.16, .22, .08, 8).translate(.9, 4.72, 0)]), bulb = new THREE.SphereGeometry(.15, 8, 6).translate(.9, 4.6, 0), M = new THREE.Matrix4(), Y = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1), Q = new THREE.Quaternion();
    const dark = patch(new THREE.MeshStandardMaterial({ color: 0x2b2a28, roughness: .5, metalness: .6 }), 'pole'), glow = patch(new THREE.MeshStandardMaterial({ color: 0xe8dcc6, roughness: .5 }), 'bulb', { emis: 'totalEmissiveRadiance+=vec3(1.,.6,.27)*uNight*5.;' }), paper = patch(new THREE.MeshStandardMaterial({ color: 0xe9dcc0, roughness: .8 }), 'paper', { emis: 'totalEmissiveRadiance+=vec3(1.,.5,.18)*uNight*(1.5+.25*sin(uTime*2.+vWP.x));' });
    const inst = (geo, mat, list, f) => { const im = new THREE.InstancedMesh(geo, mat, list.length); list.forEach((l, i) => im.setMatrixAt(i, f(l))); im.castShadow = true; im.computeBoundingSphere(); scene.add(im); };
    const fl = l => M.compose(new THREE.Vector3(l[0], l[1], l[2]), Q.setFromAxisAngle(Y, l[3]), one); inst(pole, dark, s.lamps, fl); inst(bulb, glow, s.lamps, fl);
    const fn = l => M.compose(new THREE.Vector3(l[0], l[1], l[2]), Q.identity(), one); inst(new THREE.BoxGeometry(.3, .62, .3).translate(0, .5, 0), paper, s.lanterns, fn); inst(mergeGeometries([new THREE.BoxGeometry(.38, .2, .38).translate(0, .1, 0), new THREE.BoxGeometry(.42, .06, .42).translate(0, .84, 0)]), dark, s.lanterns, fn);
    const pg = new THREE.BufferGeometry().setFromPoints(P); pg.setAttribute('s', new THREE.BufferAttribute(new Float32Array(P.map((_, i) => i < s.lamps.length ? 3.4 : 1.7)), 1));
    this.gm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uNight: U.uNight, m: { value: glowTex() }, h: { value: 900 }, fd: U.uFogD }, vertexShader: 'attribute float s;uniform float h,uNight,fd;varying float v;void main(){vec4 p=modelViewMatrix*vec4(position,1.);float j=fract(position.x*.37+position.z*.71);v=smoothstep(j*.7,j*.7+.3,uNight)*exp(-pow(fd*-p.z,1.35))*.85;gl_Position=projectionMatrix*p;gl_PointSize=clamp(s*h/-p.z,3.,260.);}', fragmentShader: 'uniform sampler2D m;varying float v;void main(){if(v<.01)discard;gl_FragColor=vec4(vec3(1.,.56,.24),texture2D(m,gl_PointCoord).a*v);\n#include <colorspace_fragment>\n}' });
    const pts = new THREE.Points(pg, this.gm); pts.frustumCulled = false; pts.renderOrder = 4; scene.add(pts);
    this.pl = Array.from({ length: 4 }, () => { const l = new THREE.PointLight(0xff9a4a, 0, 24, 1.8); scene.add(l); return l; }); this.at = new THREE.Vector3(1e9, 0, 0);
  }
  update(p) { // 近くの4灯だけ本物のポイントライトにする
    if (p.distanceTo(this.at) > 3) { this.at.copy(p); this.best = this.P.map(q => [q.distanceToSquared(p), q]).sort((a, b) => a[0] - b[0]).slice(0, 4); }
    this.pl.forEach((l, i) => { const [d, q] = this.best[i]; l.position.copy(q); l.intensity = 9 * U.uNight.value * Math.max(0, 1 - Math.sqrt(d) / 60); }); }
}

export function makeGoal(scene, loc) {
  const G = new THREE.Group(), b = loc.goal.building, top = loc.goal.roofY; G.position.set(b[0], 0, b[2]);
  const beam = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.5, 90, 24, 1, true).translate(0, top + 49, 0), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { t: U.uTime, n: U.uNight }, vertexShader: 'varying vec2 u;varying float f;void main(){u=uv;vec4 p=modelViewMatrix*vec4(position,1.);f=abs(normalize(normalMatrix*normal).z);gl_Position=projectionMatrix*p;}', fragmentShader: 'varying vec2 u;varying float f;uniform float t,n;void main(){float a=pow(1.-u.y,1.6)*f*f*(.8+.2*sin(t*1.6-u.y*9.));gl_FragColor=vec4(1.,.76,.42,a*mix(.75,.42,n));\n#include <colorspace_fragment>\n}' })); beam.renderOrder = 5;
  const ring = new THREE.Mesh(new THREE.TorusGeometry(2.6, .13, 8, 48).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xffcf86, toneMapped: false })); ring.position.y = top + 5;
  const [c, g] = canvas(512, 160); g.fillStyle = 'rgba(24,20,17,.82)'; g.beginPath(); g.roundRect(16, 16, 480, 104, 26); g.fill(); g.beginPath(); g.moveTo(236, 118); g.lineTo(256, 146); g.lineTo(276, 118); g.fill(); g.strokeStyle = '#ffcf86'; g.lineWidth = 3; g.beginPath(); g.roundRect(20, 20, 472, 96, 23); g.stroke(); g.fillStyle = '#fff3dd'; g.font = '600 54px "Noto Serif JP","Yu Mincho",serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('月の宿 紗ら', 256, 70); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const label = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, depthTest: false, depthWrite: false, sizeAttenuation: false, toneMapped: false })); label.scale.set(.26, .081, 1); label.center.set(.5, .08); label.position.y = top + 7; label.renderOrder = 10; G.add(beam, ring, label); scene.add(G);
  // 駅から宿までの道しるべ
  const pts = loc.route.slice(2, -1), im = new THREE.InstancedMesh(new THREE.CircleGeometry(.17, 14).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -12, uniforms: { t: U.uTime, e: { value: 1 } }, vertexShader: 'varying float a;uniform float t;void main(){vec4 p=modelViewMatrix*instanceMatrix*vec4(position,1.);float i=float(gl_InstanceID);a=(.32+.6*pow(.5+.5*sin(i*.35-t*2.2),6.))*smoothstep(170.,60.,-p.z);gl_Position=projectionMatrix*p;}', fragmentShader: 'varying float a;void main(){gl_FragColor=vec4(1.,.74,.36,a);\n#include <colorspace_fragment>\n}' }), pts.length); const m = new THREE.Matrix4(); pts.forEach((p, i) => im.setMatrixAt(i, m.makeTranslation(p[0], p[1] + .09, p[2]))); im.frustumCulled = false; im.renderOrder = 3; scene.add(im);
  return { ring, label };
}

/** 看板: 文字を1枚のテクスチャに描き、全看板を1メッシュにまとめる */
export function makeSigns(scene, list) {
  const W = 2048, [c, g] = canvas(W, W), P = [], N = [], T = [], I = [], ST = [['#f3ecdc', '#2a1a12'], ['#3a1d12', '#f6e6c4'], ['#1d3a2c', '#f2efe2'], ['#8e1f16', '#fff4dc'], ['#f7f5ee', '#1c2f55'], 0, 0, 0, ['#17110d', '#f2ddb0'], [null, '#1e1a16'], ['#1b1a19', '#f4f1e8']]; let x = 0, y = 0, row = 0;
  g.clearRect(0, 0, W, W); g.textAlign = 'center'; g.textBaseline = 'middle';
  for (const [raw, px, py, pz, yaw, w, h, st] of list) {
    const vert = raw[0] === '|', s = vert ? raw.slice(1) : raw, [bg, fg] = ST[st], sc = Math.min(st === 9 ? 80 : 58, 380 / Math.max(w, h)), tw = Math.ceil(w * sc), th = Math.ceil(h * sc); if (x + tw + 4 > W) { x = 0; y += row + 4; row = 0; } if (y + th > W) break; row = Math.max(row, th);
    if (bg) { g.fillStyle = bg; g.fillRect(x, y, tw, th); g.strokeStyle = fg; g.globalAlpha = .55; g.lineWidth = 1.5; g.strokeRect(x + 2, y + 2, tw - 4, th - 4); g.globalAlpha = 1; } g.fillStyle = fg; const F = k => g.font = `700 ${k}px "Yu Mincho","Noto Serif JP","Noto Serif CJK JP",serif`;
    if (vert) { const k = Math.min(tw * .78, th / (s.length + .4)); F(k); [...s].forEach((ch, i) => { const rot = 'ー〜～（）()'.includes(ch); g.save(); g.translate(x + tw / 2, y + th / 2 + (i - (s.length - 1) / 2) * (th / (s.length + .2))); if (rot) g.rotate(Math.PI / 2); g.fillText(ch, 0, 0); g.restore(); }); } else { F(Math.min(th * .72, tw * .92 / s.length)); g.fillText(s, x + tw / 2, y + th / 2 + 1, tw * .94); }
    const b = P.length / 3, cx = Math.cos(yaw), sn = Math.sin(yaw); for (const [u, v] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { const a = (u - .5) * w; P.push(px + cx * a, py + (v - .5) * h, pz - sn * a); N.push(sn, 0, cx); T.push((x + u * tw) / W, 1 - (y + (1 - v) * th) / W); } I.push(b, b + 1, b + 2, b, b + 2, b + 3); x += tw + 4;
  }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); G.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); G.setIndex(I);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const m = new THREE.Mesh(G, patch(new THREE.MeshStandardMaterial({ map: t, alphaTest: .35, roughness: .6, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), 'sign', { emis: 'totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.8,.55)*uNight*.75;' })); m.receiveShadow = true; scene.add(m); return m;
}
