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
  // 外壁: 建物ごとの対応表(facades.json)を参照し、実物の写真から読み取った造りを描き分ける
  M.wall_window_emissive = patch(std({ roughness: .84, side: THREE.DoubleSide }), 'wall2', {
    vPars: 'attribute vec2 uv1;attribute vec2 uv2;varying vec2 vW;varying vec4 vH;', vert: 'vW=vec2(uv.x,1.-uv.y);vH=vec4(uv1.x,(1.-uv1.y)*60.,uv2.x*2048.,(1.-uv2.y)*100.);',
    pars: `varying vec2 vW;varying vec4 vH;uniform highp sampler2D uFac;float gWin,gLit,gGloss;vec3 gWarm;
      float box(vec2 f,vec4 r,vec2 a){vec2 s=smoothstep(r.xy-a,r.xy+a,f)*(1.-smoothstep(r.zw-a,r.zw+a,f));return s.x*s.y;}
      float ln(float x,float w,float a){float d=abs(fract(x-.5)-.5);return (1.-smoothstep(w,w+a,d))*clamp(w*2./max(a,1e-4)+.3,0.,1.);}`,
    color: `int bi=int(vH.z)*2;vec4 A=texelFetch(uFac,ivec2(bi%64,bi/64),0),B=texelFetch(uFac,ivec2((bi+1)%64,(bi+1)/64),0);int S=int(A.a+.5);bool isShop=B.a>.5;
      vec3 pal=A.rgb,acc=B.rgb;float h=vH.x,ev=max(vH.y,2.6),L=max(vH.w,.5);float nF=max(1.,floor(ev/3.05+.3)),fh=ev/nF;
      float cw=S==1?3.7:S==2?3.9:S==3?2.1:S==5?5.2:S==6?4.6:S==7?1.85:S==8?2.5:S==9?12.6:S==10?3.1:mix(2.1,3.3,fract(h*17.3));float nc=max(1.,floor(L/cw));cw=L/nc;
      vec2 g=vec2(vW.x/cw,vW.y/fh),id=floor(g),f=fract(g),aa=clamp(fwidth(g)*.75,.0005,.5);float far=smoothstep(.25,.65,max(aa.x,aa.y)),pxu=fwidth(vW.x),pxv=fwidth(vW.y);
      float r1=h21(id+floor(h*971.)),r2=h21(id*1.7+floor(h*433.)+5.);bool gf=id.y<.5,shopf=gf&&isShop&&S!=9&&S!=3;float top=step(-.05,vW.y)*step(id.y,nF-.5),dist=length(vWP-cameraPosition),nr=exp(-dist*.022);
      vec4 n=nz(vec2(vW.x,vW.y)*.11+h),n2=nz(vec2(vW.x,vW.y)*1.05+h);vec4 rc=vec4(.2,.32,.8,.78);float ex=1.,pane=2.;vec3 fr=acc;
      if(S==0){float k=fract(h*7.1);rc=k<.35?vec4(.06,.36,.94,.76):k<.7?vec4(.2,.34,.8,.78):vec4(.3,.28,.7,.8);pane=k<.35?4.:2.;ex=step(.1,r1);
        if(fract(h*5.3)>.45){float j=max(ln(vW.x/.24,.02,pxu/.24),ln(vW.y/.075,.05,pxv/.075));pal*=1.-.42*j*nr*(1.-smoothstep(.02,.07,pxv));} // 小口タイル
        pal=mix(pal,acc,step(.72,fract(h*13.7))*step(f.y,.1)*step(.5,id.y));fr=vec3(.1,.095,.09);}
      else if(S==1){rc=vec4(.05,.03,.95,.74);pane=3.;fr=acc;pal=mix(pal,pal*.72,step(.96,f.x)+step(f.x,.04));}
      else if(S==2){rc=gf?vec4(.04,.03,.96,.86):vec4(.25,.12,.985,.86);pane=1.;fr=vec3(.012);float gr=fract(vW.x/.3);pal*=(.72+.28*smoothstep(.0,.16,gr))*(.8+.4*nz(vec2(vW.x*2.3,vW.y*.12)).g);pal=mix(pal,vec3(.55,.49,.38),step(.93,f.y));}
      else if(S==3){bool up=vW.y>ev*.42;rc=vec4(.3,.0,.72,.92);ex=up?step(.42,fract(id.x*.137+h))*step(id.y,nF-1.5+.6):0.;pane=1.;fr=vec3(.05);float j=max(ln(vW.x/.9,.012,pxu/.9),ln(vW.y/2.4,.006,pxv/2.4));pal*=1.-.35*j;pal=mix(pal,pal*vec3(.8,.74,.68),step(vW.y,1.2));if(!up&&fract(id.x*.31)>.55)pal=mix(pal,vec3(.06,.05,.045),ln(vW.x/.16,.27,pxu/.16)*step(1.2,vW.y)*step(vW.y,3.));}
      else if(S==4){if(vW.y<3.5){pal=acc*(1.-.3*max(ln(vW.x/.4,.02,pxu/.4),ln(vW.y/.4,.02,pxv/.4)));rc=vec4(.06,.02,.94,.95);pane=2.;}else{float k=fract(vW.x/.2);pal=mix(pal*(.55+1.1*h21(vec2(floor(vW.x/.2),3.))),vec3(.012,.01,.01),mix(step(.56,k),.44,smoothstep(.03,.12,pxu)));rc=vec4(.1,.15,.9,.85);ex=step(.86,fract(id.x*.29+h));}fr=vec3(.05);}
      else if(S==5){float j=max(ln(vW.x/1.8,.008,pxu/1.8),ln(vW.y/.75,.012,pxv/.75));pal*=1.-.25*j;rc=vec4(.12,.4,.88,.8);pane=2.;ex=step(.35,r1);fr=acc;}
      else if(S==6){pal*=.75+.5*abs(fract(vW.x/.09)*2.-1.)*nr+.25*(1.-nr);rc=vec4(.05,.34,.95,.78);pane=4.;fr=vec3(.02);}
      else if(S==7){float p=max(1.-smoothstep(.055,.055+aa.x,min(f.x,1.-f.x)),1.-smoothstep(.045,.045+aa.y,min(f.y,1.-f.y)));bool lat=r1>.42;rc=lat?vec4(.07,.12,.93,.84):vec4(.0);pane=1.;pal*=.82+.36*n2.g;if(!lat&&r2>.62)pal=mix(acc*1.5,acc*.8,ln(vW.x/.15,.1,pxu/.15));pal=mix(pal,acc,p);fr=acc;ex=lat?1.:0.;}
      else if(S==8){float row=floor(vW.y/.075);float j=max(ln(vW.x/.22+mod(row,2.)*.5,.03,pxu/.22),ln(vW.y/.075,.08,pxv/.075));pal*=.75+.5*h21(vec2(floor(vW.x/.22+mod(row,2.)*.5),row))*nr+.25*(1.-nr);pal=mix(pal,acc*.7,j*.5*nr*(1.-smoothstep(.02,.07,pxv)));rc=vec4(.18,.24,.82,.84);pane=3.;fr=acc;pal=mix(pal,acc,step(f.y,.07)*step(.5,id.y));}
      else if(S==10){float j=ln(vW.y/.23,.03,pxv/.23);pal*=1.-.3*j*(1.-smoothstep(.06,.2,pxv));rc=gf?vec4(.22,.1,.78,.8):vec4(.26,.34,.74,.78);ex=step(.38,r1);fr=mix(vec3(.45),vec3(.05,.045,.04),step(.4,fract(h*3.3)));pal=mix(pal,pal*vec3(.72,.66,.6),step(.6,fract(h*9.1))*step(vW.y,fh));}
      if(shopf&&S!=2&&S!=4){rc=vec4(.03,.02,.97,.8);ex=1.;pane=S==7?4.:3.;fr=S==7?acc:vec3(.1,.09,.08);}
      if(L<1.5)ex=0.;ex*=top;float win,frm,arch=0.;
      if(S==9){float x=f.x*2.-1.,y=vW.y,lim=1.1+(ev-2.6)*sqrt(max(0.,1.-x*x));arch=smoothstep(lim+pxv,lim-pxv,y)*step(.9,y)*step(4.,L);win=0.;frm=0.;pal*=.8+.2*abs(fract(vW.x/.2)*2.-1.);pal=mix(pal,vec3(.8),(1.-smoothstep(.22,.22+pxv,abs(y-lim)))*step(.9,y));
        vec3 in_=vec3(.035,.033,.03);float tr=step(1.1,y)*step(y,3.6);in_=mix(in_,vec3(.62,.6,.56),tr);in_=mix(in_,vec3(.42,.05,.03),tr*step(1.5,y)*step(y,1.75));in_=mix(in_,vec3(.03,.04,.05),step(2.2,y)*step(y,2.95)*step(.1,fract(vW.x/2.)));pal=mix(pal,in_,arch);}
      else{win=box(f,rc,aa)*ex;frm=box(f,rc+vec4(-.03,-.022,.03,.022),aa)*ex;}
      float px=(f.x-rc.x)/max(rc.z-rc.x,.01),py=(f.y-rc.y)/max(rc.w-rc.y,.01),apx=aa.x/max(rc.z-rc.x,.01),apy=aa.y/max(rc.w-rc.y,.01);float mul=ln(px*pane,.018*pane,apx*pane);
      float ku=0.;if(S==2&&!gf||S==7&&!shopf){float kx=S==2?9.:6.,ky=S==2?6.:4.;ku=max(ln(px*kx,.075,apx*kx),ln(py*ky,.075,apy*ky));ku=mix(ku,.3,smoothstep(.15,.5,apx*kx));mul=max(mul,ku);if(S==2)mul=max(mul,ln(px*3.,.05,apx*3.));}
      if(S==2&&gf){ku=max(ln(px*7.,.06,apx*7.),ln(py*7.,.06,apy*7.));mul=max(mul,mix(ku,.25,smoothstep(.2,.6,apx*7.)));}
      float cov=(rc.z-rc.x)*(rc.w-rc.y);win=mix(win*(1.-mul*.92),cov*.8*ex,far);frm=mix(frm,cov*ex,far);
      float cur=max(step(px,.12+.3*fract(r1*7.)),step(1.-.12-.3*fract(r2*5.),px))*step(.35,r2);float rev=max(1.-smoothstep(.0,.1,1.-py),(1.-smoothstep(.0,.05,px))*.7); // カーテンと、窓の奥行きの影
      vec3 glass=mix(vec3(.03,.04,.046),vec3(.36,.345,.31)*(.8+.2*sin(px*60.)),cur*(shopf?0.:.75));if(S==2||S==7&&!shopf)glass=vec3(.16,.175,.17);
      if(shopf){vec2 q=vec2(vW.x*2.6,vW.y*3.2);float c=h21(floor(q)+h*50.);glass=mix(vec3(.045,.038,.03),mix(vec3(.45,.3,.14),vec3(.5,.12,.07),step(.6,c))*(.4+.9*c),step(.35,c)*step(vW.y,1.5)*nr);}
      glass*=1.-.62*rev*(1.-far);
      float stain=smoothstep(.52,.85,nz(vec2(vW.x*.42+h,vW.y*.025)).r)*smoothstep(.0,.5,vW.y/ev);
      pal*=(.84+.26*n.r)*mix(1.,.9+.2*n2.g,nr)*(1.-.24*exp(-max(vW.y,0.)*1.1));if(S!=2&&S!=3&&S!=5&&S!=9)pal*=1.-.24*stain;
      pal*=1.-.16*(1.-smoothstep(.0,.02+aa.y,f.y))*step(.5,id.y)*(1.-far)*(S==0||S==10?1.:0.);
      diffuseColor.rgb=mix(mix(pal,fr,frm*.92),glass,win);gWin=win*(1.-cur*.6);gGloss=S==5||S==6?.55:.86;
      float ratio=S==2?.93:(shopf?min(1.,uLit*1.7):S==1?min(1.,uLit*1.15):S==10?uLit*.8:uLit);float on=mix(step(r2,ratio)*smoothstep(r1*.75,r1*.75+.2,uNight),ratio*uNight,far);
      gLit=on*win;vec3 wc=S==2?vec3(1.,.60,.17):mix(vec3(1.,.42,.12),vec3(1.,.66,.33),fract(r2*7.3));gWarm=wc*(.55+.7*fract(r1*5.1))*(S==2?1.05:1.)*(cur>.5?.75:1.)*(shopf?1.25*(.5+glass.r*2.2):1.)*(.8+.35*py);
      if(S==9)gWarm=vec3(1.,.75,.45)*.6;if(S==9)gLit=arch*uNight*(.35+.65*step(2.2,vW.y)*step(vW.y,2.95));if(S==2){gWarm+=0.;}`,
    rough: 'roughnessFactor=mix(gGloss,.08,gWin*(1.-.6*step(.6,gLit)));',
    emis: 'totalEmissiveRadiance+=gWarm*gLit*.85+diffuseColor.rgb*lampGlow(vW.y)*1.15;if(S==2)totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.55,.2)*uNight*.5*(1.-gWin);if(S==3)totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.6,.28)*uNight*.55*smoothstep(ev*.35,ev,vW.y)*(1.-gWin);if(shopf)totalEmissiveRadiance+=glass*gWin*.12*(1.-uNight);'
  });
  // 手すり・ひさし・歩道橋など立体部材 (uv.x=色番号)
  M.detail_parts = patch(std({ roughness: .7, side: THREE.DoubleSide }), 'detail', {
    vPars: 'varying vec2 vD;', vert: 'vD=uv;', pars: 'varying vec2 vD;int pI;float ln2(float x){return 1.-smoothstep(.03,.07,abs(fract(x-.5)-.5));}',
    color: `pI=int(vD.x*32.);vec3 C[17]=vec3[17](vec3(.60,.53,.40),vec3(.022,.021,.02),vec3(.27,.15,.075),vec3(.62,.61,.58),vec3(.085,.06,.045),vec3(.07,.10,.11),vec3(.045,.13,.30),vec3(.012,.15,.10),vec3(.40,.035,.03),vec3(.075,.06,.052),vec3(.36,.35,.33),vec3(.55,.20,.05),vec3(.6,.5,.36),vec3(.20,.205,.21),vec3(.52,.42,.29),vec3(.10,.095,.085),vec3(.8,.7,.5));
      vec3 dc=pow(C[clamp(pI,0,16)],vec3(1.25));float du=vWP.x*.71+vWP.z*.71,dn=exp(-length(vWP-cameraPosition)*.03);vec4 a=nz(vec2(vWP.x+vWP.y*.6,vWP.z+vWP.y*.6)*.35);dc*=.78+.44*a.g;
      if(pI==1)dc*=mix(1.,.45+1.6*step(.5,fract(du*7.)),dn);if(pI==2)dc*=mix(1.,.7+.5*step(.18,fract(vWP.y*6.)),dn);if(pI==6||pI==13)dc*=mix(1.,.82+.3*step(.12,fract(du*2.2)),dn);if(pI==12&&distance(vWP.xz,uGoal.xz)<34.){float bx=du*1.4/.5,by=vWP.y/.22;dc*=1.-.3*max(ln2(bx+mod(floor(by),2.)*.5),ln2(by));}diffuseColor.rgb=dc;`,
    rough: 'roughnessFactor=pI==5?.12:pI==13||pI==6?.72:pI==4?.5:.78;',
    emis: `totalEmissiveRadiance+=diffuseColor.rgb*lampGlow(2.)*1.3;if(pI==12)totalEmissiveRadiance+=vec3(1.,.62,.28)*uNight*(distance(vWP.xz,uGoal.xz)<34.?dc*1.5:vec3(.32));if(pI==16)totalEmissiveRadiance+=vec3(1.,.72,.34)*(uNight*1.5+.12);
      if(distance(vWP.xz,uGoal.xz)<34.&&(pI<3||pI==15))totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.6,.22)*uNight*.6;`
  });
  M.glass_rail = std({ color: '#6fa3a0', roughness: .06, transparent: true, opacity: .34, side: THREE.DoubleSide, depthWrite: false });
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
