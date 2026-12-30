import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { U } from './shared.js';
import { HQ } from './quality.js';
const D = Math.PI / 180, LAT = 35.23 * D, DEC = -3.1 * D; // 10月1日ごろの太陽
const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
/** 箱根での太陽方向。日本標準時→地方視太陽時は +26分 (経度差16分 + 均時差10分) */
export function sunDir(t, out = new THREE.Vector3()) {
  const H = (t + .44 - 12) * 15 * D, e = -Math.cos(DEC) * Math.sin(H), n = Math.sin(DEC) * Math.cos(LAT) - Math.cos(DEC) * Math.sin(LAT) * Math.cos(H), u = Math.sin(DEC) * Math.sin(LAT) + Math.cos(DEC) * Math.cos(LAT) * Math.cos(H);
  return out.set(e, u, -n);
}
const ramp = (stops, x) => { for (let i = 1; i < stops.length; i++) if (x <= stops[i][0]) { const [a, p] = stops[i - 1], [b, q] = stops[i], k = Math.max(0, (x - a) / (b - a)); return p.map((v, j) => v + (q[j] - v) * k); } return stops.at(-1)[1]; };

export class Atmosphere {
  constructor(renderer, scene) {
    this.r = renderer; this.scene = scene; this.sun = new THREE.Vector3(); this.moon = new THREE.Vector3(-.35, .62, .55).normalize(); this.lightDir = new THREE.Vector3(); this.last = -1e9; this.rain = 0; this.dirty = true;
    const sky = this.sky = new Sky(); const sm = sky.material; sm.uniforms.ov = this.ov = { value: new THREE.Vector4() }; sm.uniforms.uNoise = U.uNoise; sm.fragmentShader = sm.fragmentShader.replace('void main() {', 'uniform vec4 ov;uniform sampler2D uNoise;void main() {').replace('#include <tonemapping_fragment>', '{vec3 q=normalize(vWorldPosition-cameraPosition);float e=max(q.y,0.);vec2 p=q.xz/(e+.22);float c=texture2D(uNoise,p*.045+time*.0008).r*.65+texture2D(uNoise,p*.13-time*.0011).r*.35;gl_FragColor.rgb=mix(gl_FragColor.rgb,ov.rgb*(.74+.52*c*smoothstep(.0,.25,e)+.22*(1.-smoothstep(.0,.25,e))),ov.w);}\n#include <tonemapping_fragment>'); const vis = new THREE.ShaderMaterial({ vertexShader: sm.vertexShader, fragmentShader: sm.fragmentShader, side: sm.side, depthWrite: false }); vis.uniforms = sm.uniforms; vis.fragmentShader = vis.fragmentShader.replace('#include <tonemapping_fragment>', '{float e=normalize(vWorldPosition-cameraPosition).y;gl_FragColor.rgb*=mix(1.,mix(.66,.96,ov.w),smoothstep(.0,.3,e));float l=dot(gl_FragColor.rgb,vec3(.3,.59,.11));gl_FragColor.rgb=max(vec3(0.),mix(vec3(l),gl_FragColor.rgb,.94));}\n#include <tonemapping_fragment>'); sky.scale.setScalar(9000); sky.frustumCulled = false; scene.add(sky); const u = this.u = sky.material.uniforms; u.mieDirectionalG.value = .82; u.cloudCoverage.value = .36; u.cloudDensity.value = .32; u.cloudElevation.value = .55;
    this.nightMat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, transparent: true, blending: THREE.AdditiveBlending, uniforms: { k: { value: 0 }, moon: { value: this.moon } },
      vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position.z=gl_Position.w*.99999;}',
      fragmentShader: `varying vec3 d;uniform float k;uniform vec3 moon;void main(){vec3 n=normalize(d);float h=max(n.y,0.);float m=max(dot(n,moon),0.);vec3 c=mix(vec3(.018,.026,.052),vec3(.004,.008,.024),pow(h,.45));c+=vec3(.02,.028,.04)*pow(m,24.)+vec3(.9,.92,.85)*smoothstep(.99988,.99992,m)*1.4;gl_FragColor=vec4(c*k,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
    const dome = this.dome = new THREE.Mesh(new THREE.SphereGeometry(4300, 32, 20), this.nightMat); dome.frustumCulled = false; dome.renderOrder = 1; scene.add(dome);
    this.makeStars();
    // 環境マップ用シーン: 空 + 夜空 + 地面の照り返し
    this.envScene = new THREE.Scene(); const s2 = new THREE.Mesh(sky.geometry, sky.material); s2.scale.setScalar(9000); s2.frustumCulled = false; const d2 = new THREE.Mesh(dome.geometry, this.nightMat); d2.renderOrder = 1;
    this.gnd = new THREE.Mesh(new THREE.CircleGeometry(3000, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial()); this.gnd.position.y = -30; this.veil = new THREE.Mesh(dome.geometry, new THREE.MeshBasicMaterial({ side: THREE.BackSide, transparent: true, opacity: .5, depthWrite: false })); this.veil.renderOrder = 2; sky.material = vis; this.envScene.add(s2, d2, this.gnd, this.veil);
    this.pm = new THREE.PMREMGenerator(renderer); this.probe = new THREE.WebGLRenderTarget(8, 4, { type: THREE.HalfFloatType, depthBuffer: false }); this.pc = new THREE.PerspectiveCamera(9, 2, 1, 20000); this.buf = [new Uint16Array(128), new Uint16Array(128)]; this.fc = new THREE.Color(); this.fs = new THREE.Color();
    this.light = new THREE.DirectionalLight(0xffffff, 3); const sh = this.light.shadow; this.light.castShadow = true; sh.mapSize.setScalar(HQ ? 4096 : 2048); sh.radius = 2.6; sh.autoUpdate = false; sh.bias = -.0004; scene.add(this.light, this.light.target); this.focus = new THREE.Vector3(1e9, 0, 0); this.half = 0; this.set(15.5);
  }
  makeStars() {
    const n = 3200, p = new Float32Array(n * 3), a = new Float32Array(n * 2), c = new Float32Array(n * 3); let s = 9; const R = () => (s = s * 16807 % 2147483647) / 2147483647;
    for (let i = 0; i < n; i++) { let z = R() * 2 - 1, f = R() * 6.283; if (i % 3 === 0) z = (R() + R() + R() - 1.5) * .22; const q = Math.sqrt(1 - z * z), v = new THREE.Vector3(q * Math.cos(f), z, q * Math.sin(f)); if (i % 3 === 0) v.applyAxisAngle(new THREE.Vector3(1, 0, .4).normalize(), 1.05); v.toArray(p, i * 3); a[i * 2] = i % 3 === 0 ? .5 + R() * .5 : .7 + 2.3 * Math.pow(R(), 5); a[i * 2 + 1] = R() * 6.28; const w = R(); c.set(w < .2 ? [1, .8, .62] : w < .6 ? [1, .97, .92] : [.75, .85, 1], i * 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('a', new THREE.BufferAttribute(a, 2)); g.setAttribute('c', new THREE.BufferAttribute(c, 3));
    this.starMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { k: { value: 0 }, t: U.uTime, px: { value: 1 } },
      vertexShader: 'attribute vec2 a;attribute vec3 c;uniform float k,t,px;varying vec4 v;void main(){vec4 w=modelMatrix*vec4(position*4200.,1.);float h=normalize(w.xyz-cameraPosition).y;v=vec4(c,k*min(a.x,1.6)*smoothstep(.02,.3,h)*(.78+.22*sin(t*2.6+a.y*9.)));gl_Position=projectionMatrix*viewMatrix*w;gl_Position.z=gl_Position.w*.9999;gl_PointSize=(1.1+a.x*.75)*px;}',
      fragmentShader: 'varying vec4 v;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(v.rgb,v.a*smoothstep(.5,.08,d));\n#include <colorspace_fragment>\n}' });
    this.stars = new THREE.Points(g, this.starMat); this.stars.frustumCulled = false; this.stars.renderOrder = 2; this.scene.add(this.stars);
  }
  set(t) {
    this.t = t; sunDir(t, this.sun); const alt = Math.asin(this.sun.y) / D, gold = 1 - ss(3, 24, alt), u = this.u; U.uSun.value.copy(this.sun); this.alt = alt; this.dirty = true;
    u.sunPosition.value.copy(this.sun); u.rayleigh.value = .85 + 1.35 * gold; u.mieCoefficient.value = .0035 + .005 * gold; u.cloudCoverage.value = .36 + .08 * gold;
    const [cr, cg, cb, ci] = ramp([[-1.2, [1, .22, .06, 0]], [1.5, [1, .33, .1, 1.5]], [6, [1, .52, .24, 2.7]], [14, [1, .76, .52, 4.1]], [28, [1, .91, .78, 5.0]], [55, [1, .96, .9, 5.4]]], alt);
    const day = alt > -1.2, moon = ss(-6, -11, alt) * 0 + (1 - ss(-11, -5, alt)); this.lightDir.copy(day ? this.sun : this.moon); if (day && this.lightDir.y < .02) this.lightDir.setY(.02).normalize();
    this.light.color.setRGB(...(day ? [cr, cg, cb] : [.5, .66, 1])); this.light.intensity = day ? ci : .6 * moon;
    const dark = 1 - ss(-13, -3, alt); this.nightMat.uniforms.k.value = dark; this.starMat.uniforms.k.value = 1 - ss(-12, -5, alt); this.stars.visible = this.starMat.uniforms.k.value > .01; this.dome.visible = dark > .001;
    this.stars.quaternion.setFromAxisAngle(new THREE.Vector3(0, Math.sin(LAT), -Math.cos(LAT)), -(t / 24) * Math.PI * 2);
    this.r.toneMappingExposure = ramp([[-14, [1.12]], [-6, [1.25]], [-1, [1.3]], [3, [1.05]], [8, [.72]], [25, [.5]], [50, [.45]]], alt)[0]; this.scene.environmentIntensity = ramp([[-12, [2.6]], [-3, [2.0]], [4, [1.5]], [14, [.92]], [30, [.72]]], alt)[0];
    U.uNight.value = t > 12 ? ss(17.2, 18.1, t) : 1 - ss(5.1, 5.85, t); const lt = t < 12 ? t + 24 : t; U.uLit.value = ramp([[17, [.42]], [20, [.58]], [22.5, [.46]], [25, [.2]], [28, [.13]], [30, [.3]]], lt)[0];
    U.uFogD.value = ramp([[-10, [.00042]], [2, [.00058]], [20, [.00028]], [50, [.00015]]], alt)[0]; if (t !== this.st || !this.rain) { this.light.shadow.needsUpdate = true; this.st = t; }
    const w = this.rain, x = this.r.toneMappingExposure, l = ramp([[-13, [.034]], [-6, [.075]], [-1, [.30]], [5, [.62]], [18, [.86]], [40, [.95]]], alt)[0] / x; this.ov.value.set(l * .965, l * .99, l * 1.03, w);
    if (w) { this.light.intensity *= 1 - .93 * w; this.light.color.lerp(new THREE.Color(1, 1, 1), w); this.nightMat.uniforms.k.value *= 1 - w; this.starMat.uniforms.k.value *= 1 - w; this.scene.environmentIntensity *= 1 + .12 * w; U.uFogD.value += w * (.0016 - U.uFogD.value); U.uLit.value = Math.min(1, U.uLit.value + .12 * w); }
  }
  probeSky() { // 地平線付近の空の色を読み取り、霧の色へ反映
    const r = this.r, tm = r.toneMapping, a = Math.atan2(this.sun.x, this.sun.z); r.toneMapping = THREE.NoToneMapping; this.u.showSunDisc.value = 0; const cov = this.u.cloudCoverage.value; this.u.cloudCoverage.value = 0;
    [0, 1].forEach(i => { const b = a + (i ? 1.9 : .35); this.pc.position.set(0, 0, 0); this.pc.lookAt(Math.sin(b), .085, Math.cos(b)); this.gnd.visible = this.veil.visible = false; r.setRenderTarget(this.probe); r.render(this.envScene, this.pc); r.readRenderTargetPixels(this.probe, 0, 0, 8, 4, this.buf[i]); const s = [0, 0, 0]; for (let k = 0; k < 32; k++) for (let c = 0; c < 3; c++) s[c] += THREE.DataUtils.fromHalfFloat(this.buf[i][k * 4 + c]) / 32; (i ? this.fc : this.fs).setRGB(...s); });
    this.gnd.visible = this.veil.visible = true; r.setRenderTarget(null); for (const c of [this.fc, this.fs]) { const l = c.r * .3 + c.g * .55 + c.b * .15; c.lerp(new THREE.Color(l, l, l), .28); } { const l = (this.fc.g + this.fs.g) * .55, d = Math.min(1, Math.max(0, this.alt / 20)); this.veil.material.color.setRGB(l * (1.02 + .08 * d), l, l * (1.04 - .1 * d)); } this.u.cloudCoverage.value = cov; r.toneMapping = tm; U.uFogC.value.copy(this.fc); U.uFogS.value.copy(this.fs); { const l = this.fc.g * .36; this.gnd.material.color.setRGB(l * 1.08, l, l * .86); }
  }
  update(now, cam, focus, half) {
    for (const o of [this.sky, this.dome, this.stars]) o.position.copy(cam.position); this.u.time.value = U.uTime.value;
    if (this.dirty && now - this.last > 110) { this.dirty = false; this.last = now; this.probeSky(); const old = this.env; this.env = this.pm.fromScene(this.envScene, 0, 1, 20000, { size: HQ ? 256 : 128 }); this.scene.environment = this.env.texture; old?.dispose(); this.u.showSunDisc.value = 1; }
    const L = this.light, sh = L.shadow;
    if (Math.abs(half - this.half) > this.half * .12 + 1) { this.half = half; const c = sh.camera; c.left = c.bottom = -half; c.right = c.top = half; c.near = 10; c.far = 4600; c.updateProjectionMatrix(); sh.normalBias = half * .0022; sh.needsUpdate = true; this.focus.x = 1e9; }
    if (focus.distanceTo(this.focus) > half * .07) { this.focus.copy(focus); sh.needsUpdate = true; }
    if (sh.needsUpdate) { const d = this.lightDir, x = new THREE.Vector3(0, 1, 0).cross(d).normalize(), y = d.clone().cross(x), tx = 2 * this.half / sh.mapSize.x, f = this.focus, a = Math.round(f.dot(x) / tx) * tx, b = Math.round(f.dot(y) / tx) * tx; L.target.position.copy(x).multiplyScalar(a).addScaledVector(y, b).addScaledVector(d, f.dot(d)); L.position.copy(L.target.position).addScaledVector(d, 2300); }
  }
}
