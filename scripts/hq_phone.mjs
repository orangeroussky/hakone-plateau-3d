// スマホ設定で高画質版が本当に有効かを数値で確認
import { chromium } from 'playwright-core'; const url = process.argv[2];
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
for (const q of ['lo', 'hi']) { const p = await b.newPage({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 2.625, hasTouch: true, isMobile: true }); await p.goto(url + '?q=' + q); await p.waitForFunction('window.__ready', null, { timeout: 60000 }); await p.waitForTimeout(2500);
  const f = () => p.evaluate(() => { const A = __app, c = A.renderer.domElement; return { label: document.querySelector('#quality').textContent, HQ: A.HQ, post: !!A.post, ao: A.post?.ao, extra: A.extra?.n, buf: c.width + 'x' + c.height, info: A.info() }; }); console.log(JSON.stringify(await f())); if (q === 'hi') { await p.waitForTimeout(9000); console.log('9秒後', JSON.stringify(await f())); } await p.close(); } await b.close();
