import * as THREE from 'three';
import { patch } from './shared.js';
const std = o => new THREE.MeshStandardMaterial({ envMapIntensity: 1, ...o });
const bump = (scale, amt) => `{vec4 q=nz(vWP.xz*${scale});vec2 g=(q.ba-.5)*${amt};normal=normalize(normal+(viewMatrix*vec4(-g.x,0.,-g.y,0.)).xyz);}`;

export function buildMaterials(src) {
  const map = n => { const t = src[n]?.map; if (t) t.anisotropy = 8; return t; };
  const M = {};
  const ground = key => patch(std({ map: map(key), roughness: .96 }), key, {
    color: `vec3 pc=diffuseColor.rgb*1.55;float gr=smoothstep(.0,.035,pc.g-max(pc.r,pc.b)*1.02);float near=exp(-length(vWP-cameraPosition)*.02);
      vec4 n1=nz(vWP.xz*.021),n2=nz(vWP.xz*.23),n3=nz(vWP.xz*1.7);
      float det=.62+.76*mix(n1.r,n2.g,.6);det*=mix(1.,.55+.9*n3.g,near);
      vec3 grass=mix(vec3(.035,.06,.016),vec3(.10,.135,.04),n2.r)*(.6+.8*n3.r);vec3 soil=mix(vec3(.13,.115,.095),vec3(.2,.19,.165),n2.g);
      pc=mix(pc,mix(soil,grass,gr),near*.6);diffuseColor.rgb=pc*det;`,
    normal: bump('.35', '1.1*exp(-length(vWP-cameraPosition)*.012)'), emis: 'totalEmissiveRadiance+=(diffuseColor.rgb+.015)*lampGlow(0.)*1.7;'
  });
  M.terrain_core = ground('terrain_core'); M.terrain_outer = ground('terrain_outer');
  M.road_asphalt = patch(std({ color: 0xffffff, roughness: .92, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }), 'road', {
    color: `vec4 a=nz(vWP.xz*.018),b=nz(vWP.xz*.9),c=nz(vWP.xz*3.1);float nr=exp(-length(vWP-cameraPosition)*.05);
      vec3 as=mix(vec3(.055,.056,.06),vec3(.105,.105,.103),a.r);as*=mix(1.,.6+.8*c.g,nr);
      float crack=smoothstep(.035,.0,abs(nz(vWP.xz*.045).g-.5))*.35*nr;float patchy=smoothstep(.58,.62,nz(vWP.xz*.011+.3).r);as=mix(as,as*.72,patchy)*(1.-crack);diffuseColor.rgb=as;`,
    rough: 'roughnessFactor=mix(.72,.97,nz(vWP.xz*.06).r);', normal: bump('2.2', '.55*exp(-length(vWP-cameraPosition)*.06)'),
    emis: 'totalEmissiveRadiance+=(diffuseColor.rgb+.02)*lampGlow(0.)*2.6;'
  });
  M.bridge_deck = M.road_asphalt.clone(); patch(M.bridge_deck, 'road2', { color: 'vec4 a=nz(vWP.xz*.05),b=nz(vWP.xz*2.);diffuseColor.rgb=mix(vec3(.075),vec3(.13,.128,.122),a.r)*(.75+.5*b.g);', emis: 'totalEmissiveRadiance+=diffuseColor.rgb*lampGlow(0.)*4.;' });
  M.bridge_concrete = patch(std({ roughness: .86, side: THREE.DoubleSide }), 'conc', { color: 'vec4 a=nz(vWP.xy*.12+vWP.z*.12);diffuseColor.rgb=mix(vec3(.26,.25,.23),vec3(.44,.43,.4),a.r)*(.8+.4*a.g);', emis: 'totalEmissiveRadiance+=diffuseColor.rgb*lampGlow(0.)*1.4;' });
  M.rail_ballast = patch(std({ roughness: 1, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6 }), 'ballast', { color: 'vec4 a=nz(vWP.xz*2.4);diffuseColor.rgb=mix(vec3(.09,.075,.06),vec3(.27,.24,.21),a.g);', normal: bump('2.4', '1.3') });
  M.rail_steel = patch(std({ color: 0x9a948c, roughness: .32, metalness: .9, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8 }), 'rail');
  const roof = key => patch(std({ map: map(key), roughness: .7 }), key, {
    color: `float dr=length(vWP-cameraPosition);vec3 pc=diffuseColor.rgb*1.35;float g=dot(pc,vec3(.33));pc=mix(vec3(g),pc,.92);vec4 a=nz(vWP.xz*.11);
      vec3 wn=inverseTransformDirection(normalize(vNormal),viewMatrix);vec2 sl=normalize(wn.xz+vec2(1e-4,0.));float k=dot(vWP.xz,sl)*3.4;float tile=mix(1.,.72+.28*smoothstep(.0,.35,fract(k)),smoothstep(.06,.16,length(wn.xz))*exp(-dr*.018));
      diffuseColor.rgb=pc*tile*(.8+.4*a.g);`, rough: 'roughnessFactor=.5+.4*nz(vWP.xz*.09).r;'
  });
  M.roof_core = roof('roof_core'); M.roof_outer = roof('roof_outer');
  M.roof_plain = roof('roof_plain'); M.roof_plain.map = null; M.roof_plain.color.set(0x55585c);
  M.wall_window_emissive = patch(std({ roughness: .84, side: THREE.DoubleSide }), 'wall', {
    vPars: 'attribute vec2 uv1;varying vec2 vW;varying vec2 vH;', vert: 'vW=vec2(uv.x,1.-uv.y);vH=vec2(uv1.x,(1.-uv1.y)*60.);',
    pars: `varying vec2 vW;varying vec2 vH;float gWin,gLit;vec3 gWarm;
      float box(vec2 f,vec4 r,vec2 a){vec2 s=smoothstep(r.xy-a,r.xy+a,f)*(1.-smoothstep(r.zw-a,r.zw+a,f));return s.x*s.y;}`,
    color: `float h=vH.x,ev=max(vH.y,2.6);float nF=max(1.,floor(ev/3.05+.3));float fh=ev/nF,cw=mix(1.9,3.3,fract(h*17.3));
      vec2 g=vec2(vW.x/cw,vW.y/fh),id=floor(g),f=fract(g),aa=clamp(fwidth(g)*.75,.0005,.5);float far=smoothstep(.22,.6,max(aa.x,aa.y));
      float st=fract(h*31.7),r1=h21(id+floor(h*971.)),r2=h21(id*1.7+floor(h*433.)+5.);
      bool shop=id.y<.5&&fract(h*7.7)>.5&&ev<13.;vec4 rc=shop?vec4(.05,.04,.95,.76):vec4(.2,.3,.8,.76);
      float ex=step(-.05,vW.y)*step(id.y,nF-.5)*(shop?1.:step(.16,r1));
      float win=box(f,rc,aa)*ex,frm=box(f,rc+vec4(-.035,-.03,.035,.03),aa)*ex;
      float mul=1.-smoothstep(.012,.012+aa.x,abs(f.x-.5))*1.;win=mix(win*(1.-mul*.85),.26*step(id.y,nF-.5),far);frm=mix(frm,.3,far);
      vec3 pal=st<.22?vec3(.42,.36,.27):st<.36?vec3(.52,.49,.43):st<.52?vec3(.31,.255,.19):st<.72?vec3(.13,.082,.05):st<.84?vec3(.23,.235,.235):vec3(.39,.285,.19);
      float dg=distance(vWP.xz,uGoal.xz);bool goal=dg<31.;if(goal)pal=vec3(.30,.235,.165);
      vec2 nq=vec2(vW.x,vW.y)*.13+h;vec4 n=nz(nq),n2=nz(nq*9.);float nr=exp(-length(vWP-cameraPosition)*.03);
      if(st>=.52&&st<.72)pal*=mix(1.,.7+.45*smoothstep(.0,.25,fract(vW.x*6.)),nr);
      pal*=(.78+.36*n.r)*mix(1.,.86+.28*n2.g,nr)*(1.-.28*exp(-max(vW.y,0.)*.9));pal*=mix(1.,.8,(1.-smoothstep(.0,.03+aa.y,f.y))*step(.5,id.y));
      {float bal=step(.62,fract(h*53.))*step(6.5,ev)*step(.5,id.y)*step(id.y,nF-.5);float rl=bal*(1.-smoothstep(.27,.27+aa.y,f.y))*mix(1.,.55+.45*step(.45,fract(vW.x*7.)),nr);pal=mix(pal,pal*.55,rl);win*=1.-rl;frm*=1.-rl;}
      vec3 glass=mix(vec3(.035,.045,.05),vec3(.16,.15,.13),step(.6,r2)*.6)*(1.-.5*smoothstep(rc.w-.12,rc.w,f.y));
      diffuseColor.rgb=mix(mix(pal,vec3(.23,.22,.2),frm*.7),glass,win);
      gWin=win;float ratio=goal?.88:(shop?min(1.,uLit*1.6):uLit);float on=mix(step(r2,ratio)*smoothstep(r1*.75,r1*.75+.2,uNight),ratio*uNight,far);
      gLit=on*win;gWarm=mix(vec3(1.,.40,.10),vec3(1.,.62,.28),fract(r2*7.3))*(.55+.75*fract(r1*5.1))*(.7+.5*n2.r)*(goal?1.35:1.);`,
    rough: 'roughnessFactor=mix(roughnessFactor,.1,gWin*(1.-.6*step(.6,gLit)));',
    emis: 'totalEmissiveRadiance+=gWarm*gLit*.8+diffuseColor.rgb*lampGlow(vW.y)*1.15;'
  });
  M.water = patch(std({ roughness: .1, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }), 'water', {
    color: `vec2 fl=vec2(.05,.022)*uTime;vec4 w1=nz(vWP.xz*.09-fl),w2=nz(vWP.xz*.31-fl*2.3+.4);vec3 gn=normalize(cross(dFdx(vWP),dFdy(vWP)));if(gn.y<0.)gn=-gn;
      vec4 r0=nz(vWP.xz*.024),r1=nz(vWP.xz*.17+.2);rock=smoothstep(.60,.66,r1.r*.62+r0.r*.42+r1.g*.06);
      float foam=smoothstep(.66,.86,w2.g*.6+w1.r*.42+smoothstep(.03,.2,1.-gn.y)*.38+smoothstep(.54,.62,r1.r*.62+r0.r*.42+r1.g*.06)*.22)*(1.-rock);
      diffuseColor.rgb=mix(mix(vec3(.010,.022,.019),vec3(.030,.048,.036),w1.r),vec3(.5,.55,.55),foam*.7);diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.10,.10,.095),vec3(.30,.29,.27),nz(vWP.xz*.8).g),rock);`,
    pars: 'float rock;', rough: 'roughnessFactor=mix(mix(.09,.65,foam),.95,rock);', normal: 'vec2 wg=mix((w1.ba-.5)*.55+(w2.ba-.5)*.75,(nz(vWP.xz*.17+.2).ba-.5)*3.,rock);normal=normalize(normal+(viewMatrix*vec4(-wg.x,0.,-wg.y,0.)).xyz);',
    emis: 'totalEmissiveRadiance+=vec3(1.,.5,.2)*lampGlow(0.)*.05*(.4+w2.g);'
  });
  return M;
}
