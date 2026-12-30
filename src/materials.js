import * as THREE from 'three';
import { patch } from './shared.js';
import { HQ } from './quality.js';
const std = o => new THREE.MeshStandardMaterial({ envMapIntensity: 1, ...o });
const bump = (scale, amt) => `{vec4 q=nz(vWP.xz*${scale});vec2 g=(q.ba-.5)*${amt};normal=normalize(normal+(viewMatrix*vec4(-g.x,0.,-g.y,0.)).xyz);}`;

export function buildMaterials(src) {
  const map = n => { const t = src[n]?.map; if (t) t.anisotropy = HQ ? 16 : 8; return t; };
  const M = {};
  const ground = key => patch(std({ map: map(key), roughness: .96 }), key, {
    pars: 'float pv_;vec2 cobn;', color: `pv_=0.;cobn=vec2(0.);vec3 pc=diffuseColor.rgb*1.55;float gr=smoothstep(.0,.035,pc.g-max(pc.r,pc.b)*1.02);float near=exp(-length(vWP-cameraPosition)*.02);
      vec4 n1=nz(vWP.xz*.021),n2=nz(vWP.xz*.23),n3=nz(vWP.xz*1.7);
      float det=.62+.76*mix(n1.r,n2.g,.6);det*=mix(1.,.55+.9*n3.g,near);
      vec3 grass=mix(vec3(.035,.06,.016),vec3(.10,.135,.04),n2.r)*(.6+.8*n3.r);vec3 soil=mix(vec3(.13,.115,.095),vec3(.2,.19,.165),n2.g);
      pc=mix(pc,mix(soil,grass,gr),near*.6);{vec3 g0=normalize(cross(dFdx(vWP),dFdy(vWP)));float b0=texture2D(uLight,clamp((vWP.xz-vec2(-852.,-348.))/vec2(1200.,1152.),0.,1.)).g,pv=smoothstep(.22,.45,b0)*smoothstep(.95,.985,abs(g0.y))*(1.-gr*.85);pv_=pv;pc=mix(pc,vec3(.185,.18,.168)*(.88+.24*n2.g),pv);det=mix(det,.8+.4*n3.g,pv*.8);}{vec4 fl=flow();if(fl.w>-2.&&fl.w<31.){float sl=normalize(cross(dFdx(vWP),dFdy(vWP))).y,dc=length(vWP-cameraPosition),cw=smoothstep(8.5,6.,fl.w+(n2.r-.5)*5.)*(1.-smoothstep(.3,.6,texture2D(uLight,clamp((vWP.xz-vec2(-852.,-348.))/vec2(1200.,1152.),0.,1.)).g)*step(6.,fl.w)),gw=smoothstep(31.,20.,fl.w)*(1.-cw)*(1.-pv_)*smoothstep(.2,.5,n1.g*.5+n2.r*.7);
        vec3 gc=mix(vec3(.045,.07,.018),vec3(.13,.155,.05),n2.g*.7+n3.r*.5)*(.7+.6*n3.g);pc=mix(pc,gc,gw*.85);det=mix(det,.75+.5*n1.g,gw);
        if(cw>.01){vec4 cb=cobble(vWP.xz*vec2(1.9)+vec2(0.,vWP.y*1.2));vec3 st=mix(vec3(.075,.072,.062),vec3(.235,.225,.20),cb.y)*(.78+.45*n3.g);st=mix(st,vec3(.05,.075,.028),smoothstep(.55,.8,n2.r+.15*n3.r)*.7);float fa=exp(-dc*.018);st*=mix(.72,.16+.84*cb.x,fa);st*=mix(.5,1.,smoothstep(-.2,1.2,fl.w));pc=mix(pc,st,cw);det=mix(det,1.,cw);cobn=cb.zw*cw*fa*cb.x;}}}
      diffuseColor.rgb=pc*det;{vec3 gn=normalize(cross(dFdx(vWP),dFdy(vWP)));vec2 q=(vWP.xz-vec2(-852.,-348.))/vec2(1200.,1152.);float bu=texture2D(uLight,clamp(q,0.,1.)).g,wl=smoothstep(.84,.72,abs(gn.y))*smoothstep(.12,.4,bu);if(wl>.01){vec2 s=vec2(dot(vWP.xz,normalize(vec2(-gn.z,gn.x)+1e-4)),vWP.y)*vec2(2.1,2.5);float rw=floor(s.y);s.x+=mod(rw,2.)*.5+.2*sin(rw*7.);vec2 c=floor(s),w=abs(fract(s)-.5);float j=smoothstep(.5,.36,max(w.x,w.y))*.75+.25;vec3 st=mix(vec3(.10,.10,.09),vec3(.26,.25,.225),h21(c))*(.6+.7*n3.g);st=mix(st,vec3(.045,.07,.025),smoothstep(.5,.75,n2.r)*.6);diffuseColor.rgb=mix(diffuseColor.rgb,st*mix(1.,j,near),wl);}}${key==='terrain_outer'?'{float fs=smoothstep(.985,.93,abs(normalize(cross(dFdx(vWP),dFdy(vWP))).y));vec3 fo=mix(vec3(.016,.034,.011),vec3(.055,.085,.028),nz(vWP.xz*.055).g*.65+n2.r*.35);diffuseColor.rgb=mix(diffuseColor.rgb,fo,fs*.8);}':''}`,
    normal: bump('.35', '1.1*exp(-length(vWP-cameraPosition)*.012)') + 'normal=normalize(normal+(viewMatrix*vec4(-cobn.x,0.,-cobn.y,0.)).xyz*1.5);', emis: 'totalEmissiveRadiance+=(diffuseColor.rgb+.015)*lampGlow(0.)*1.7;'
  });
  M.terrain_core = ground('terrain_core'); M.terrain_outer = ground('terrain_outer');
  M.road_asphalt = patch(std({ color: 0xffffff, roughness: .92, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }), 'road', { bump: '.8',
    color: `vec4 a=nz(vWP.xz*.018),b=nz(vWP.xz*.9),c=nz(vWP.xz*3.1);float nr=exp(-length(vWP-cameraPosition)*.05);
      vec3 as=mix(vec3(.066,.066,.068),vec3(.094,.093,.09),a.r);as*=mix(1.,.72+.56*c.g,nr)*(.93+.14*h21(floor(vWP.xz*90.))*nr);
      float crack=smoothstep(.012,.0,abs(nz(vWP.xz*.021).g-.5))*.22*nr;float patchy=smoothstep(.58,.62,nz(vWP.xz*.011+.3).r);as=mix(as,as*.8,patchy)*(1.-crack);diffuseColor.rgb=as;`,
    rough: 'roughnessFactor=.93;', normal: bump('2.2', '.55*exp(-length(vWP-cameraPosition)*.06)'),
    emis: 'totalEmissiveRadiance+=(diffuseColor.rgb+.02)*lampGlow(0.)*2.6;'
  });
  M.road_paint = patch(std({ roughness: .75, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8 }), 'paint', { vPars: 'varying vec2 vD;', vert: 'vD=uv;', pars: 'varying vec2 vD;', color: `float wr=nz(vWP.xz*.8).g*.6+nz(vWP.xz*.09).r*.4;if(vD.x>.3&&vD.x<.7)diffuseColor.rgb=vec3(.07,.068,.064)*(.6+.8*step(.5,fract(vWP.x*9.))*step(.5,fract(vWP.z*9.)));else{if(wr<.27)discard;diffuseColor.rgb=mix(vec3(.62,.62,.59),vec3(.66,.28,.03),step(.7,vD.x))*(.62+.5*wr);}`, emis: 'totalEmissiveRadiance+=diffuseColor.rgb*lampGlow(0.)*1.5;' });
  M.sidewalk = patch(std({ roughness: .86, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6 }), 'walk', { bump: '1.6', vPars: 'varying vec2 vD;', vert: 'vD=uv;', pars: 'varying vec2 vD;', color: `float U0=vD.x,v=1.-vD.y,nr=exp(-length(vWP-cameraPosition)*.05);vec4 a=nz(vWP.xz*.4),b=nz(vWP.xz*2.6);vec3 k;
      if(U0>6500.){float u=(U0-7000.)*.5;vec2 px=fwidth(vec2(u,v));float jt=1.-smoothstep(.0,.012+px.x,abs(fract(u/.6)-.5)*-.6+.3);float gr=step(fract(u/9.6),.065);vec2 s=vec2(fract(u/9.6)/.065,v);float slot=step(.5,fract(s.x*9.))*step(.18,v)*step(v,.82);k=vec3(.30,.295,.28)*(.72+.45*a.g)*(1.-.55*jt*nr)*(1.-.35*smoothstep(.55,.1,abs(v-.45))*b.g);k=mix(k,vec3(.10,.10,.098)*(1.-.85*slot*nr),gr);}else if(U0>4000.){k=vec3(.29,.285,.27)*(.75+.4*a.g);}else{bool riv=U0>1000.;float u=mod(U0,2000.)*.5;vec2 s=riv?vec2(u/.6,v/.3):vec2(u/.3,v/.3);if(riv)s.x+=mod(floor(s.y),2.)*.5;vec2 c=floor(s),w=abs(fract(s)-.5);vec2 px=fwidth(s);float j=smoothstep(.5,.5-max(.035,px.x),w.x)*smoothstep(.5,.5-max(.035,px.y),w.y);float r=h21(c);
      k=riv?mix(vec3(.20,.195,.185),vec3(.30,.285,.265),r):mix(vec3(.36,.27,.185),vec3(.46,.37,.27),r*.8+.2*step(.5,fract((c.x+c.y)*.25)));k*=mix(.8,mix(.5,1.,j),nr)*(.8+.3*a.g)*(.9+.2*b.g);if(riv){vec2 q=vec2(u/.62,(v-.2)/.6),bq=vec2((v-.2)/.3,u/.1033);bq.x+=mod(floor(bq.y),2.)*.5;float rb=h21(floor(bq));vec2 pq=fwidth(q),pb=fwidth(bq);float fr=smoothstep(.15,.5,max(pb.x,pb.y));float jb=max(smoothstep(.46-pb.x,.5,abs(fract(bq.x)-.5)),smoothstep(.42-pb.y,.5,abs(fract(bq.y)-.5)));k=mix(vec3(.105,.098,.095),vec3(.225,.21,.20),mix(rb,.5,fr))*(1.-.4*jb*(1.-fr))*(.82+.3*a.g);vec2 dq=abs(fract(q+.5)-.5);float wl=max((1.-smoothstep(.016,.016+pq.x,dq.x))*clamp(.032/pq.x,.0,1.),(1.-smoothstep(.016,.016+pq.y,dq.y))*clamp(.032/pq.y,0.,1.)*step(.3,v)*step(v,1.72));k=mix(k,vec3(.52,.51,.48)*(.8+.3*b.g),wl*.85);if(v<.2)k=vec3(.27,.262,.245)*(.75+.4*a.g)*(.9+.2*b.g)*(1.-.5*step(fract(u/2.),.012));}if(!riv&&v<.14)k=vec3(.33,.325,.31)*(.8+.3*a.g)*(1.-.4*step(fract(u/2.),.02));}diffuseColor.rgb=k;`, rough: 'roughnessFactor=.62+.3*a.r;', emis: 'totalEmissiveRadiance+=(diffuseColor.rgb+.01)*lampGlow(0.)*2.2;' });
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
  M.wall_window_emissive = patch(std({ roughness: .84, side: THREE.DoubleSide }), 'wall2', { bump: '1.-gWin',
    vPars: 'attribute vec2 uv1;attribute vec2 uv2;varying vec2 vW;varying vec4 vH;', vert: 'vW=vec2(uv.x,1.-uv.y);vH=vec4(uv1.x,(1.-uv1.y)*60.,uv2.x*2048.,(1.-uv2.y)*100.);',
    pars: `varying vec2 vW;varying vec4 vH;uniform highp sampler2D uFac;float gWin,gLit,gGloss;vec3 gWarm;
      float box(vec2 f,vec4 r,vec2 a){vec2 s=smoothstep(r.xy-a,r.xy+a,f)*(1.-smoothstep(r.zw-a,r.zw+a,f));return s.x*s.y;}
      vec3 goods(float c){vec3 g=c<.36?vec3(.72,.65,.5):c<.58?vec3(.46,.31,.17):c<.70?vec3(.46,.09,.06):c<.78?vec3(.15,.23,.11):c<.85?vec3(.10,.14,.24):vec3(.62,.44,.15);return mix(vec3(dot(g,vec3(.35,.5,.15))),g,.62)*vec3(1.02,1.,.94);}
      float ln(float x,float w,float a){float d=abs(fract(x-.5)-.5);return (1.-smoothstep(w,w+a,d))*clamp(w*2./max(a,1e-4)+.3,0.,1.);}`,
    color: `int bi=int(vH.z)*2;vec4 A=texelFetch(uFac,ivec2(bi%64,bi/64),0),B=texelFetch(uFac,ivec2((bi+1)%64,(bi+1)/64),0);int Sa=int(A.a+.5),S=Sa%32;float lvl=float(Sa/32);bool isShop=B.a>.5;
      vec3 pal=A.rgb,acc=B.rgb;float h=vH.x,ev=max(vH.y,2.6),L=max(vH.w,.5);float nF=lvl>.5?lvl:max(1.,floor(ev/3.05+.3)),fh=ev/nF;
      float cw=S==1?3.7:S==2?3.9:S==3?2.1:S==5?5.2:S==6?4.6:S==7?1.85:S==8?2.5:S==9?12.6:S==10?3.1:mix(2.1,3.3,fract(h*17.3));float nc=max(1.,floor(L/cw));cw=L/nc;
      vec2 g=vec2(vW.x/cw,vW.y/fh),id=floor(g),f=fract(g),aa=clamp(fwidth(g)*.75,.0005,.5);float far=smoothstep(.25,.65,max(aa.x,aa.y)),pxu=fwidth(vW.x),pxv=fwidth(vW.y);
      float r1=h21(id+floor(h*971.)),r2=h21(id*1.7+floor(h*433.)+5.);bool gf=id.y<.5,shopf=gf&&isShop&&S!=9&&S!=3;float top=step(-.05,vW.y)*step(id.y,nF-.5),dist=length(vWP-cameraPosition),nr=exp(-dist*.022);
      vec4 n=nz(vec2(vW.x,vW.y)*.11+h),n2=nz(vec2(vW.x,vW.y)*1.05+h);vec4 rc=vec4(.2,.32,.8,.78);float ex=1.,pane=2.;vec3 fr=acc;
      if(S==0){float k=fract(h*7.1);rc=k<.35?vec4(.06,.36,.94,.76):k<.7?vec4(.2,.34,.8,.78):vec4(.3,.28,.7,.8);pane=k<.35?4.:2.;ex=step(.1,r1);
        if(fract(h*5.3)<=.45){float jn=max(ln(vW.y/fh,.004,pxv/fh),ln((vW.x-L*.5)/3.6,.0025,pxu/3.6));pal*=(1.-.3*jn*nr)*(.95+.1*nz(vW*.9).g)*(1.-.3*smoothstep(.007,.0,abs(nz(vW*.05+h).g-.5))*nr*smoothstep(.5,.62,nz(vW*.031+h*3.).r));} // 吹付け塗装の目地と細いひび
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
      else if(S==10){float k=fract(h*5.7),fd=1.-smoothstep(.06,.2,pxv);
        if(k<.38){float y=fract(vW.y/.23);pal*=mix(1.,(.80+.24*y)*(1.-.45*ln(vW.y/.23,.03,pxv/.23)),fd);} // 下見板(よろい張り)
        else if(k<.6){float rw=floor(vW.y/.15);vec2 b=vec2(vW.x/.45+mod(rw,2.)*.5,vW.y/.15);float j=max(ln(b.x,.02,pxu/.45),ln(b.y,.05,pxv/.15));pal*=mix(1.,(.86+.28*h21(floor(b)))*(1.-.38*j),fd);} // 石積み柄の外装板
        else if(k<.8)pal*=.93+.12*nz(vW*.6).g; // モルタル塗り
        else pal*=mix(1.,.72+.4*smoothstep(.0,.3,abs(fract(vW.x/.15)*2.-1.)),1.-smoothstep(.04,.12,pxu)); // 縦の角波
        rc=gf?vec4(.22,.1,.78,.8):vec4(.26,.34,.74,.78);ex=step(.38,r1);fr=mix(vec3(.45),vec3(.05,.045,.04),step(.4,fract(h*3.3)));pal=mix(pal,pal*vec3(.72,.66,.6),step(.6,fract(h*9.1))*step(vW.y,fh));}
      if(shopf&&S!=2&&S!=4){rc=vec4(.03,.02,.97,.8);ex=1.;pane=S==7?4.:3.;fr=S==7?acc:vec3(.1,.09,.08);}
      if(L<1.5)ex=0.;ex*=top;float win,frm;
      vec3 V=normalize(vWP-cameraPosition),dpx=(vec4(dFdx(-vViewPosition),0.)*viewMatrix).xyz,dpy=(vec4(dFdy(-vViewPosition),0.)*viewMatrix).xyz,N0=normalize(cross(dpx,dpy)),T=normalize(vec3(-N0.z,0.,N0.x)+1e-9);T*=dot(cross(dpy,N0)*dFdx(vW.x)+cross(N0,dpx)*dFdy(vW.x),T)<0.?-1.:1.;float Vn=max(-dot(V,N0),.09),Vx=dot(V,T)/Vn,Vy=V.y/Vn,dep=(shopf?.32:S==7?.06:S==2?.08:.15)*(1.-far);vec2 pf=f+vec2(Vx/cw,Vy/fh)*dep;
      if(S==9){win=0.;frm=0.;pal*=.8+.2*abs(fract(vW.x/.2)*2.-1.);}
      else{win=box(f,rc,aa)*ex;frm=box(f,rc+vec4(-.03,-.022,.03,.022),aa)*ex;}
      float jam=win*(1.-box(pf,rc,aa));float px=(pf.x-rc.x)/max(rc.z-rc.x,.01),py=(pf.y-rc.y)/max(rc.w-rc.y,.01),apx=aa.x/max(rc.z-rc.x,.01),apy=aa.y/max(rc.w-rc.y,.01);float mul=ln(px*pane,.018*pane,apx*pane);
      float ku=0.;if(S==2&&!gf||S==7&&!shopf){float kx=S==2?9.:6.,ky=S==2?6.:4.;ku=max(ln(px*kx,.075,apx*kx),ln(py*ky,.075,apy*ky));ku=mix(ku,.3,smoothstep(.15,.5,apx*kx));mul=max(mul,ku);if(S==2)mul=max(mul,ln(px*3.,.05,apx*3.));}
      if(S==2&&gf){ku=max(ln(px*7.,.06,apx*7.),ln(py*7.,.06,apy*7.));mul=max(mul,mix(ku,.25,smoothstep(.2,.6,apx*7.)));}
      float cov=(rc.z-rc.x)*(rc.w-rc.y);win=mix(win*(1.-mul*.92),cov*.8*ex,far);frm=mix(frm,cov*ex,far);
      float cur=max(step(px,.12+.3*fract(r1*7.)),step(1.-.12-.3*fract(r2*5.),px))*step(.35,r2);float rev=max(1.-smoothstep(.0,.1,1.-py),(1.-smoothstep(.0,.05,px))*.7); // カーテンと、窓の奥行きの影
      vec3 glass=mix(vec3(.03,.04,.046),vec3(.36,.345,.31)*(.8+.2*sin(px*60.)),cur*(shopf?0.:.75));if(S==2||S==7&&!shopf)glass=vec3(.16,.175,.17);
      if(shopf){float rw=L/ceil(L/6.5),rx=mod(vW.x,rw),yy=vW.y,tb=3.4,tc=Vy>0.?(2.72-yy)/Vy:1e3,tf=Vy<0.?-yy/Vy:1e3,ts=Vx>0.?(rw-rx)/Vx:Vx<0.?-rx/Vx:1e3,t=min(min(tb,ts),min(tc,tf));vec3 q=vec3(rx+Vx*t,yy+Vy*t,t);float rid=floor(vW.x/rw)+h*91.;vec3 wl=mix(vec3(.50,.40,.27),vec3(.55,.53,.48),step(.5,fract(rid*.77)));
        if(t==tf)glass=vec3(.30,.23,.16)*(.8+.3*step(.5,fract(q.x*1.6))*step(.5,fract(q.z*1.6)));else if(t==tc)glass=mix(vec3(.42,.38,.32),vec3(1.7,1.5,1.15),step(abs(fract(q.x*.55)-.5),.09)*step(.2,fract(q.z*.9)));
        else{vec2 s=vec2((t==tb?q.x:q.z)*mix(2.6,5.,fract(rid*.37)),q.y*2.5);vec2 si=floor(s),sf=fract(s);float c=h21(vec2(floor(si.x/(3.+floor(fract(rid*.91)*3.))),si.y)+rid),c2=h21(vec2(floor(si.x/3.)+4.,si.y+9.)+rid);vec3 gd=goods(c)*(.86+.22*h21(si+3.7))*(.72+.42*smoothstep(.0,.5,sf.y))*(1.-.35*smoothstep(.25,.5,abs(sf.x-.5)))*(1.+.55*smoothstep(.26,.2,abs(sf.x-.5))*smoothstep(.12,.07,abs(sf.y-.27)));float pl=S==4||S==5||fract(rid*2.31)<.5?1.:0.;if(pl>.5&&t==tb){vec2 w=vec2(fract(q.x*.8),(q.y-1.75)/.42);float fr_=step(abs(w.x-.5),.36)*step(abs(w.y),1.);glass=mix(wl*1.15,mix(goods(h21(vec2(floor(q.x*.8),rid))),vec3(.75,.7,.58),step(abs(w.x-.5),.28)*step(abs(w.y),.8)*step(.35,fract(w.y*4.))),fr_);}else{float hh_=.42+.42*c2,bx=smoothstep(.04,.1,sf.x)*smoothstep(1.,.94,sf.x)*smoothstep(hh_+.03,hh_-.03,sf.y+.10*smoothstep(.3,.5,abs(sf.x-.5)))*step(q.y,2.1);glass=mix(wl*(.35+.3*q.y),mix(mix(vec3(.13,.09,.06)*(.45+.6*sf.y),vec3(.30,.22,.14),smoothstep(.9,.93,sf.y)),gd,bx),step(q.y,2.15));}glass*=mix(1.,.62,t/tb);}
        for(int i=0;i<2;i++){float tk=i==0?.55:1.7,hc=i==0?.86:1.15;vec2 k=vec2(rx+Vx*tk,yy+Vy*tk);if(tk<t&&k.x>.3&&k.x<rw-(i==0?1.5:.4)&&k.y<hc){float top_=smoothstep(hc-.26,hc-.24,k.y);vec2 s=vec2(k.x*(i==0?8.:6.),floor(k.y*7.));float c=h21(vec2(floor(s.x/4.),s.y)+rid+float(i)*9.);vec3 gd=goods(c)*(.8+.3*h21(floor(s)))*(.65+.5*smoothstep(.5,.2,abs(fract(s.x)-.5)));glass=mix(mix(vec3(.24,.16,.10),vec3(.55,.5,.42),step(.5,fract(rid*1.3))),gd*mix(.45,1.,smoothstep(.0,.14,.5-abs(fract(s.x)-.5))),top_)*(i==0?1.:.75);break;}}
        glass*=.55;float nor=step(.45,fract(h*37.))*step(1.95,vW.y)*step(vW.y,2.42)*step(.03,abs(fract(vW.x/.42)-.5)*2.*.42);vec3 nc_=mix(vec3(.035,.055,.13),vec3(.55,.52,.45),step(.55,fract(h*23.)));glass=mix(glass,nc_*(.8+.25*sin(vW.x*30.)),nor*(1.-far));}
      glass*=1.-(shopf?.15:.45)*rev*(1.-far);
      float stain=smoothstep(.52,.85,nz(vec2(vW.x*.42+h,vW.y*.025)).r)*smoothstep(.0,.5,vW.y/ev);
      pal*=(.84+.26*n.r)*mix(1.,.9+.2*n2.g,nr)*(1.-.24*exp(-abs(vW.y)*1.1));if(S!=2&&S!=3&&S!=5&&S!=9)pal*=1.-.24*stain;
      pal*=1.-.16*(1.-smoothstep(.0,.02+aa.y,f.y))*step(.5,id.y)*(1.-far)*(S==0||S==10?1.:0.);
      if(S!=2&&S!=3){float ed=min(vW.x,L-vW.x),ux=(f.x-rc.x)/max(rc.z-rc.x,.01),bl_=(rc.y-f.y)*fh,sd=min(abs(ux),abs(ux-1.))*cw*(rc.z-rc.x);
        pal*=1.-.2*exp(-max(ed,0.)*3.2)*(.4+n2.r)*nr;pal*=1.-.26*exp(-max(ev-vW.y,0.)*1.5)*(.35+n.g);
        pal*=1.-.34*ex*step(0.,bl_)*exp(-bl_*1.3)*exp(-sd*sd*90.)*(.3+n2.g)*(1.-far); // 窓台の両端から垂れる雨だれ
        pal=mix(pal,vec3(.062,.074,.04),smoothstep(.62,.0,abs(vW.y+.1)+.55*(n.g-.35))*.42);}
      float shut=0.,lat_=0.,ty=1.;if(shopf&&S!=4&&S!=5){float rw=L/ceil(L/6.5);ty=fract(h*61.3+floor(vW.x/rw)*.377);shut=step(ty,.1)*win/(1.-mul*.92+1e-3);shut=clamp(shut,0.,1.);
        if(ty>.1&&ty<.4){float k=vW.x/.13;lat_=win*max((1.-smoothstep(.17,.17+pxu/.13,abs(fract(k)-.5)))*step(.62,vW.y),step(vW.y,.62));lat_=mix(lat_,win*.5,smoothstep(.25,.6,pxu/.13));}}
      vec3 jc=pal*(pf.y>rc.w?.28:pf.y<rc.y?.95:.5);diffuseColor.rgb=mix(mix(pal,fr,frm*.92),glass,win);diffuseColor.rgb=mix(diffuseColor.rgb,jc,jam);win*=1.-jam;if(shut>0.){vec3 sc=mix(vec3(.34,.35,.34),mix(vec3(.40,.36,.28),vec3(.17,.23,.21),step(.6,fract(h*7.7))),step(.4,fract(h*3.1)));float sy=fract(vW.y/.085);diffuseColor.rgb=mix(diffuseColor.rgb,sc*mix(.92,.62+.5*sy,1.-smoothstep(.2,.7,pxv/.085))*(.85+.25*n.g),shut);win*=1.-shut;}if(lat_>0.){diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.10,.062,.036),vec3(.05,.034,.024),step(.5,fract(h*3.7)))*(.7+.6*nz(vec2(vW.x*2.,vW.y*.2)).g),lat_);win*=1.-lat_;}gWin=win*(1.-cur*.6);${HQ ? 'if(win<.5){float dg=exp(-length(vWP-cameraPosition)*.07);diffuseColor.rgb*=1.+((nz(vW*1.9+h).g-.5)*.32+(h21(floor(vW*160.))-.5)*.1)*dg;}' : ''}gGloss=S==5||S==6?.55:.86;
      float ratio=S==2?.93:(shopf?min(1.,uLit*1.7):S==1?min(1.,uLit*1.15):S==10?uLit*.8:uLit);float on=mix(step(r2,ratio)*smoothstep(r1*.75,r1*.75+.2,uNight),ratio*uNight,far);
      gLit=on*win;vec3 wc=S==2?vec3(1.,.60,.17):mix(vec3(1.,.42,.12),vec3(1.,.66,.33),fract(r2*7.3));gWarm=wc*(.55+.7*fract(r1*5.1))*(S==2?1.05:1.)*(cur>.5?.75:1.)*(shopf?1.7:1.)*(.8+.35*py);
      if(S==2){gWarm+=0.;}`,
    normal: `{vec4 q=nz(vW*1.35+h),q2=nz(vW*4.1);float am=(S==0||S==1||S==10||S==7?.42:.16)*(1.-gWin)*exp(-dist*.06);normal=normalize(normal+(viewMatrix*vec4(T*((q.b-.5)+(q2.b-.5)*.8)+vec3(0.,1.,0.)*((q.a-.5)+(q2.a-.5)*.8),0.)).xyz*-am);}`,
    rough: 'roughnessFactor=mix(gGloss,.08,gWin*(1.-.6*step(.6,gLit)));',
    emis: 'totalEmissiveRadiance+=(shopf?gWarm*glass*3.2:gWarm)*gLit*.85+diffuseColor.rgb*lampGlow(vW.y)*1.15;if(S==2)totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.55,.2)*uNight*.5*(1.-gWin);if(S==3)totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.6,.28)*uNight*.55*smoothstep(ev*.35,ev,vW.y)*(1.-gWin);if(shopf)totalEmissiveRadiance+=glass*gWin*.55*(1.-uNight);'
  });
  // 手すり・ひさし・歩道橋など立体部材 (uv.x=色番号)
  M.detail_parts = patch(std({ roughness: .7, side: THREE.DoubleSide }), 'detail', { bump: '1.',
    vPars: 'varying vec2 vD;', vert: 'vD=uv;', pars: 'varying vec2 vD;uniform highp sampler2D uFac;int pI;float ln2(float x){return 1.-smoothstep(.03,.07,abs(fract(x-.5)-.5));}',
    color: `pI=int(vD.x*32.);float du0=vWP.x*.71+vWP.z*.71;vec3 C[17]=vec3[17](vec3(.60,.53,.40),vec3(.022,.021,.02),vec3(.27,.15,.075),vec3(.62,.61,.58),vec3(.085,.06,.045),vec3(.07,.10,.11),vec3(.045,.13,.30),vec3(.012,.15,.10),vec3(.40,.035,.03),vec3(.075,.06,.052),vec3(.36,.35,.33),vec3(.55,.20,.05),vec3(.6,.5,.36),vec3(.20,.205,.21),vec3(.52,.42,.29),vec3(.10,.095,.085),vec3(.8,.7,.5));
      vec3 dc=pI==22?vec3(.075,.092,.115):pI==23?vec3(.50,.375,.29):pI==20?vec3(.085,.06,.045)*(.6+.8*step(.12,fract(vWP.y*7.))*nz(vec2(du0*.3,vWP.y*2.)).g*1.3):pI==21?vec3(.018,.024,.027):pI==19?vec3(.15,.05,.034)*(.75+.4*step(.15,fract(du0*3.4))):pI==18?vec3(.055,.036,.024)*(.35+1.5*step(.45,fract((vWP.x*.72+vWP.z*.69)*5.))):pow(C[clamp(pI,0,16)],vec3(1.25));float du=vWP.x*.71+vWP.z*.71,dn=exp(-length(vWP-cameraPosition)*.03);vec3 gn=normalize(cross(dFdx(vWP),dFdy(vWP)));vec2 tu=abs(gn.y)>.7?vWP.xz:vec2(dot(vWP.xz,normalize(vec2(-gn.z,gn.x)+1e-4)),vWP.y);vec4 a=nz(tu*.35),a2=nz(tu*vec2(1.7,.55));if(pI>=24&&pI<=27){int id=int((1.-vD.y)*2048.),k=pI>25?4096+id:id*2+(pI-24);dc=texelFetch(uFac,ivec2(k%64,k/64),0).rgb;if(pI>25){float g=dot(dc,vec3(.33));dc=mix(vec3(g),dc,.92)*(pI==27?.62:.95);}else dc*=.92;}dc*=(.78+.44*a.g)*mix(1.,.86+.28*a2.g,dn);
      if(pI==1)dc*=mix(1.,.45+1.6*step(.5,fract(du*7.)),dn);if(pI==2)dc*=mix(1.,.7+.5*step(.18,fract(vWP.y*6.)),dn);if(pI==6||pI==13)dc*=mix(1.,.82+.3*step(.12,fract(du*2.2)),dn);if(pI==12&&distance(vWP.xz,uGoal.xz)<34.){float bx=du*1.4/.5,by=vWP.y/.22;dc*=1.-.3*max(ln2(bx+mod(floor(by),2.)*.5),ln2(by));}diffuseColor.rgb=dc;`,
    rough: 'roughnessFactor=pI==5||pI==21?.12:pI==13||pI==6?.72:pI==4?.5:.78;',
    emis: `totalEmissiveRadiance+=diffuseColor.rgb*lampGlow(2.)*1.3;if(pI==12)totalEmissiveRadiance+=vec3(1.,.62,.28)*uNight*(distance(vWP.xz,uGoal.xz)<34.?dc*1.5:vec3(.32));if(pI==16)totalEmissiveRadiance+=vec3(1.,.72,.34)*(uNight*1.5+.12);
      if(distance(vWP.xz,uGoal.xz)<34.&&(pI<3||pI==15))totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.6,.22)*uNight*.6;`
  });
  M.glass_rail = std({ color: '#6fa3a0', roughness: .06, transparent: true, opacity: .34, side: THREE.DoubleSide, depthWrite: false });
  M.water = patch(std({ envMapIntensity: .5, roughness: .1, metalness: 0, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }), 'water', {
    pars: `float foam,bed;vec2 wg;
      vec4 adv(vec2 p,vec2 d,float ph,float sc){vec2 o=-d*ph*2.6;vec4 s=vec4(0.);for(int k=0;k<${HQ ? 5 : 3};k++)s+=nz((p+o+d*(float(k)-${HQ ? '2.' : '1.'})*${HQ ? '.42' : '.7'})*sc);return s/${HQ ? '5.' : '3.'};}`,
    color: `vec4 fl=flow();vec3 gn=normalize(cross(dFdx(vWP),dFdy(vWP)));if(gn.y<0.)gn=-gn;float dist=length(vWP-cameraPosition),steep=smoothstep(.12,.55,1.-gn.y),edge=-fl.w,j=nz(vWP.xz*.03).r;
      float p0=fract(uTime*.42+j),p1=fract(p0+.5),w=abs(p0*2.-1.);vec4 a=mix(adv(vWP.xz,fl.xy,p0,.16),adv(vWP.xz+3.7,fl.xy,p1,.16),w),b=mix(adv(vWP.xz,fl.xy,p0,.62),adv(vWP.xz+1.9,fl.xy,p1,.62),w);
      vec4 c=nz(vWP.xz*1.7-fl.xy*uTime*.55),big=nz(vWP.xz*.021);float rap=smoothstep(.42,.75,big.r)*.32; // 瀬
      float src=max(fl.z,rap);foam=smoothstep(1.0,.34,1.-src*.86+(b.g-.5)*1.7+(a.g-.5)*1.+.2-(c.g-.5)*.5)*mix(.62,1.,smoothstep(.6,.95,fl.z));foam=max(foam,steep*(.55+.6*b.g));foam=max(foam,smoothstep(.55,.0,edge)*smoothstep(.42,.6,b.g)*.7);foam*=mix(.75+.5*c.g,1.,smoothstep(20.,70.,dist));
      vec4 cb=cobble(vWP.xz*1.6);bed=smoothstep(2.6,.3,edge+(big.g-.5)*1.5)*(1.-foam);vec3 deep=mix(vec3(.010,.026,.023),vec3(.026,.050,.040),a.r),st=mix(vec3(.05,.052,.04),vec3(.13,.125,.10),cb.y)*(.35+.65*cb.x);
      diffuseColor.rgb=mix(mix(deep,st*vec3(.75,.95,.85),bed*.75),vec3(.62,.66,.66)*(.72+.45*b.r),foam*.92);wg=(a.ba-.5)*1.5+(b.ba-.5)*1.3+(c.ba-.5)*.5*exp(-dist*.03);`,
    spec: '.34', rough: 'roughnessFactor=mix(.07,.8,foam);', normal: 'normal=normalize(normal+(viewMatrix*vec4(-wg.x,0.,-wg.y,0.)).xyz*(1.-.4*foam)*(.5+.6*rap+.9*fl.z));',
    emis: 'totalEmissiveRadiance+=vec3(1.,.5,.2)*lampGlow(0.)*.05*(.4+b.g)+foam*vec3(1.,.6,.3)*lampGlow(0.)*.25;'
  });
  return M;
}
