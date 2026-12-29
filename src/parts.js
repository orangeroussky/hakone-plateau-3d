import * as THREE from 'three';
import { BASE } from './shared.js';
// Blenderで造形した部品 (public/parts.bin) を読み込む
export async function loadParts() {
  const r = await fetch(BASE + 'parts.bin.gz'); if (!r.ok) throw new Error(`parts.bin (${r.status})`); let b = await r.arrayBuffer(); { const h = new Uint8Array(b, 0, 2); if (h[0] === 31 && h[1] === 139) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); } const n = new DataView(b).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), o = {}, c = new THREE.Color();
  for (const [k, h] of Object.entries(H)) { let q = 4 + n + h.o; const P = new Int16Array(b, q, h.v * 4), N = new Int8Array(b, q += h.v * 8, h.v * 4), C = new Uint8Array(b, q += h.v * 4, h.v * 4); q += h.v * 4; const I = h.b ? new Uint32Array(b, q, h.i) : new Uint16Array(b, q, h.i), p = new Float32Array(h.v * 3), nn = new Float32Array(h.v * 3), cc = new Float32Array(h.v * 3), e = new Float32Array(h.v);
    for (let i = 0; i < h.v; i++) { for (let j = 0; j < 3; j++) { p[i * 3 + j] = P[i * 4 + j] * h.s; nn[i * 3 + j] = N[i * 4 + j] / 127; } c.setRGB(C[i * 4] / 255, C[i * 4 + 1] / 255, C[i * 4 + 2] / 255, THREE.SRGBColorSpace).toArray(cc, i * 3); e[i] = C[i * 4 + 3]; }
    const g = o[k] = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nn, 3)); g.setAttribute('color', new THREE.BufferAttribute(cc, 3)); g.setAttribute('e', new THREE.BufferAttribute(e, 1)); g.setIndex(new THREE.BufferAttribute(I, 1)); }
  return o;
}
/** 近くは細密、遠くは簡略形に自動で入れ替えるインスタンス群 */
export function lodSet(group, hi, lo, mat, list, near, far) { // list: {m:Matrix4, c:Color, p:Vector3}
  const mk = g => { const im = new THREE.InstancedMesh(g, mat, list.length); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; im.count = 0; im.setColorAt(0, new THREE.Color(1, 1, 1)); group.add(im); return im; }, A = mk(hi), B = mk(lo); let key = '';
  const at = new THREE.Vector3(1e9, 0, 0); return p => { if (at.distanceTo(p) < Math.min(2, near * .1)) return; at.copy(p); const a = [], b = []; list.forEach((l, i) => { const d = l.p.distanceTo(p); if (d < near) a.push(i); else if (d < far) b.push(i); }); const k = a.join() + '|' + b.join(); if (k === key) return; key = k; for (const [im, L] of [[A, a], [B, b]]) { L.forEach((i, j) => { im.setMatrixAt(j, list[i].m); im.setColorAt(j, list[i].c); }); im.count = L.length; im.visible = L.length > 0; im.instanceMatrix.needsUpdate = im.instanceColor.needsUpdate = true; } };
}
