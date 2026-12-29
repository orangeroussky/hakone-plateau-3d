import * as THREE from 'three';
const EYE = 1.6, $ = s => document.querySelector(s);
export class Controls {
  constructor(cam, el, ground, walls, route) {
    Object.assign(this, { cam, ground, walls, route }); this.mode = 'walk'; this.yaw = 0; this.pitch = 0; this.mv = new THREE.Vector2(); this.lift = 0; this.keys = {}; this.vel = new THREE.Vector3(); this.ray = new THREE.Raycaster(); this.ray.firstHitOnly = true; this.groundY = 0; cam.rotation.order = 'YXZ';
    const looks = new Map(); el.addEventListener('pointerdown', e => { looks.set(e.pointerId, [e.clientX, e.clientY]); el.setPointerCapture(e.pointerId); });
    el.addEventListener('pointermove', e => { const p = looks.get(e.pointerId); if (!p || looks.keys().next().value !== e.pointerId) return; const k = (e.pointerType === 'mouse' ? 2.4 : 3.6) / Math.min(innerWidth, 900) * (cam.fov / 65); this.yaw += (e.clientX - p[0]) * k; this.pitch = THREE.MathUtils.clamp(this.pitch + (e.clientY - p[1]) * k, -1.5, 1.5); p[0] = e.clientX; p[1] = e.clientY; });
    for (const n of ['pointerup', 'pointercancel']) el.addEventListener(n, e => looks.delete(e.pointerId));
    const st = $('#stick'), kn = st.firstElementChild; let id = null; const mv = e => { const r = st.getBoundingClientRect(), R = r.width / 2; let x = (e.clientX - r.left - R) / (R * .72), y = (e.clientY - r.top - R) / (R * .72); const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } this.mv.set(x, y); kn.style.transform = `translate(${x * R * .62}px,${y * R * .62}px)`; };
    st.addEventListener('pointerdown', e => { id = e.pointerId; st.setPointerCapture(id); mv(e); }); st.addEventListener('pointermove', e => { if (e.pointerId === id) mv(e); }); for (const n of ['pointerup', 'pointercancel']) st.addEventListener(n, e => { if (e.pointerId === id) { id = null; this.mv.set(0, 0); kn.style.transform = ''; } });
    for (const [q, v] of [['#up', 1], ['#down', -1]]) { const b = $(q); b.addEventListener('pointerdown', e => { b.setPointerCapture(e.pointerId); this.lift = v; }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(n, () => this.lift = 0); b.addEventListener('contextmenu', e => e.preventDefault()); }
    addEventListener('keydown', e => { if (e.target.tagName !== 'INPUT') this.keys[e.code] = 1; }); addEventListener('keyup', e => delete this.keys[e.code]); addEventListener('blur', () => this.keys = {});
  }
  hit(x, z, from) { this.ray.set(new THREE.Vector3(x, from, z), new THREE.Vector3(0, -1, 0)); this.ray.far = 2000; let y = -Infinity; for (const h of this.ray.intersectObjects(this.ground, false)) y = Math.max(y, h.point.y); return y; }
  floor(x, z, feet) { let y = this.hit(x, z, feet + 2.1); if (y === -Infinity || y < feet - 6) { const t = this.hit(x, z, feet + 60); if (t > -Infinity && (y === -Infinity || t > feet && t < feet + 12)) y = t; } return y; }
  place(p, yaw, pitch = 0) { this.yaw = yaw; this.pitch = pitch; const y = this.floor(p[0], p[2], p[1]); this.groundY = y > -Infinity ? y : p[1]; this.cam.position.set(p[0], this.groundY + EYE, p[2]); this.vel.set(0, 0, 0); }
  setMode(m) { this.mode = m; if (m === 'walk') { const c = this.cam.position, y = this.hit(c.x, c.z, 900); if (y > -Infinity) this.groundY = y; } else this.cam.position.y += .5; }
  onRoute(p) { return this.route.some(r => (r[0] - p.x) ** 2 + (r[2] - p.z) ** 2 < 6.5); }
  blocked(p, d) { if (this.onRoute(p)) return null; for (const h of [.45, 1.2]) { this.ray.set(new THREE.Vector3(p.x, this.groundY + h, p.z), d); this.ray.far = .55; const i = this.ray.intersectObject(this.walls, false)[0]; if (i) return i; } return null; }
  update(dt) {
    const k = this.keys, c = this.cam, p = c.position, fly = this.mode === 'fly'; let x = this.mv.x + (k.KeyD || k.ArrowRight ? 1 : 0) - (k.KeyA || k.ArrowLeft ? 1 : 0), y = this.mv.y + (k.KeyS || k.ArrowDown ? 1 : 0) - (k.KeyW || k.ArrowUp ? 1 : 0), l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; }
    c.rotation.set(this.pitch, this.yaw, 0); const s = Math.sin(this.yaw), o = Math.cos(this.yaw), w = new THREE.Vector3(x * o + y * s, 0, -x * s + y * o), up = this.lift + (k.KeyE || k.Space ? 1 : 0) - (k.KeyQ ? 1 : 0);
    if (fly) { const alt = Math.max(0, p.y - this.groundY), sp = 16 + Math.min(alt, 300) * .22; w.multiplyScalar(Math.cos(this.pitch) * .85 + .15); w.y = -y * Math.sin(this.pitch); w.y += up * .7; this.vel.lerp(w.multiplyScalar(sp), 1 - Math.exp(-dt * 4)); p.addScaledVector(this.vel, dt);
      p.x = THREE.MathUtils.clamp(p.x, -1700, 1000); p.z = THREE.MathUtils.clamp(p.z, -1150, 1150); const g = this.hit(p.x, p.z, 900); if (g > -Infinity) this.groundY = g; p.y = THREE.MathUtils.clamp(p.y, this.groundY + 1.5, 750); }
    else { this.vel.lerp(w.multiplyScalar(k.ShiftLeft ? 12 : 5.2), 1 - Math.exp(-dt * 9)); const v = new THREE.Vector3(this.vel.x, 0, this.vel.z), L = v.length(); if (L > .02) { const d = v.clone().divideScalar(L), h = this.blocked(p, d); if (h) { const n = h.face.normal.clone(); n.y = 0; n.normalize(); if (n.dot(v) > 0) n.negate(); v.addScaledVector(n, -v.dot(n)); if (v.lengthSq() > .01 && this.blocked(p, v.clone().normalize())) v.set(0, 0, 0); }
        const nx = THREE.MathUtils.clamp(p.x + v.x * dt, -845, 340), nz = THREE.MathUtils.clamp(p.z + v.z * dt, -340, 797), y = this.floor(nx, nz, this.groundY); if (y > -Infinity) { p.x = nx; p.z = nz; this.groundY = y; } }
      p.y += (this.groundY + EYE - p.y) * (1 - Math.exp(-dt * 14)); }
  }
}
