import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { computeBoundsTree, acceleratedRaycast } from 'three-mesh-bvh';
import { makeFalls } from './falls.js';
import { BASE, U, makeNoise } from './shared.js';
import { buildMaterials } from './materials.js';
import { Atmosphere } from './sky.js';
import { Trees, Lamps, makeGoal, makeSigns } from './scatter.js';
import { makeProps } from './props.js';
import { loadParts } from './parts.js';
import { makeWindows } from './windows.js';
import { Rain } from './rain.js';
import { Controls } from './controls.js';
import { HQ, switchQuality } from './quality.js';
THREE.BufferGeometry.prototype.computeBoundsTree = computeBoundsTree; THREE.Mesh.prototype.raycast = acceleratedRaycast;
const $ = s => document.querySelector(s), Q = new URLSearchParams(location.search);

async function start() {
  const canvas = $('#view'), renderer = new THREE.WebGLRenderer({ canvas, antialias: !HQ, powerPreference: 'high-performance' });
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  const prMax = HQ ? Math.min(devicePixelRatio, 2) : Math.min(devicePixelRatio, 1.75), prMin = HQ ? .7 : .85; let pr = prMax, post = null, extra = null; const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(65, 1, .15, 12000); U.uNoise.value = makeNoise();
  const draco = new DRACOLoader(), loader = new GLTFLoader().setDRACOLoader(draco), get = async (f, k) => { const r = await fetch(BASE + f); if (!r.ok) throw new Error(`${f} (${r.status})`); return r[k](); };
  const [gltf, loc, sc, tb, fac, sg, pd, parts] = await Promise.all([loader.loadAsync(BASE + 'hakone_yumoto.glb', e => { if (e.total) $('#bar').value = e.loaded / e.total * .85; }), get('locations.json', 'json'), get('scatter.json', 'json'), get('trees.bin', 'arrayBuffer'), get('facades.json', 'json'), get('signs.json', 'json'), get('props.json', 'json'), loadParts()]);
  U.uGoal.value.fromArray(loc.goal.building);
  { const d = new Float32Array(64 * 128 * 4); fac.forEach((q, i) => d.set([...q.slice(1, 4).map(v => v ** 1.35), q[0] + (q[8] || 0) * 32, ...q.slice(4, 7).map(v => v ** 1.2), q[7]], i * 8)); fac.forEach((q, i) => d.set(q.slice(9, 12).map(v => Math.min(1, v * 1.16) ** 2.2), 16384 + i * 4)); const t = new THREE.DataTexture(d, 64, 128, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; U.uFac.value = t; }
  { const t = await new THREE.TextureLoader().loadAsync(BASE + 'flow.png'); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; U.uFlow.value = t; }
  { const t = await new THREE.TextureLoader().loadAsync(BASE + 'ways.png'); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; U.uWays.value = t; }
  const src = {}, mesh = {}; gltf.scene.traverse(o => { if (o.isMesh) { src[o.material.name] = o.material; mesh[o.material.name] = o; } }); const M = buildMaterials(src);
  for (const [n, o] of Object.entries(mesh)) { if (!M[n]) throw new Error('材質がありません: ' + n); o.material = M[n]; o.receiveShadow = true; o.castShadow = !['road_asphalt', 'water', 'rail_steel', 'rail_ballast', 'bridge_deck', 'glass_rail', 'road_paint', 'sidewalk', 'lane'].includes(n); }
  scene.add(gltf.scene); gltf.scene.updateMatrixWorld(true); mesh.collider.visible = mesh.hall_floor.visible = false; const wall = [mesh.wall_window_emissive, mesh.collider], ground = ['terrain_core', 'terrain_outer', 'road_asphalt', 'bridge_deck', 'sidewalk', 'lane', 'rail_ballast', 'hall_floor'].map(n => mesh[n]); [...ground, ...wall].forEach(m => m.geometry.computeBoundsTree());
  $('#bar').value = .92;
  const atm = new Atmosphere(renderer, scene), trees = new Trees(scene, tb), lamps = new Lamps(scene, (sc.twins = [...pd.twin, ...(pd.lamp3 || []).map(l => Object.assign([...l], { river: 1 }))], sc.lamps = sc.lamps.filter(l => !sc.twins.some(t => Math.hypot(t[0] - l[0], t[2] - l[2]) < 14)), sc), loc.goal.building), props = makeProps(scene, pd, parts), wins = await makeWindows(scene), goal = (makeSigns(scene, sg), makeGoal(scene, loc)), ctl = new Controls(cam, canvas, ground, wall, loc.route);

  const falls = await makeFalls(scene, BASE, parts);
  const rain = new Rain(scene, [trees.near, ...trees.chunks, goal.ring, goal.label].filter(Boolean)), rb = $('#rain'), setRain = (v, now) => { rain.on = v; if (now) rain.k = v ? .999 : .001; rb.textContent = v ? '雨をやませる' : '雨を降らせる'; rb.setAttribute('aria-pressed', v); }; rb.addEventListener('click', () => setRain(!rain.on)); setRain(Q.get('rain') === '1', true);
  const label = t => t < 4.5 ? '深夜' : t < 6 ? '夜明け' : t < 10.5 ? '朝' : t < 14 ? '昼' : t < 16 ? '午後' : t < 18.25 ? '夕方' : t < 23.5 ? '夜' : '深夜';
  const slider = $('#time'), pres = [...document.querySelectorAll('#presets button')]; let tNow = 15.5, tTo = null;
  const show = t => { const m = Math.round(t * 60), h = Math.floor(m / 60); $('#clock').value = `${h}:${String(m % 60).padStart(2, '0')} ${label(t)}`; pres.forEach(b => b.classList.toggle('on', Math.abs(b.dataset.t - t) < .02)); };
  const setTime = t => { tNow = t; atm.set(t); show(t); }; slider.addEventListener('input', () => { tTo = null; setTime(+slider.value); }); pres.forEach(b => b.addEventListener('click', () => tTo = +b.dataset.t));
  const mode = $('#mode'), setMode = m => { ctl.setMode(m); mode.textContent = m === 'fly' ? '飛行モード' : '散歩モード'; $('#lift').hidden = m !== 'fly'; }; mode.addEventListener('click', () => setMode(ctl.mode === 'fly' ? 'walk' : 'fly'));
  const goStart = () => ctl.place(loc.start.position, loc.start.heading, .02), goGoal = () => { const b = loc.goal.face || loc.goal.building, p = loc.goal.view || loc.goal.position; ctl.place(p, Math.atan2(p[0] - b[0], p[2] - b[2]), .2); };
  const warp = f => { $('#fade').style.opacity = 1; setTimeout(() => { setMode('walk'); f(); $('#fade').style.opacity = 0; }, 300); }; $('#toStart').addEventListener('click', () => warp(goStart)); $('#toGoal').addEventListener('click', () => warp(goGoal)); $('#toRiver').addEventListener('click', () => warp(() => ctl.place([120, -6, .5], -1.25, .02))); $('#toHall').addEventListener('click', () => warp(() => ctl.place([-10, 5.9, -11.5], -.866, .02))); $('#toKagosei').addEventListener('click', () => warp(() => ctl.place([-62.8, .9, 68.3], -2.375, -.02))); $('#toTakumi').addEventListener('click', () => warp(() => ctl.place([-284.6, 8.5, 163.6], .1, .12))); $('#toFalls').addEventListener('click', () => warp(() => ctl.place([-818.8, 32.2, 434.4], 1.35, .16))); $('#toSounji').addEventListener('click', () => warp(() => ctl.place([15.6, 26.5, 366.2], .2, .06)));
  { const b = $('#quality'); b.innerHTML = `画質: ${HQ ? '高画質' : '軽量'}<small id="stat"></small>`; b.title = '押すと切り替えて読み込み直します'; b.addEventListener('click', switchQuality); } if (HQ) { const { Post } = await import('./post.js'); post = new Post(renderer, scene, cam, U.uNight); extra = (await import('./extra.js')).makeExtra(scene, ctl, mesh, [...loc.route, ...loc.loop]); }
  goStart(); const t0 = Q.has('t') ? +Q.get('t') : 15.5; slider.value = t0; setTime(t0);
  const resize = () => { renderer.setPixelRatio(pr); renderer.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; cam.fov = cam.aspect < 1 ? 72 : 60; cam.updateProjectionMatrix(); const b = renderer.getDrawingBufferSize(new THREE.Vector2()); lamps.gm.uniforms.h.value = b.y / (2 * Math.tan(cam.fov * Math.PI / 360)); atm.starMat.uniforms.px.value = pr; post?.setSize(b.x, b.y); }; addEventListener('resize', resize); resize();

  const fwd = new THREE.Vector3(), foc = new THREE.Vector3(); let st0 = performance.now(), sf = 0, last = performance.now(), acc = 0, fr = 0, hud = 0, frames = 0;
  const frame = now => {
    const raw = (now - last) / 1000, dt = Math.min(raw, .05); last = now; U.uTime.value += dt; if (tTo !== null) { const d = tTo - tNow, s = Math.sign(d) * Math.min(Math.abs(d), Math.max(.4, Math.abs(d) * 2.2) * dt); const t = Math.abs(d) < .01 ? tTo : tNow + s; if (t === tTo) tTo = null; slider.value = t; setTime(t); }
    ctl.update(dt); const p = cam.position, alt = Math.max(0, p.y - ctl.groundY); cam.getWorldDirection(fwd); fwd.y = 0; fwd.normalize(); const half = Math.min(650, 95 + alt * 2.4); foc.copy(p).addScaledVector(fwd, half * .62); foc.y = ctl.groundY;
    if (trees.update(p, alt)) atm.light.shadow.needsUpdate = true; lamps.update(p); props.update(p); wins.update(p); extra?.update(p); falls.update(cam); rain.update(dt, renderer, p, ctl.groundY, atm); atm.update(now, cam, foc, half); goal.ring.rotation.y = U.uTime.value * .5; goal.ring.position.y = loc.goal.roofY + 5 + Math.sin(U.uTime.value * 1.4) * .4;
    if (now - st0 > 1500) { $('#stat').textContent = `${canvas.width}×${canvas.height}・${Math.round((frames - sf) * 1000 / (now - st0))}fps`; st0 = now; sf = frames; }
    if (now - hud > 200) { hud = now; const g = loc.goal.position, d = Math.hypot(p.x - g[0], p.z - g[2]); $('#dist').textContent = d < 12 ? '到着' : Math.round(d) + ' m'; }
    if (post) { goal.label.material.color.setScalar(1.7 / renderer.toneMappingExposure); post.render(); } else renderer.render(scene, cam); frames++;
    if (raw < .25) { acc += raw; fr++; } if (fr >= (HQ ? 45 : 90)) { const f = acc / fr; acc = fr = 0; if (post && post.ao && pr <= prMin && f > 1 / 24 && !Q.has('fixed')) post.ao = false; const n = f > 1 / 38 ? Math.max(prMin, pr - .2) : f < 1 / 57 ? Math.min(prMax, pr + .1) : pr; if (Math.abs(n - pr) > .01 && !Q.has('fixed')) { pr = n; resize(); } }
  };
  window.__app = { THREE, scene, cam, ctl, atm, loc, setTime, setMode, setRain, rain, goGoal, goStart, renderer, HQ, post, extra, get frames() { return frames; }, info: () => ({ ...renderer.info.render, pr }) };
  frame(performance.now()); renderer.setAnimationLoop(frame); $('#bar').value = 1; $('#load').classList.add('done'); window.__ready = true;
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); $('#load').classList.remove('done'); $('#msg').textContent = '描画が停止しました。ページを再読み込みしてください'; });
}
start().catch(e => { console.error(e); $('#msg').textContent = '読み込みに失敗しました: ' + e.message + '。通信を確認して再読み込みしてください'; window.__fail = String(e); });
