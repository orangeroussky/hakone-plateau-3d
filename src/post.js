import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
// 高画質版だけの後処理: 物の接する所の陰(AO) + 光のにじみ + 仕上げ
const VS = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
export class Post {
  constructor(r, scene, cam, night) {
    Object.assign(this, { r, scene, cam, night }); this.ao = true; const T = THREE.HalfFloatType;
    this.a = new THREE.WebGLRenderTarget(4, 4, { type: T, samples: 4 }); this.a.depthTexture = new THREE.DepthTexture(4, 4, THREE.FloatType); this.b = new THREE.WebGLRenderTarget(4, 4, { type: T, depthBuffer: false }); this.h = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false });
    this.bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), .2, .55, 1);
    const pass = (uniforms, fragmentShader) => new FullScreenQuad(new THREE.ShaderMaterial({ uniforms, vertexShader: VS, fragmentShader, depthTest: false, depthWrite: false }));
    this.qa = pass({ d: { value: this.a.depthTexture }, P: { value: cam.projectionMatrix }, I: { value: cam.projectionMatrixInverse }, s: { value: new THREE.Vector2() } }, `varying vec2 u;uniform highp sampler2D d;uniform mat4 P,I;uniform vec2 s;
      vec3 vp(vec2 q){vec4 c=I*vec4(vec3(q,textureLod(d,q,0.).r)*2.-1.,1.);return c.xyz/c.w;}
      void main(){vec3 p=vp(u);float z=-p.z;if(z>220.){gl_FragColor=vec4(1.);return;}vec2 e=1./s;vec3 a=vp(u+vec2(e.x,0.))-p,b=p-vp(u-vec2(e.x,0.)),c=vp(u+vec2(0.,e.y))-p,g=p-vp(u-vec2(0.,e.y));vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(g.z)?c:g));
        vec2 f=mod(floor(gl_FragCoord.xy),4.);float j=fract(52.9829189*fract(dot(f,vec2(.06711056,.00583715))*9.))*6.283,o=0.,R=min(1.3*P[1][1]*.5/z,.11);
        for(int i=0;i<14;i++){float k=(float(i)+.5)/14.,t=j+float(i)*2.39996;vec2 q=u+vec2(cos(t)*P[0][0]/P[1][1],sin(t))*R*k;vec3 v=vp(q)-p;float l=dot(v,v);o+=max(0.,dot(v,n)-.012-.0016*z)/(l+.02)*smoothstep(3.2,.4,l);}
        gl_FragColor=vec4(vec3(mix(clamp(1.-o*.115,0.,1.),1.,smoothstep(120.,220.,z))),1.);}`);
    this.qc = pass({ c: { value: this.a.texture }, o: { value: this.h.texture }, d: { value: this.a.depthTexture }, s: { value: new THREE.Vector2() }, k: { value: 1 }, x: { value: 1 } }, `varying vec2 u;uniform sampler2D c,o;uniform highp sampler2D d;uniform vec2 s;uniform float k,x;
      float L(vec2 q){return .15/(1.-textureLod(d,q,0.).r+1e-7);}
      void main(){vec3 v=min(texture2D(c,u).rgb,vec3(14./x));float a=1.;if(k>0.){float z=L(u),w=0.;a=0.;for(int i=-2;i<2;i++)for(int j=-2;j<2;j++){vec2 q=u+(vec2(i,j)+.5)/s;float g=exp(-abs(L(q)-z)/z*30.)+1e-4;a+=textureLod(o,q,0.).r*g;w+=g;}a=max(pow(a/w,1.15),.40);a=mix(a,1.,.6*(1.-smoothstep(.4,2.4,z)));a=mix(a,1.,smoothstep(.7,2.,dot(v,vec3(.33))*x)*.7);}gl_FragColor=vec4(v*mix(vec3(1.),vec3(a)*mix(vec3(1.07,1.,.93),vec3(1.),a),k),1.);}`);
    this.qf = pass({ c: { value: this.b.texture }, s: { value: new THREE.Vector2() } }, `varying vec2 u;uniform sampler2D c;uniform vec2 s;void main(){vec2 e=1./s;vec3 v=texture2D(c,u).rgb,m=(texture2D(c,u+vec2(e.x,0.)).rgb+texture2D(c,u-vec2(e.x,0.)).rgb+texture2D(c,u+vec2(0.,e.y)).rgb+texture2D(c,u-vec2(0.,e.y)).rgb)*.25;v=max(mix(v,v+clamp(v-m,-.25*v,.25*v),.55),0.);vec2 q=u-.5;v*=1.-dot(q,q)*.28;gl_FragColor=vec4(v,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}`);
  }
  setSize(w, h) { this.a.setSize(w, h); this.b.setSize(w, h); const hw = Math.ceil(w / 2), hh = Math.ceil(h / 2); this.h.setSize(hw, hh); this.bloom.setSize(hw, hh); this.qa.material.uniforms.s.value.set(hw, hh); this.qc.material.uniforms.s.value.set(hw, hh); this.qf.material.uniforms.s.value.set(w, h); }
  render() {
    const r = this.r, x = r.toneMappingExposure, n = this.night.value; r.info.autoReset = false; r.info.reset(); r.setRenderTarget(this.a); r.clear(); r.render(this.scene, this.cam);
    if (this.ao) { r.setRenderTarget(this.h); this.qa.render(r); } this.qc.material.uniforms.k.value = this.ao ? 1 : 0; this.qc.material.uniforms.x.value = x; r.setRenderTarget(this.b); this.qc.render(r);
    this.bloom.threshold = (2.6 - 1.9 * n) / x; this.bloom.strength = .035 + .345 * n; this.bloom.render(r, null, this.b, 0, false); r.setRenderTarget(null); this.qf.render(r);
  }
}
