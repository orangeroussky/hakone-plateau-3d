import * as THREE from 'three';
import { U } from './shared.js';
import { HQ } from './quality.js';
// 雨: 真上から見た「一番高い面」の高さマップを作り、屋根の下では降らず濡れないようにする
const S = 120, UP = 70, RANGE = 140, N = HQ ? 512 : 256, V3 = THREE.Vector3;
const HEAD = /* glsl */`uniform float uTime,uRain,uNight;uniform vec4 uRC;uniform sampler2D uRH;float top(vec2 p){vec2 q=vec2((p.x-uRC.x)/uRC.w+.5,.5-(p.y-uRC.y)/uRC.w);if(q.x<0.||q.y<0.||q.x>1.||q.y>1.)return -999.;float d=textureLod(uRH,q,0.).r;return d>.9999?-999.:uRC.z-d*${RANGE}.;}`;
export class Rain {
  constructor(scene, hide) {
    this.on = false; this.k = 0; this.scene = scene; this.hide = hide; this.at = new THREE.Vector3(1e9, 0, 0); this.last = 0;
    this.rt = new THREE.WebGLRenderTarget(N, N, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); this.rt.depthTexture = new THREE.DepthTexture(N, N, THREE.UnsignedIntType);
    this.cam = new THREE.OrthographicCamera(-S / 2, S / 2, S / 2, -S / 2, 0, RANGE); this.cam.up.set(0, 0, -1); this.mat = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }); U.uRH.value = this.rt.depthTexture;
    const g = this.g = new THREE.Group(), un = { uTime: U.uTime, uRain: U.uRain, uNight: U.uNight, uRC: U.uRC, uRH: U.uRH, sky: { value: new THREE.Color() } }; this.sky = un.sky.value; g.visible = false; scene.add(g);
    const inst = (n, w) => { const q = new THREE.InstancedBufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0]), 3)); q.setIndex([0, 1, 2, 0, 2, 3]); const a = new Float32Array(n * 4); let s = 71 + w; for (let i = 0; i < a.length; i++) { s = s * 16807 % 2147483647; a[i] = s / 2147483647; } q.setAttribute('s', new THREE.InstancedBufferAttribute(a, 4)); q.instanceCount = n; return q; };
    // 落ちる雨粒: カメラのまわりの箱の中を回り続ける。遠い粒ほど太く薄く
    const drop = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: un, vertexShader: HEAD + `attribute vec4 s;varying vec3 v;void main(){float far=step(.62,s.w),B=mix(16.,46.,far),H=mix(11.,26.,far),sp=mix(8.2,10.5,s.w);vec3 w=vec3(.55,-1.,.25);vec3 p=vec3(s.x*B,s.y*H,s.z*B)+vec3(.055*sp*uTime,-sp*uTime,.025*sp*uTime);vec3 b=vec3(B,H,B);p=cameraPosition+mod(p-cameraPosition,b)-b*vec3(.5,.42,.5);float L=mix(.30,.75,far)*(.7+.6*s.y);vec3 ax=normalize(vec3(-.055,1.,-.025)),to=p-cameraPosition;float d=length(to);vec3 sd=normalize(cross(ax,to));float W=max(.0016,d*.00062);
      vec3 q=p+ax*L*position.y+sd*W*position.x;float ok=step(top(p.xz),p.y)*step(top(p.xz+to.xz*-.02),p.y);v=vec3(position.x,position.y,ok*uRain*mix(.50,.27,far)*smoothstep(.5,1.6,d)*(1.-smoothstep(B*.36,B*.5,length(to.xz))));gl_Position=ok<.5?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(q,1.);}`,
      fragmentShader: `varying vec3 v;uniform vec3 sky;void main(){float a=clamp(v.z*max(0.,1.-v.x*v.x)*smoothstep(0.,.25,v.y)*(1.-smoothstep(.5,1.,v.y)),0.,1.);gl_FragColor=vec4(sky,a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
    // 地面や屋根に当たって跳ねるしぶき
    const spl = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: un, vertexShader: HEAD + `attribute vec4 s;varying vec3 v;void main(){float T=uTime*(2.6+s.w*1.6)+s.w*31.,i=floor(T),f=fract(T);vec2 r=fract(s.xy*vec2(41.3,57.7)+i*vec2(.754877,.569840));vec2 b=vec2(20.),p=cameraPosition.xz+mod(r*b-cameraPosition.xz,b)-b*.5;float y=top(p),d=length(vec3(p.x,y,p.y)-cameraPosition);vec3 to=vec3(p.x,y,p.y)-cameraPosition,sd=normalize(vec3(-to.z,0.,to.x));float R=.008+.026*f,H=.030*sin(f*3.14)*(.4+s.z);vec3 q=vec3(p.x,y+.004,p.y)+sd*R*position.x+vec3(0.,H*position.y,0.);v=vec3(position.xy,uRain*(1.-f)*.42*(1.-smoothstep(6.,10.,d)));gl_Position=(y<-900.||d<.7||y>cameraPosition.y)?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(q,1.);}`,
      fragmentShader: `varying vec3 v;uniform vec3 sky;void main(){float c=abs(v.x),w=smoothstep(.5,.0,abs(v.y-(c*c*.7+.05)))*.6*(.6+.4*sin(v.x*9.))+smoothstep(.25,.0,length(vec2((c-.55)*1.2,v.y-.75)))*.8;gl_FragColor=vec4(sky,clamp(v.z*w*step(c,.98),0.,1.));\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
    for (const [q, m] of [[inst(HQ ? 6500 : 2400, 1), drop], [inst(HQ ? 1900 : 500, 5), spl]]) { const o = new THREE.Mesh(q, m); o.frustumCulled = false; o.renderOrder = 5; g.add(o); }
  }
  /** 高さマップの作り直し(歩いて離れたときだけ) */
  map(r, p, gy, sh) {
    this.at.copy(p); const T = S / N, x = Math.round(p.x / T) * T, z = Math.round(p.z / T) * T, y = gy + UP; U.uRC.value.set(x, z, y, S); this.cam.position.set(x, y, z); this.cam.lookAt(x, y - 1, z); this.cam.updateMatrixWorld();
    const off = []; this.scene.traverse(o => { if (o.visible && (o.isPoints || o.isSprite || o.isLine)) off.push(o); }); off.push(this.g, ...this.hide.filter(o => o.visible)); const vis = off.map(o => o.visible); off.forEach(o => o.visible = false);
    const n = sh.needsUpdate, rt = r.getRenderTarget(); sh.needsUpdate = false; this.scene.overrideMaterial = this.mat; r.setRenderTarget(this.rt); r.clear(); r.render(this.scene, this.cam); r.setRenderTarget(rt); this.scene.overrideMaterial = null; sh.needsUpdate = n; off.forEach((o, i) => o.visible = vis[i]);
  }
  update(dt, r, p, gy, atm) {
    const to = this.on ? 1 : 0; if (this.k !== to) { this.k = to > this.k ? Math.min(1, this.k + dt * .5) : Math.max(0, this.k - dt * .5); U.uRain.value = this.k; atm.rain = this.k; atm.set(atm.t); }
    this.g.visible = this.k > .02; if (!this.g.visible) { this.at.x = 1e9; return; }
    if (Math.hypot(p.x - this.at.x, p.z - this.at.z) > 14 || Math.abs(p.y - this.at.y) > 12) { this.map(r, p, Math.min(gy, p.y), atm.light.shadow); this.at.copy(p); }
    const n = U.uNight.value; this.sky.copy(U.uFogC.value).lerp(new THREE.Color(1, 1, 1).multiplyScalar(.9 / r.toneMappingExposure), .45 * (1 - n)).multiplyScalar(1 + 1.6 * n);
  }
}
