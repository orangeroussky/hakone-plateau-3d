// 周回コースを道順どおりに歩き切れるか。使い方: node loopwalk.mjs URL 何分割 どの区間  (目標の点へ向きながらWキーで前進)
import { chromium } from 'playwright-core';
const [,,U,N='3',K='0']=process.argv; const b = await chromium.launch({ channel:'chrome', headless:true, args:['--enable-gpu','--use-angle=d3d11','--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport:{width:480,height:320} }); const err=[]; p.on('pageerror',e=>err.push(e.message));
await p.goto(U+'?q=lo'); await p.waitForFunction('window.__ready||window.__fail',null,{timeout:60000});
const r = await p.evaluate(async ([N,K])=>{ const L=(await (await fetch('locations.json')).json()).loop, n=L.length, i0=Math.floor(n*K/N), i1=Math.min(n-1,Math.floor(n*(K+1)/N)); const A=__app, c=A.cam.position; A.setMode('walk'); const out=[]; const face=(X,Z)=>Math.atan2(-(X-c.x),-(Z-c.z));
  const go=i=>{A.ctl.place([L[i][0],L[i][1]+1.6,L[i][2]],0,0)}; go(i0); await new Promise(r=>setTimeout(r,300)); let maxdy=0,len=0;
  const key=t=>window.dispatchEvent(new KeyboardEvent(t,{code:'KeyW',key:'w',bubbles:true})),sh=t=>window.dispatchEvent(new KeyboardEvent(t,{code:'ShiftLeft',key:'Shift',bubbles:true}));
  for(let i=i0+1;i<=i1;i++){ const [X,Y,Z]=L[i]; const D=Math.hypot(X-c.x,Z-c.z); let t0=performance.now(); let ok=false; const lim=1500+D*900; const yaw0=c.y;
    while(performance.now()-t0<lim){ A.ctl.yaw!==undefined?A.ctl.yaw=face(X,Z):0; key('keydown'); D>6?sh('keydown'):sh('keyup'); await new Promise(r=>requestAnimationFrame(r)); if(Math.hypot(X-c.x,Z-c.z)<.8){ok=true;break;} }
    len+=D; const dh=c.y-1.6-Y; if(!ok||Math.abs(dh)>.7){ out.push([i,ok?'高さ':'停止',+X.toFixed(1),+Z.toFixed(1),+c.x.toFixed(1),+c.z.toFixed(1),+dh.toFixed(2)]); if(!ok){ go(i); await new Promise(r=>setTimeout(r,200)); } } }
  key('keyup'); return {i0,i1,len:+len.toFixed(0),out,yaw:A.ctl.yaw}; },[+N,+K]);
console.log(JSON.stringify(r),err.join()); await b.close(); process.exit(r.out.length||err.length?1:0);
