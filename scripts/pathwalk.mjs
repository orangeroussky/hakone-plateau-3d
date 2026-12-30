// 駅の中・滝の庭・匠海・川への階段・踏切を実際のキー操作で歩けるか。 node pathwalk.mjs URL 組番号   ([東, 北, 期待する床の高さ(任意)])
import { chromium } from 'playwright-core';
const H = (u, v) => { const a = .648, b = .762, l = Math.hypot(a, b), x = a / l, y = b / l; return [-23 + x * u - y * v, -6 + y * u + x * v]; }, h = (u, v, z) => [...H(u, v), z];
const K = (x, y, z) => [-64.36 + .7203 * x - .6937 * y, -73.28 + .6937 * x + .7203 * y, ...(z === undefined ? [] : [z])];      // 籠淸の店の座標
const S = [{
  '駅前デッキ→正面入口→改札→ホーム': [[14, 8, 5.8], h(30.3, -2, 5.8), h(29.7, 3, 5.9), h(30, 11.1), h(36, 11.1, 5.9), h(42.5, 10.5, 5.9), h(50.5, 10.5), h(55, 10.5)],
  '西口階段→改札階': [[...H(-31, 8.5)], h(-27.2, 7.2, .5), h(-15.5, 7.2, 5.9), h(-2, 8.4, 5.9), h(14, 9.5, 5.9), h(31, 9.5, 5.9), h(32, 3.7), h(36.5, 3.7, 5.9)],
  '改札階→西の出口デッキ': [h(-2, 8.4, 5.9), h(-12.5, 7), h(-12.5, 1.5, 5.8)],
}, {
  '玉簾の滝の庭': [[-737, -455], [-765.5, -443.6], [-771, -438], [-777, -430.4], [-782, -429.6], [-788.5, -427.6], [-794.5, -425], [-800, -423.9], [-806.3, -426], [-812, -428.9], [-817, -429.3], [-821.5, -432.4], [-823.3, -436.6], [-823.2, -441.5], [-823.6, -449], [-826.5, -453]],
  '池の石橋': [[-806.3, -426], [-812, -428.9], [-811, -435], [-804.6, -441.8]],
  '玉簾神社の石段': [[-806.3, -426, 32.1], [-807.4, -423], [-812, -422.4], [-817, -424.6], [-821.5, -424], [-827, -422], [-834, -424], [-841, -426.6], [-845.6, -427.6], [-847.4, -423], [-847.6, -419.5, 50.6]],
}, {
  '匠海に入って一周': [[-286, -161], [-285.9, -156.6, 8.4], [-285.95, -154], [-286, -152.2, 8.5], [-289, -151.6], [-285, -151.5], [-281.9, -153]],
  '川岸へ下りる石段(駅側)': [[58.2, 15.9, -1.2], [59.4, 16.8, -1.2], [62.8, 19.7], [66.2, 22.6, -5.7], [68.5, 21.5]],
  '踏切(東)': [[361.6, 109], [361.4, 113.7], [361.2, 118]], '踏切(西)': [[549, 71.5], [549.8, 75.6], [550.6, 79.5]],
}, {
  '歩道→籠淸1階の店内': [K(-3, 2.4, .9), K(4.5, 2.3, .9), K(8.2, 1.8), K(8.2, -1, .9), K(6.6, -1.6), K(6.6, -5.3), K(8.6, -5.4, .9)],
  '駅の西の出口→デッキ→籠淸2階': [h(-12.5, 1.5, 5.8), [-33, -15], [-61, -47.8], [-64.3, -52.7], [-55, -62.2], [-53.9, -65], K(12.7, -3.7, 6.2), K(9.8, -3.7, 6.2), K(6.8, -4.9), K(6.8, -9.5, 6.2), K(3.6, -8), K(3.6, -2.2, 6.2)],
}][+process.argv[3] || 0];
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 480, height: 320 } }); let bad = 0; p.on('pageerror', e => { bad++; console.log('ERR', e.message); });
await p.goto(process.argv[2] + '?q=lo'); await p.waitForFunction('window.__ready||window.__fail', null, { timeout: 60000 });
for (const [n, P] of Object.entries(S)) {
  const r = await p.evaluate(async P => { const A = __app, c = A.cam.position, out = [], w = ms => new Promise(r => setTimeout(r, ms)), key = (t, k = 'KeyW') => window.dispatchEvent(new KeyboardEvent(t, { code: k, bubbles: true })); A.setMode('walk'); A.ctl.place([P[0][0], P[0][2] ?? (() => { A.ctl.groundY = 0; return A.ctl.hit(P[0][0], -P[0][1], 900); })(), -P[0][1]], 0, 0); await w(200); out.push([0, +A.ctl.groundY.toFixed(1)]);
    for (let i = 1; i < P.length; i++) { const [X, N, Y] = P[i], Z = -N, D = Math.hypot(X - c.x, Z - c.z), t0 = performance.now(); let ok = false; while (performance.now() - t0 < 1500 + D * 500) { A.ctl.yaw = Math.atan2(-(X - c.x), -(Z - c.z)); key('keydown'); await new Promise(r => requestAnimationFrame(r)); if (Math.hypot(X - c.x, Z - c.z) < .55) { ok = true; break; } } key('keyup');
      const g = A.ctl.groundY, e = Y !== undefined && Math.abs(g - Y) > .5; out.push([i, +g.toFixed(1), ...(ok && !e ? [] : [ok ? '高さ違い' : '停止', +c.x.toFixed(1), +(-c.z).toFixed(1)])]); if (!ok) A.ctl.place([X, Y ?? g, Z], 0, 0); } return out; }, P);
  const f = r.some(q => q.length > 2); bad += f; console.log(f ? 'NG' : 'OK', n, JSON.stringify(r));
}
await b.close(); process.exit(bad ? 1 : 0);
