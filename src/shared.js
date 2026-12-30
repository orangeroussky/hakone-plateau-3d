import * as THREE from 'three';
import { HQ } from './quality.js';
export const BASE = import.meta.env.BASE_URL;
export const CORE = { x0: -852, z0: -348, w: 1440, h: 1152 }; // 地形コア範囲 (x東, z南)
// 全材質で共有するuniform。時間帯の変化はここを書き換えるだけで反映される
export const U = {
  uTime: { value: 0 }, uNight: { value: 0 }, uLit: { value: .5 }, uSun: { value: new THREE.Vector3(0, 1, 0) },
  uFogC: { value: new THREE.Color() }, uFogS: { value: new THREE.Color() }, uFogD: { value: .0004 },
  uLight: { value: null }, uNoise: { value: null }, uFac: { value: null }, uFlow: { value: null }, uWays: { value: null }, uText: { value: null }, uGoal: { value: new THREE.Vector3() }, uNear: { value: new THREE.Vector4() }
};
const FRAG = /* glsl */`
uniform float uTime,uNight,uLit,uFogD; uniform vec3 uSun,uFogC,uFogS,uGoal; uniform sampler2D uLight,uNoise,uFlow,uWays,uText; varying vec3 vWP;
float h21(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
const vec2 CO=vec2(${CORE.x0}.,${CORE.z0}.),CS=vec2(${CORE.w}.,${CORE.h}.);
vec4 nz(vec2 p){return texture2D(uNoise,p);}
// 面の向きに合わせて3方向から貼る模様 (斜めの面で筋状に伸びない)
vec3 tpw(){vec3 n=abs(normalize(cross(dFdx(vWP),dFdy(vWP))+1e-9));${HQ ? 'n=max(n-.22,0.);return n/(n.x+n.y+n.z);' : 'return n.y>.62?vec3(0.,1.,0.):n.x>n.z?vec3(1.,0.,0.):vec3(0.,0.,1.);'}}
vec4 tz(vec3 p,vec3 w){${HQ ? 'return nz(p.xz)*w.y+nz(p.xy+.37)*w.z+nz(p.zy+.71)*w.x;' : 'return nz(w.y>.5?p.xz:w.x>.5?p.zy+.71:p.xy+.37);'}}
vec2 h22(vec2 p){vec3 a=fract(p.xyx*vec3(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);return fract((a.xx+a.yz)*a.zy);}
// 玉石: x=縁の暗さ y=石ごとの乱数 zw=ふくらみの傾き
vec4 cobble(vec2 p){vec2 i=floor(p),f=fract(p),bo=vec2(0.);float a=9.,b=9.,id=0.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),o=h22(i+g)*.75+.125,r=g+o-f;float d=dot(r,r);if(d<a){b=a;a=d;id=h21(i+g+7.);bo=r;}else if(d<b)b=d;}return vec4(smoothstep(.02,.3,sqrt(b)-sqrt(a)),id,bo);}
float peb(vec2 p,float th){vec2 i=floor(p),f=fract(p)-.5;float h=h21(i),k=fract(h*57.);return step(th,h)*smoothstep(.40,.28,length(f*vec2(1.+k*.8,1.5-k*.5)+(k-.5)*.18));}
// 舗装の縁までの距離・車線中心からの距離・舗装の新旧
vec3 ways(){vec3 t=texture2D(uWays,clamp((vWP.xz-CO)/CS,0.,1.)).rgb;return vec3((t.r*255.-128.)*.08,t.g*8.02,t.b);}
vec4 flow(){vec2 q=(vWP.xz-CO)/CS;vec3 t=texture2D(uFlow,clamp(q,0.,1.)).rgb*2.-1.;float l=length(t.xy);return vec4(t.xy/max(l,.01),clamp(l*2.-1.,0.,1.),t.z*31.9);}
vec3 lampGlow(float h){vec2 q=(vWP.xz-vec2(${CORE.x0}.,${CORE.z0}.))/vec2(${CORE.w}.,${CORE.h}.);if(q.x<0.||q.y<0.||q.x>1.||q.y>1.)return vec3(0.);
 return texture2D(uLight,q).r*exp(-max(h,0.)*.28)*vec3(1.,.52,.2)*uNight;}
`;
/** MeshStandardMaterial に共通の大気遠近・街灯光と、材質固有コードを差し込む */
export function patch(mat, key, c = {}) {
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP;uniform vec4 uNear;uniform float uTime;\n${c.vPars || ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n${c.vert || ''}`)
      .replace('#include <project_vertex>', `#include <project_vertex>\n{vec4 q=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nq=instanceMatrix*q;\n#endif\nvWP=(modelMatrix*q).xyz;}\n${c.vEnd || ''}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${FRAG}${c.pars || ''}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${c.color || ''}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${c.rough || ''}`)
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>\n${c.metal || ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${c.normal || ''}`)
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>').replace('#include <lights_physical_fragment>', `${HQ && c.bump ? `{float bh=dot(diffuseColor.rgb,vec3(.3,.59,.11)),bk=(${c.bump})*exp(-length(vWP-cameraPosition)*.05)*smoothstep(.35,1.8,length(vWP-cameraPosition));vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition),r1=cross(sy,normal),r2=cross(normal,sx);float dt=dot(sx,r1);vec2 bg=clamp(vec2(dFdx(bh),dFdy(bh)),-.12,.12)*bk*.05;normal=normalize(abs(dt)*normal-sign(dt)*(bg.x*r1+bg.y*r2));}` : ''}\n#include <lights_physical_fragment>`)
      .replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>\n#if defined(USE_ENVMAP)&&defined(STANDARD)\n{float l=dot(irradiance,vec3(.3,.59,.11));irradiance=mix(irradiance,mix(vec3(l),irradiance,.4)*vec3(1.04,1.,.93),1.-uNight);}\n#endif`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\nreflectedLight.indirectSpecular*=${c.spec || '.8'};`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n${c.emis || ''}`)
      .replace('#include <tonemapping_fragment>', `{vec3 d=vWP-cameraPosition;float l=length(d);d/=l;float f=1.-exp(-pow(uFogD*l,1.35));
        float s=pow(clamp(dot(normalize(d.xz+1e-5),normalize(uSun.xz+1e-5))*.5+.5,0.,1.),3.);gl_FragColor.rgb=mix(gl_FragColor.rgb,mix(uFogC,uFogS,s),f);}\n#include <tonemapping_fragment>`)
      .replace('#include <fog_fragment>', '');
  };
  mat.customProgramCacheKey = () => 'hk-' + key;
  return mat;
}
/** タイル可能なノイズ (RG=細かさ違いの値, BA=勾配) */
export function makeNoise(n = 256) {
  const oct = (cells, seed) => { const g = new Float32Array(cells * cells); let r = seed; for (let i = 0; i < g.length; i++) { r = (r * 16807) % 2147483647; g[i] = r / 2147483647; }
    return (x, y) => { const X = x / n * cells, Y = y / n * cells, i = X | 0, j = Y | 0; let u = X - i, v = Y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const G = (a, b) => g[(b % cells) * cells + a % cells]; return (G(i, j) * (1 - u) + G(i + 1, j) * u) * (1 - v) + (G(i, j + 1) * (1 - u) + G(i + 1, j + 1) * u) * v; }; };
  const a = [8, 16, 32, 64].map((c, i) => oct(c, 77 + i * 991)), b = [32, 64, 128, 256].map((c, i) => oct(c, 4242 + i * 313));
  const H = new Float32Array(n * n), L = new Float32Array(n * n);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let p = 0, q = 0, w = .5; for (let k = 0; k < 4; k++) { p += a[k](x, y) * w; q += b[k](x, y) * w; w *= .55; } L[y * n + x] = p; H[y * n + x] = q; }
  const d = new Uint8Array(n * n * 4), c = v => Math.max(0, Math.min(255, v * 255));
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = y * n + x, r = y * n + (x + 1) % n, u = ((y + 1) % n) * n + x; d[i * 4] = c((L[i] - .5) * 1.6 + .5); d[i * 4 + 1] = c((H[i] - .5) * 1.6 + .5); d[i * 4 + 2] = c((L[r] - L[i] + H[r] - H[i]) * 1.4 + .5); d[i * 4 + 3] = c((L[u] - L[i] + H[u] - H[i]) * 1.4 + .5); }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = HQ ? 16 : 4; t.needsUpdate = true; return t;
}
