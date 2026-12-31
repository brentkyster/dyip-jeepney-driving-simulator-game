// Streams a real city around the player: ground, roads, buildings, rails, trees, wires. All from OpenStreetMap + terrain data.
import * as THREE from 'three';
const CH=160, V3=THREE.Vector3;
export const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const hash=(x,y)=>{let h=(x*374761393+y*668265263)|0;h=Math.imul(h^h>>>13,1274126177);return((h^h>>>16)>>>0)/4294967296};
const PASTEL=['#e6d8bd','#d9b79a','#cfd3c0','#b9c6c9','#e2dccf','#c9b48f','#d8c7b8','#a9b7a2','#efe6d2','#c2a08a','#b4bcc0','#cdb7a6'].map(c=>new THREE.Color(c));
const ROOF=['#b9bcbc','#94604a','#6f8272','#a3a8aa','#8a4a3c','#7a8894','#b8ad98'].map(c=>new THREE.Color(c));
const RANK={service:0,minor:1,raceway:1,tertiary:2,secondary:3,busway:3,primary:4,trunk:5,motorway:5};

import {facades} from './facade.js';
class Buf{ constructor(){this.p=[];this.n=[];this.u=[];this.c=[];this.i=[]}
  v(x,y,z,nx,ny,nz,u,v,c){this.p.push(x,y,z);this.n.push(nx,ny,nz);this.u.push(u,v);if(c)this.c.push(c.r,c.g,c.b);return this.p.length/3-1}
  q(a,b,c,d){this.i.push(a,b,c,a,c,d)}
  geo(){if(!this.i.length)return null;const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(this.p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(this.n,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(this.u,2));if(this.c.length)g.setAttribute('color',new THREE.Float32BufferAttribute(this.c,3));g.setIndex(this.p.length/3>65535?new THREE.Uint32BufferAttribute(this.i,1):new THREE.Uint16BufferAttribute(this.i,1));return g}
  box(cx,cy,cz,sx,sy,sz,ax,az,c){ // oriented box; (ax,az) = unit forward for sz
    const rx=az,rz=-ax,h=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>[cx+rx*a*sx/2+ax*b*sz/2,cz+rz*a*sx/2+az*b*sz/2]);
    for(let k=0;k<4;k++){const a=h[k],b=h[(k+1)%4],nx=(a[0]+b[0])/2-cx,nz=(a[1]+b[1])/2-cz,l=Math.hypot(nx,nz)||1,w=Math.hypot(a[0]-b[0],a[1]-b[1])/4;
      const i=[this.v(a[0],cy-sy/2,a[1],nx/l,0,nz/l,0,0,c),this.v(b[0],cy-sy/2,b[1],nx/l,0,nz/l,w,0,c),this.v(b[0],cy+sy/2,b[1],nx/l,0,nz/l,w,sy/4,c),this.v(a[0],cy+sy/2,a[1],nx/l,0,nz/l,0,sy/4,c)];this.q(i[3],i[2],i[1],i[0])}
    for(const s of[1,-1]){const i=h.map(p=>this.v(p[0],cy+s*sy/2,p[1],0,s,0,p[0]/4,p[1]/4,c));s>0?this.q(i[3],i[2],i[1],i[0]):this.q(...i)}
  }
}
function canvas(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c}
function tex(c,o={}){const t=new THREE.CanvasTexture(c);t.colorSpace=o.lin?THREE.NoColorSpace:THREE.SRGBColorSpace;t.wrapS=o.ws??THREE.RepeatWrapping;t.wrapT=THREE.RepeatWrapping;t.anisotropy=o.an||4;return t}

export function makeTextures(img,q){
  const an=q.aniso,T={};
  const rep=(k,lin)=>{const t=new THREE.Texture(img[k]);t.colorSpace=lin?THREE.NoColorSpace:THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=an;t.needsUpdate=true;return t};
  for(const k of['shop','shut','concrete','grass','roof','asphalt'])T[k]=rep(k);
  T.asphalt_n=rep('asphalt_n',true);
  Object.assign(T,facades(img,an));
  // far skyline (or mountains), drawn once
  T.skyline=(mt)=>{const mk=glow=>{const t=tex(canvas(2048,256,(g,W,H)=>{g.clearRect(0,0,W,H);const r=rng(mt?12:21);if(mt){for(const[k,a]of[[.62,.45],[.42,.7],[.25,1]]){g.fillStyle=glow?'#000':`rgba(255,255,255,${a})`;g.beginPath();g.moveTo(0,H);for(let x=0;x<=W;x+=16)g.lineTo(x,H-H*k*(.72+.28*Math.sin(x/W*6.283*3+k*9)*Math.cos(x/W*6.283*5+k*4)+.1*Math.sin(x/W*6.283*17)));g.lineTo(W,H);g.fill();if(glow){for(let i=0;i<120;i++){g.fillStyle='#ffd58a';g.fillRect(r()*W,H-H*k*.6*r(),2,2)}}}return}
    for(const[n,k,a]of[[90,.95,.5],[120,.6,1]])for(let i=0;i<n;i++){const w=14+r()*34,h=H*k*(.25+.75*r()**2.2),x=(i+r())*W/n;g.fillStyle=glow?'#000':`rgba(255,255,255,${a})`;g.fillRect(x,H-h,w,h);if(r()<.3)g.fillRect(x+w*.45,H-h-12,3,12);if(glow)for(let y=H-h+5;y<H;y+=7)for(let u=x+3;u<x+w-3;u+=6)if(r()<.3){g.fillStyle=['#ffcf7a','#ffe9c0','#bfe0ff'][r()*3|0];g.fillRect(u,y,3,3)}}}));t.wrapT=THREE.ClampToEdgeWrapping;return t};return[mk(0),mk(1)]};
  // leaves
  const leaf=(base,n,f)=>{const t=tex(canvas(256,256,(g,W)=>{const r=rng(4);for(let i=0;i<n;i++){const a=r()*6.28,d=Math.sqrt(r())*W*.42,x=W/2+Math.cos(a)*d,y=W/2+Math.sin(a)*d;f(g,x,y,r,a)}}));return t};
  T.leaf=leaf(0,330,(g,x,y,r)=>{g.save();g.translate(x,y);g.rotate(r()*6.28);g.fillStyle=`hsl(${72+r()*32},${22+r()*20}%,${15+r()*21}%)`;g.beginPath();g.ellipse(0,0,11+r()*7,4+r()*3,0,0,7);g.fill();g.restore()});
  T.needle=leaf(0,150,(g,x,y,r,a)=>{g.strokeStyle=`hsl(${105+r()*35},${28+r()*18}%,${13+r()*18}%)`;g.lineWidth=1.6;for(let k=0;k<9;k++){const b=r()*6.28;g.beginPath();g.moveTo(x,y);g.lineTo(x+Math.cos(b)*20,y+Math.sin(b)*20);g.stroke()}});
  return T;
}
// Roads are drawn by measurement, not from a picture: aR = metres from the centre line, metres along, width, kind.
// Kinds: 0 two-way 1 one-way 2 side street 3 sidewalk 4 bare junction 5 zebra 6 wide two-way 7 stop line. Dashes are 3 m with 4.5 m gaps; centre is two 100 mm yellow lines.
function roadMaterial(T,q){const m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.92,metalness:0,normalMap:q.tier>1?T.asphalt_n:null,normalScale:new THREE.Vector2(.55,.55),polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-6,depthWrite:false});
  const u=m.userData.u={tA:{value:T.asphalt},tC:{value:T.concrete},tG:{value:T.grass},uV:{value:0},uW:{value:0}};
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 aR;varying vec4 vR;varying vec2 vQ;').replace('#include <uv_vertex>','#include <uv_vertex>\nvR=aR;vQ=position.xz;\n#ifdef USE_NORMALMAP\nvNormalMapUv=position.xz*.27;\n#endif');
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
      varying vec4 vR;varying vec2 vQ;uniform sampler2D tA,tC,tG;uniform float uV,uW;float rdR;
      float h2(vec2 p){p=fract(p*vec2(.1031,.1137));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
      float ln(float x,float hw,float f){return 1.-smoothstep(hw-f*.5,hw+f*.5+.004,abs(x));}`)
    .replace('#include <map_fragment>',`float x=vR.x,s=vR.y,W=vR.z;int k=int(vR.w+.5);float fx=fwidth(x)+.002,fs=fwidth(s)+.002;
      float n1=texture2D(tG,vQ/61.).g*2.6,n2=texture2D(tG,vQ/13.).g*2.6;vec2 uA=vec2(x,s)/3.4;
      vec3 a1=texture2D(tA,uA).rgb,a2=texture2D(tA,uA*.23+.37).rgb;
      if(uV>.01){vec2 ub=vec2(x/2.2,s/46.);a1=mix(a1,textureGrad(tA,ub,dFdx(ub)*.35,dFdy(ub)*.35).rgb,uV*.75);}
      vec3 asph=max(mix(a1,a2,.3),vec3(.052));asph=mix(vec3(dot(asph,vec3(.3,.59,.11))),asph,.55)*vec3(1.05,1.,.94)*1.55;
      float half_=W*.5,ed=half_-abs(x);bool two=k==0||k==6;float ns=two?max(1.,floor(half_/3.05+.12)):max(1.,floor(W/3.05+.12));float lw=two?half_/ns:W/ns,lx=two?x:x+half_,li=floor(lx/lw),lc=(fract(lx/lw)-.5)*lw;
      rdR=.93;vec3 col;float pave=0.;
      if(k==3){col=texture2D(tC,vQ/2.6).rgb*vec3(.62,.59,.54)*(.72+.3*n2);vec2 g=abs(fract(vec2(x,s)/1.2)-.5);col*=1.-.35*smoothstep(.488,.5,max(g.x,g.y));col*=mix(.72,1.,smoothstep(.0,.5,ed));}
      else{
        // about half the city runs on concrete slabs, the rest on asphalt overlay; it changes street by street and block by block
        float blk=h2(vec2(floor(s/190.),W*7.));pave=k==2?step(.3,h2(vec2(floor(W*3.),7.))):k<4&&blk>.62||k==6&&blk>.62?1.:0.;
        float wt=0.;if(k!=4&&k<5){float d=abs(lc);wt=exp(-pow((d-.82)/.3,2.));}
        vec3 slab=texture2D(tC,vec2(x,s)/4.1).rgb;slab=mix(slab,a1*1.7,.35)*vec3(.70,.67,.61);vec2 sc=vec2(li,floor(s/4.5));float sh=h2(sc+3.);slab*=.84+.26*sh;
        float jt=max(ln((fract(s/4.5)-.5)*4.5+(fract(s/4.5)<.5?2.25:-2.25),.014,fs),ln(abs(lc)-lw*.5,.014,fx));slab*=1.-.62*jt*(1.-smoothstep(.05,.5,fs));
        float reb=step(.93,h2(sc+11.));slab=mix(slab,asph*.85,reb);
        slab*=1.-.16*exp(-pow(lc/.42,2.));
        asph*=.86+.22*n1;asph*=1.+.13*wt;asph*=1.-.17*exp(-pow(lc/.36,2.))*step(float(k),3.5);
        // digs and overlays by the water company, tar-sealed edges
        vec2 pc=vec2(li,floor((s+li*3.7)/11.));float ph=h2(pc+.5);if(ph<.2&&k!=4&&k<5){float ps=fract((s+li*3.7)/11.)*11.,c0=1.+ph*18.,L=1.4+ph*24.;float bx=lw*(.22+ph);float dd=max(abs(ps-c0-L*.5)-L*.5,abs(lc+(ph*8.-.8)*.5)-bx);asph*=1.-(ph<.09?.27:-.12)*(1.-smoothstep(-.02,.03,dd));asph*=1.-.4*ln(dd,.022,fx+fs);}
        float sl=ln(abs(lx-ns*lw*.5)-.0,.0,fx)*0.;asph*=1.-.22*ln(lc+lw*.5-.09,.02,fx)*step(.4,n1);
        col=mix(asph,slab,pave);
        // gutter: dust, wet marks and oil
        float dt=smoothstep(1.15,.0,ed+(n2-.6)*.5);if(k!=4&&k<5)col=mix(col,vec3(.115,.098,.076)*(.75+.5*n2),dt*.62);
        // paint, worn thin where wheels cross it
        float f=fx*.9,wy=0.,ww=0.,dash=smoothstep(3.+fs,3.,mod(s,7.5))*smoothstep(-fs,fs,mod(s,7.5));
        if(two){wy=max(ln(x-.12,.05,f),ln(x+.12,.05,f));if(ns>1.5)ww=ln(abs(lc)-lw*.5,.055,f)*dash*step(.9,abs(x));}
        if(k==1&&ns>1.5)ww=ln(abs(lc)-lw*.5,.055,f)*dash*step(.9,ed);
        if(two||k==1)ww=max(ww,ln(ed-.42,.055,f)*step(5.8,W));
        if(k==5){float z=abs(fract(x/1.0)-.5);ww=(1.-smoothstep(.25-f,.25+f,z))*step(.3,ed);}
        if(k==7)ww=step(.3,ed);
        float wr=clamp((a1.g-.045)*7.5+n2*.35-.12,0.,1.);wr=mix(wr,.72,smoothstep(.03,.2,fx));wr*=1.-.35*wt;
        col=mix(col,vec3(.40,.255,.065),wy*wr*.92);col=mix(col,vec3(.50,.485,.445),ww*wr*.94);
        rdR=.9-.13*wt-.05*pave;
      }
      // rain: a dark film, puddles in the dips and gutters
      float pd=smoothstep(.62,.9,n1*.55+n2*.45+smoothstep(1.4,0.,ed)*.3)*uW;col*=1.-uW*.42;rdR=mix(rdR,mix(.38,.04,pd),uW);
      diffuseColor.rgb*=col;`).replace('#include <roughnessmap_fragment>','float roughnessFactor=rdR;')
    .replace('#include <normal_fragment_maps>','#ifdef USE_NORMALMAP\nvec3 n0_=normal;\n#endif\n#include <normal_fragment_maps>\n#ifdef USE_NORMALMAP\nnormal=normalize(mix(normal,n0_,clamp(uW*.7+uV*.7,0.,1.)));\n#endif')};
  return m}
// Film curve over AgX: deeper shadows, a little more colour, highlights left alone. Shared by every material and the final pass.
export const FILM=(()=>{const C=THREE.ShaderChunk,k='vec3 CustomToneMapping( vec3 color ) { return color; }';if(!C.tonemapping_pars_fragment.includes(k))return THREE.AgXToneMapping;C.tonemapping_pars_fragment=C.tonemapping_pars_fragment.replace(k,`vec3 CustomToneMapping( vec3 color ) {
  vec3 c=AgXToneMapping(color);float l=dot(c,vec3(.2126,.7152,.0722));c=max(vec3(0.),mix(vec3(l),c,1.24));
  float t=dot(c,vec3(.2126,.7152,.0722));float g=t<.26?.26*pow(max(t,1e-4)/.26,1.36):1.-.74*pow((1.-min(t,1.))/.74,1.2);
  return saturate(c*(g/max(t,1e-4))); }`);return THREE.CustomToneMapping})();
// Dirt and weathering: one lookup in the concrete scan by world position breaks up flat colour on walls, roofs and street props; feet of things get road dust.
function weather(m,T,amt,foot){m.onBeforeCompile=sh=>{sh.uniforms.tDirt={value:T.concrete};
  sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nvarying vec4 vDw;varying float vDn;').replace('#include <begin_vertex>',`#include <begin_vertex>
    {vec4 w=vec4(transformed,1.);vec3 n_=normal;
    #ifdef USE_INSTANCING
      w=instanceMatrix*w;n_=mat3(instanceMatrix)*n_;
    #endif
    w=modelMatrix*w;vDw=vec4(w.xyz,position.y);vDn=abs(n_.y);}`);
  sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D tDirt;varying vec4 vDw;varying float vDn;').replace('#include <color_fragment>',`#include <color_fragment>
    {vec2 h=vec2(vDw.x+vDw.z*.83,vDw.y);float up=step(.6,vDn);vec2 a=mix(h/vec2(2.6,2.6),vDw.xz/2.6,up),b=mix(vec2(h.x/1.7,h.y/15.),vDw.xz/9.,up);
    float d=texture2D(tDirt,a).g*.5+texture2D(tDirt,b).g*.9;d=clamp((d-.42)/.30*.5,0.,1.);
    diffuseColor.rgb*=mix(1.-${amt.toFixed(2)},1.+${(amt*.32).toFixed(2)},d);${foot?`float f_=smoothstep(.55,.0,vDw.w)*(1.-up);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.55,.49,.42),f_*.75);`:''}}`)};m.customProgramCacheKey=()=>'w'+amt+(foot?1:0);return m}
export function makeMaterials(T,q){
  const M={},S=o=>new THREE.MeshStandardMaterial({roughness:.9,metalness:0,...o}),L=o=>new THREE.MeshLambertMaterial(o),F=q.tier?S:(o=>{const{roughness,metalness,normalMap,normalScale,envMapIntensity,...r}=o;return L(r)});
  M.res=F({map:T.res,vertexColors:true,emissive:0xffffff,emissiveMap:T.gres,emissiveIntensity:0,roughness:.92});
  for(let i=0;i<3;i++)M['office'+i]=F({map:T['off'+i],vertexColors:true,emissive:0xffffff,emissiveMap:T['goff'+i],emissiveIntensity:0,roughness:.55});M.ads=F({map:T.ads,vertexColors:true,emissive:0xffffff,emissiveMap:T.ads,emissiveIntensity:.15,roughness:.5});
  M.shop=F({map:T.shop,vertexColors:true,emissive:0xffffff,emissiveMap:T.gshop,emissiveIntensity:0,roughness:.75});
  M.shut=F({map:T.shut,vertexColors:true});
  M.roof=F({map:T.roof,vertexColors:true,roughness:.7});
  M.conc=F({map:T.concrete,vertexColors:true});
  M.prop=F({vertexColors:true,roughness:.7});
  M.road=roadMaterial(T,q);M.tube=new THREE.MeshBasicMaterial({color:0xffffff});
  M.leaf=F({map:T.leaf,alphaTest:.45,side:THREE.DoubleSide,roughness:.85});M.needle=F({map:T.needle,alphaTest:.35,side:THREE.DoubleSide});
  M.sign=F({map:T.sign,vertexColors:true,emissive:0xffffff,emissiveMap:T.sign,emissiveIntensity:.12,roughness:.4});
  M.parol=new THREE.MeshBasicMaterial({vertexColors:true,toneMapped:false});
  if(q.tier>0){weather(M.res,T,.34);for(let i=0;i<3;i++)weather(M['office'+i],T,.22);weather(M.conc,T,.3);weather(M.roof,T,.34);weather(M.shut,T,.28);weather(M.prop,T,.3,1)}else weather(M.res,T,.3);
  M.wire=new THREE.LineBasicMaterial({color:0x111214});
  M.glowAll=n=>{M.res.emissiveIntensity=n*1.5;for(let i=0;i<3;i++)M['office'+i].emissiveIntensity=n*1.5;M.ads.emissiveIntensity=.12+n*.75;M.shop.emissiveIntensity=n*1.15;M.sign.emissiveIntensity=.12+n*1.5;M.parol.color.setScalar(.45+n*.6);M.tube.color.setRGB(.55+n*1.6,.55+n*1.55,.52+n*1.35)};
  return M;
}
export function flatGeo(node){ // merge a GLB node into one vertex-coloured geometry; keeps 'paint' vertices tagged for tinting
  const p=[],n=[],c=[],idx=[],tag=[],aT=[],aW=[];node.updateWorldMatrix(true,true);const inv=node.matrixWorld.clone().invert(),m=new THREE.Matrix4(),v=new V3(),nm=new THREE.Matrix3();
  node.traverse(o=>{if(!o.isMesh)return;m.multiplyMatrices(inv,o.matrixWorld);nm.getNormalMatrix(m);const g=o.geometry,P=g.attributes.position,N=g.attributes.normal,b=p.length/3,mt=o.material,k=mt.color,wn=[o,o.parent].find(q=>/^wheel_/.test(q?.name||'')),wm=wn&&new V3().setFromMatrixPosition(new THREE.Matrix4().multiplyMatrices(inv,wn.matrixWorld)),wt=wn?(/_F/.test(wn.name)?1:2):0,e=mt.emissiveIntensity>0&&mt.emissive.r+mt.emissive.g>0.1;
    for(let i=0;i<P.count;i++){v.fromBufferAttribute(P,i).applyMatrix4(m);p.push(v.x,v.y,v.z);v.fromBufferAttribute(N,i).applyMatrix3(nm).normalize();n.push(v.x,v.y,v.z);c.push(k.r,k.g,k.b);const g_=mt.name==='paint'?1:mt.name==='paint2'?2:mt.name==='lamp'?3:mt.name==='red'?4:0;tag.push(g_);aT.push(g_,mt.metalness??.1,Math.max(.05,mt.roughness??.6));aW.push(wt,wm?.y||0,wm?.z||0,wm?.x||0)}
    const I=g.index;if(I)for(let i=0;i<I.count;i++)idx.push(b+I.getX(i));else for(let i=0;i<P.count;i++)idx.push(b+i)});
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(n,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));g.setAttribute('aT',new THREE.Float32BufferAttribute(aT,3));g.setAttribute('aW',new THREE.Float32BufferAttribute(aW,4));g.setIndex(idx);g.userData.tag=tag;return g;
}
export function tint(g,col,col2){const o=g.clone();const a=o.attributes.color=g.attributes.color.clone(),t=g.userData.tag,c=new THREE.Color(col),d=new THREE.Color(col2||col);for(let i=0;i<t.length;i++)if(t[i]===1)a.setXYZ(i,c.r,c.g,c.b);else if(t[i]===2)a.setXYZ(i,d.r,d.g,d.b);o.userData.tag=t;return o}
function treeGeos(kind,q){
  const r=rng(kind==='pine'?3:8),B=new Buf(),L=new Buf(),n=kind==='pine'?(q.tier?58:30):(q.tier?84:44);
  const seg=(a,b,r0,r1,c)=>{const d=new V3().subVectors(b,a).normalize(),u=new V3(1,0,.01).cross(d).normalize(),w=new V3().crossVectors(d,u),R=[];for(let e=0;e<2;e++)for(let k=0;k<6;k++){const t=k/6*6.283,x=u.clone().multiplyScalar(Math.cos(t)).addScaledVector(w,Math.sin(t)),o=(e?b:a).clone().addScaledVector(x,e?r1:r0);R.push(B.v(o.x,o.y,o.z,x.x,x.y,x.z,k,e,c))}for(let k=0;k<6;k++)B.i.push(R[k],R[(k+1)%6],R[6+(k+1)%6],R[k],R[6+(k+1)%6],R[6+k])};
  const bark=new THREE.Color(kind==='pine'?'#5a4030':'#6b5b48'),card=(c,s,o)=>{const ny=c.clone().sub(o).normalize(),a=new V3(r()-.5,r()-.5,r()-.5).normalize(),t=a.clone().cross(ny).normalize(),b=t.clone().cross(a).normalize();const k=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([x,y])=>{const P=c.clone().addScaledVector(t,x*s).addScaledVector(b,y*s);return L.v(P.x,P.y,P.z,ny.x,ny.y*.6+.4,ny.z,(x+1)/2,(y+1)/2)});L.q(...k)};
  if(kind==='pine'){seg(new V3(),new V3(.1,11.5,0),.24,.04,bark);for(let i=0;i<n;i++){const t=i/n,h=3+t*8.6,R=(1-t)*2.3+.25,a=i*2.4;card(new V3(Math.cos(a)*R*(.3+.6*r()),h,Math.sin(a)*R*(.3+.6*r())),.55+.75*(1-t),new V3(0,h-1.4,0))}}
  else{seg(new V3(),new V3(.15,2.6,.05),.24,.17,bark);for(let k=0;k<5;k++){const a=k*1.26,e=new V3(Math.cos(a)*2.2,4.6+r()*.8,Math.sin(a)*2.2);seg(new V3(.15,2.4,.05),e,.12,.04,bark)}
    for(let i=0;i<n;i++){const a=i*2.4,y=1-i/n*1.5,s=Math.sqrt(Math.max(.05,1-y*y)),R=.65+.35*r();card(new V3(Math.cos(a)*s*3.6*R,5+y*1.9*R,Math.sin(a)*s*3.6*R),.8+r()*.55,new V3(0,3.6,0))}}
  return[B.geo(),L.geo()];
}
export class World{
  constructor(scene,D,meta,props,T,M,q){
    this.scene=scene;this.D=D;this.meta=meta;this.q=q;this.M=M;this.T=T;this.group=new THREE.Group();scene.add(this.group);this.chunks=new Map();this.queue=[];
    const G=D.grid;this.g=G;const H=this.H=new Float32Array(G.nx*G.ny);for(let i=0;i<H.length;i++)H[i]=G.h[i]/20;
    this.props=props;this.buckets=new Map();this.mineGround(T);this.prep();
  }
  h(x,z){const G=this.g,H=this.H;let fx=(x-G.x)/G.c,fz=(z-G.y)/G.c;fx=Math.max(0,Math.min(G.nx-1.001,fx));fz=Math.max(0,Math.min(G.ny-1.001,fz));const i=fx|0,j=fz|0,a=fx-i,b=fz-j,k=j*G.nx+i,h00=H[k],h10=H[k+1],h01=H[k+G.nx],h11=H[k+G.nx+1];return a+b<=1?h00+a*(h10-h00)+b*(h01-h00):h11+(1-a)*(h01-h11)+(1-b)*(h10-h11)}
  key(x,z){return Math.floor(x/CH)+','+Math.floor(z/CH)}
  bk(x,z){const k=this.key(x,z);let b=this.buckets.get(k);if(!b)this.buckets.set(k,b={r:[],b:[],t:[],p:[],el:[],w:[],big:[]});return b}
  mineGround(T){ // coarse splat map: r=grass b=water
    const G=this.g,W=G.nx*G.c,Hh=G.ny*G.c,s=Math.min(2048/Math.max(W,Hh),.5),D=this.D;
    const c=canvas(Math.ceil(W*s),Math.ceil(Hh*s),(g,w,h)=>{g.fillStyle='#000';g.fillRect(0,0,w,h);const poly=(a,f)=>{g.fillStyle=f;for(const p of a){g.beginPath();for(let i=0;i<p.length;i+=2)g[i?'lineTo':'moveTo']((p[i]/10-G.x)*s,(p[i+1]/10-G.y)*s);g.closePath();g.fill()}};
      g.fillStyle=this.meta.green?'#900000':'#6c0000';g.fillRect(0,0,w,h);if(!this.meta.green){g.strokeStyle='#000';g.lineJoin=g.lineCap='round';for(const r of D.roads){const L=r[6];g.lineWidth=Math.max(1,(r[3]/10+7)*s);g.beginPath();for(let i=0;i<L.length;i+=2)g[i?'lineTo':'moveTo']((L[i]/10-G.x)*s,(L[i+1]/10-G.y)*s);g.stroke()}g.fillStyle='#000';g.lineWidth=Math.max(1,3*s);for(const[,p]of D.bld){g.beginPath();for(let i=0;i<p.length;i+=2)g[i?'lineTo':'moveTo']((p[i]/10-G.x)*s,(p[i+1]/10-G.y)*s);g.closePath();g.fill();g.stroke()}}poly(D.green,'#ff0000');poly(D.water,'#0000ff')});
    this.splat=c;const t=tex(c,{lin:1,ws:THREE.ClampToEdgeWrapping});t.flipY=false;
    const sd=this.sd=c.getContext('2d').getImageData(0,0,c.width,c.height);this.ss=s;
    const m=this.ground=new (this.q.tier?THREE.MeshStandardMaterial:THREE.MeshLambertMaterial)({color:0xffffff});if(this.q.tier)m.roughness=.96;
    const u=this.gu={tM:{value:t},tC:{value:T.concrete},tG:{value:T.grass},o:{value:new THREE.Vector2(G.x,G.y)},sz:{value:new THREE.Vector2(c.width/s,c.height/s)},wet:{value:0}};
    m.onBeforeCompile=sh=>{Object.assign(sh.uniforms,u);sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWP;').replace('#include <begin_vertex>','#include <begin_vertex>\nvWP=position;');
      sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWP;uniform sampler2D tM,tC,tG;uniform vec2 o,sz;uniform float wet;').replace('#include <map_fragment>',`
        vec2 w=vWP.xz;vec3 mk=texture2D(tM,(w-o)/sz).rgb;vec3 ca=texture2D(tC,w/6.).rgb*vec3(.66,.62,.56);float nz=texture2D(tG,w/37.).g*3.;vec3 gr=texture2D(tG,w/4.).rgb*(.7+.5*nz)*vec3(.86,.8,.62);
        float gg=smoothstep(.25,.62,mk.r+(nz-.45)*.55*step(.04,mk.r));vec3 col=mix(ca*(.72+.35*nz),gr,gg);col=mix(col,vec3(.055,.10,.085),smoothstep(.4,.6,mk.b));diffuseColor.rgb*=col*(1.-.3*wet);`)
        .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.12,smoothstep(.4,.6,mk.b));')};
  }
  mask(x,z){const c=this.splat,i=((x-this.g.x)*this.ss|0),j=((z-this.g.y)*this.ss|0);if(i<0||j<0||i>=c.width||j>=c.height)return[0,0];const k=(j*c.width+i)*4;return[this.sd.data[k],this.sd.data[k+2]]}
  prep(){
    this.rg=new Map();this.bg=new Map();this.sol=new Map();this.eats=[];this.gas=[];const D=this.D,near=this.near=new Map(),occ=this.occ=new Set(),cov=new Set();
    const rtc=new Set();for(const k of Object.keys(D.route))this.walk(k,(S,x,z)=>{for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++)rtc.add(Math.round(x/3+a)+','+Math.round(z/3+b))});this.rtc=rtc;const mark=(x,z,w)=>{for(let a=-w;a<=w;a+=5)for(let b=-w;b<=w;b+=5)near.set(((x+a)/5|0)+','+((z+b)/5|0),1)};
    // --- roads → 6 m slices
    for(const[c,ow,br,w10,nm,rt,L]of D.roads){
      const w=w10/10,P=[];for(let i=0;i<L.length;i+=2)P.push([L[i]/10,L[i+1]/10]);
      const R=[P[0]];for(let i=1;i<P.length;i++){const a=P[i-1],b=P[i],d=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.max(1,Math.ceil(d/7));for(let k=1;k<=n;k++)R.push([a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n])}
      const S=[0];for(let i=1;i<R.length;i++)S.push(S[i-1]+Math.hypot(R[i][0]-R[i-1][0],R[i][1]-R[i-1][1]));const len=S[S.length-1];if(len<2)continue;
      const sky=c==='motorway',el=br&&len>90&&(sky||R.filter(p=>rtc.has(Math.round(p[0]/3)+','+Math.round(p[1]/3))).length<R.length*.45),rk=RANK[c]??1;let col=rk>=2?(ow?1:(w>=12.5?6:0)):2;if(rk<=1&&rt)col=4;
      const N=R.map((p,i)=>{const a=R[Math.max(0,i-1)],b=R[Math.min(R.length-1,i+1)];let dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz)||1;let nx=-dz/l,nz=dx/l,m=1;if(i>0&&i<R.length-1){const ex=R[i][0]-R[i-1][0],ez=R[i][1]-R[i-1][1],q=Math.hypot(ex,ez)||1;m=Math.min(1.7,1/Math.max(.5,Math.abs(nx*-ez/q+nz*ex/q)))}return[nx*m,nz*m]});
      for(let i=1;i<R.length;i++){const s={a:R[i-1],b:R[i],na:N[i-1],nb:N[i],w,col,rk:rk+(rt?.5:0),s0:S[i-1],s1:S[i],sw:rk>=2||rt?2.1:0};const mx=(s.a[0]+s.b[0])/2,mz=(s.a[1]+s.b[1])/2;
        if(el){const e=t=>{if(sky)return 12.8;const d=Math.min(t,len-t);const q=Math.min(1,d/75);return 6.6*q*q*(3-2*q)};s.ea=e(S[i-1]);s.eb=e(S[i]);s.pil=(S[i]/28|0)!==(S[i-1]/28|0);this.bk(mx,mz).el.push(s)}
        else{this.bk(mx,mz).r.push(s);this.rgAdd(mx,mz,s);if(rk>=2||rt){mark(mx,mz,w/2+9);const h=w/2+1;for(let a=-h;a<=h;a+=2.5)for(let b=-h;b<=h;b+=2.5)cov.add(((mx+a)/3|0)+','+((mz+b)/3|0))}const st=Math.ceil(w/2/5)*5;for(let a=-st;a<=st;a+=4)for(let b=-st;b<=st;b+=4)occ.add(((mx+a)/4|0)+','+((mz+b)/4|0))}}
    }
    // --- rails: viaduct
    let best=null;for(const[br,L]of D.rails){const P=[];for(let i=0;i<L.length;i+=2)P.push([L[i]/10,L[i+1]/10]);let S=0;const R=[P[0]];for(let i=1;i<P.length;i++){const a=P[i-1],b=P[i],d=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.max(1,Math.ceil(d/14));for(let k=1;k<=n;k++)R.push([a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n]);S+=d}
      for(let i=1;i<R.length;i++)this.bk((R[i][0]+R[i-1][0])/2,(R[i][1]+R[i-1][1])/2).el.push({rail:1,a:R[i-1],b:R[i],w:5,ea:9.2,eb:9.2,pil:i%2===0});if(!best||S>best.S)best={S,R}}
    this.rail=best&&best.S>400?best:null;
    // --- buildings + collision edges
    const E=this.edges=new Map();this.bpoly=D.bld.slice();const oB=new Set();
    const addB=([h,P],id)=>{let cx=0,cz=0;const n=P.length/2;for(let i=0;i<n;i++){cx+=P[2*i];cz+=P[2*i+1]}this.bk(cx/n/10,cz/n/10).b.push(id);
      for(let i=0;i<n;i++){const j=(i+1)%n,e=[P[2*i]/10,P[2*i+1]/10,P[2*j]/10,P[2*j+1]/10],l=Math.hypot(e[2]-e[0],e[3]-e[1]);for(let t=0;t<=l+7;t+=8){const f=Math.min(1,t/l),k=((e[0]+(e[2]-e[0])*f)/8|0)+','+((e[1]+(e[3]-e[1])*f)/8|0);let a=E.get(k);if(!a)E.set(k,a=[]);if(!a.includes(e))a.push(e)}}
      let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(let i=0;i<n;i++){x0=Math.min(x0,P[2*i]);x1=Math.max(x1,P[2*i]);z0=Math.min(z0,P[2*i+1]);z1=Math.max(z1,P[2*i+1])}for(let a=Math.floor(x0/160);a<=Math.floor(x1/160);a++)for(let b=Math.floor(z0/160);b<=Math.floor(z1/160);b++){const k=a+','+b;let q=this.bg.get(k);if(!q)this.bg.set(k,q=[]);q.push(id)}for(let x=x0/10;x<=x1/10+4;x+=4)for(let z=z0/10;z<=z1/10+4;z+=4){const k=(x/4|0)+','+(z/4|0);occ.add(k);oB.add(k)}};this.placeGas(oB);this.clearLane();D.bld.forEach((b,i)=>{if(!this.cut.has(i))addB(b,i)});
    this.placeEats(oB);
    // --- lots along the route that nobody has drawn in OpenStreetMap yet get ordinary shophouses, so the street has no holes
    if(!this.meta.green){const r=rng(411);for(const k of Object.keys(D.route)){const p=D.route[k].p,w=D.route[k].w,n=w.length;let S=0;const next=[0,0];for(let i=2;i<n-2;i++){const x=p[2*i]/10,z=p[2*i+1]/10;S+=Math.hypot(x-p[2*i-2]/10,z-p[2*i-1]/10);const dx=p[2*i+2]-p[2*i-2],dz=p[2*i+3]-p[2*i-1],l=Math.hypot(dx,dz)||1,tx=dx/l,tz=dz/l;
      for(const e of[0,1]){if(S<next[e])continue;const s=e?1:-1,nx=-tz*s,nz=tx*s,F=8+(r()*3|0)*4,dp=9+r()*5,o=w[i]/20+3.5,ok=(a,b)=>{const X=x+tx*a+nx*b,Z=z+tz*a+nz*b;return!(b<o+4?oB:occ).has((X/4|0)+','+(Z/4|0))&&this.mask(X,Z)[0]<150&&this.mask(X,Z)[1]<100};let good=[-2.6,-1,dp*.5,dp].every(b=>this.mask(x+nx*(o+b),z+nz*(o+b))[1]<60);for(let a=-F/2;a<=F/2&&good;a+=F/4)for(let b=o+.5;b<=o+dp+1&&good;b+=3)good=ok(a,b);if(!good||r()<.1){next[e]=S+4;continue}
        const q=(a,b)=>[Math.round((x+tx*a+nx*b)*10),Math.round((z+tz*a+nz*b)*10)],P=[...q(-F/2,o),...q(F/2,o),...q(F/2,o+dp),...q(-F/2,o+dp)];if(this.inLane(P)){next[e]=S+4;continue}this.bpoly.push([0,P]);addB([0,P],this.bpoly.length-1);next[e]=S+F+(r()<.3?2.5:.3)}}}}
    // --- some route stretches run on lanes the map does not class as streets: lay asphalt there too
    for(const k of Object.keys(D.route)){const p=D.route[k].p,w=D.route[k].w,n=w.length,at=i=>[p[2*i]/10,p[2*i+1]/10],nm=i=>{const a=at(Math.max(0,i-1)),b=at(Math.min(n-1,i+1)),dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz)||1;return[-dz/l,dx/l]};let S=0;for(let i=1;i<n;i++){const a=at(i-1),b=at(i),l=Math.hypot(b[0]-a[0],b[1]-a[1]),mx=(a[0]+b[0])/2,mz=(a[1]+b[1])/2;S+=l;if(near.has((mx/5|0)+','+(mz/5|0))&&cov.has((mx/3|0)+','+(mz/3|0)))continue;const W=Math.max(6.5,w[i]/10);{const q={a,b,na:nm(i-1),nb:nm(i),w:W,col:0,rk:1.7,s0:S-l,s1:S,sw:2.1};this.bk(mx,mz).r.push(q);this.rgAdd(mx,mz,q)}mark(mx,mz,W/2+9)}}
    this.piers();this.dress();
    const r=rng(5);for(const P of D.green){let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(let i=0;i<P.length;i+=2){x0=Math.min(x0,P[i]);x1=Math.max(x1,P[i]);z0=Math.min(z0,P[i+1]);z1=Math.max(z1,P[i+1])}const A=(x1-x0)*(z1-z0)/100,n=Math.min(260,A/(this.meta.trees==='pine'?95:170));for(let i=0;i<n;i++){const x=(x0+r()*(x1-x0))/10,z=(z0+r()*(z1-z0))/10;if(this.mask(x,z)[0]>200&&this.free(x,z,2.5))this.bk(x,z).t.push([x,z,.8+r()*.7,r()*6.28])}}
  }
  rgAdd(x,z,s){const k=Math.floor(x/16)+','+Math.floor(z/16);let a=this.rg.get(k);if(!a)this.rg.set(k,a=[]);a.push(s)}
  onRoad(x,z,m){const i=Math.floor(x/16),j=Math.floor(z/16);for(let a=-2;a<=2;a++)for(let b=-2;b<=2;b++){const L=this.rg.get((i+a)+','+(j+b));if(L)for(const s of L){const dx=s.b[0]-s.a[0],dz=s.b[1]-s.a[1],t=Math.max(0,Math.min(1,((x-s.a[0])*dx+(z-s.a[1])*dz)/(dx*dx+dz*dz||1)));if(Math.hypot(x-s.a[0]-dx*t,z-s.a[1]-dz*t)<s.w/2+m)return true}}return false}
  inLot(x,z,m=0){for(const g of this.gas){const dx=x-g.x,dz=z-g.z;if(Math.abs(dx)+Math.abs(dz)<40){const a=dx*g.tx+dz*g.tz,b=-dx*g.tz+dz*g.tx;if(Math.abs(a)<10.5+m&&b>-1.2&&b<16)return true}}return false}
  inB(x,z){if(this.inLot(x,z))return true;const L=this.bg.get(Math.floor(x/16)+','+Math.floor(z/16));if(!L)return false;const X=x*10,Z=z*10;for(const id of L){const P=this.bpoly[id][1],n=P.length/2;let c=false;for(let i=0,j=n-1;i<n;j=i++){const zi=P[2*i+1],zj=P[2*j+1];if((zi>Z)!==(zj>Z)&&X<(P[2*j]-P[2*i])*(Z-zi)/(zj-zi)+P[2*i])c=!c}if(c)return true}return false}
  // is there really room here? exact distance to roads, walls and things already placed
  clear(x,z,r,m=r){if(this.laneAt?.(x,z,Math.min(1,r+.3))||this.onRoad(x,z,m)||this.inB(x,z)||this.mask(x,z)[1]>100||this.collide(x,z,r,1))return false;return!this.hitSolid(x,z,r)}
  hitSolid(x,z,r){const i=Math.floor(x/8),j=Math.floor(z/8);for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++){const L=this.sol.get((i+a)+','+(j+b));if(L)for(const s of L)if(Math.hypot(s[0]-x,s[1]-z)<s[2]+r)return s}return null}
  solid(x,z,r,soft){const k=Math.floor(x/8)+','+Math.floor(z/8);let a=this.sol.get(k);if(!a)this.sol.set(k,a=[]);a.push([x,z,r,soft?1:0])}
  walk(k,f){const p=this.D.route[k].p,w=this.D.route[k].w,n=w.length;let S=0;for(let i=1;i<n-1;i++){const x=p[2*i]/10,z=p[2*i+1]/10;S+=Math.hypot(x-p[2*i-2]/10,z-p[2*i-1]/10);const dx=p[2*i+2]-p[2*i-2],dz=p[2*i+3]-p[2*i-1],l=Math.hypot(dx,dz)||1;f(S,x,z,dx/l,dz/l,w[i]/10,i)}}
  // gas stations stand where the map has one (or, failing that, twice along the way); the buildings on that lot make room
  // a few traced buildings overlap the street the jeepney really uses: anything reaching into the driving lane is left out
  clearLane(){const D=this.D,G=new Map();for(const k of Object.keys(D.route)){let px,pz;const add=(x,z,tx,tz,w)=>{const hi=Math.max(1.4,w*(w>=10.5?.34:.24)+1.4);for(let o=-1.2;o<=hi;o+=.7){const X=x-tz*o,Z=z+tx*o,c=Math.floor(X)+','+Math.floor(Z);let q=G.get(c);if(!q)G.set(c,q=[]);q.push(X,Z)}};this.walk(k,(S,x,z,tx,tz,w)=>{if(px!=null){const l=Math.hypot(x-px,z-pz),n=Math.max(1,Math.ceil(l/.8));for(let i=1;i<=n;i++)add(px+(x-px)*i/n,pz+(z-pz)*i/n,tx,tz,w)}px=x;pz=z})}
this.laneAt=(x,z,r)=>{const i=Math.floor(x),j=Math.floor(z);for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++){const q=G.get((i+a)+','+(j+b));if(q)for(let e=0;e<q.length;e+=2)if(Math.hypot(q[e]-x,q[e+1]-z)<r)return true}return false};this.inLane=P=>{const n=P.length;for(let i=0;i<n;i+=2){const j=(i+2)%n,ax=P[i]/10,az=P[i+1]/10,dx=P[j]/10-ax,dz=P[j+1]/10-az,m=Math.max(1,Math.ceil(Math.hypot(dx,dz)/.5));for(let t=0;t<m;t++){const x=ax+dx*t/m,z=az+dz*t/m,q=G.get(Math.floor(x)+','+Math.floor(z));if(q)for(let e=0;e<q.length;e+=2)if(Math.abs(q[e]-x)<.45&&Math.abs(q[e+1]-z)<.45)return true}}return false};
    D.bld.forEach(([h,P],id)=>{if(!this.cut.has(id)&&this.inLane(P))this.cut.add(id)})}
  placeGas(oB){this.cut=new Set();const D=this.D,B=D.bld.map(([h,P])=>{let x=0,z=0,A=0;const n=P.length/2;for(let i=0;i<n;i++){const j=(i+1)%n;x+=P[2*i];z+=P[2*i+1];A+=P[2*i]*P[2*j+1]-P[2*j]*P[2*i+1]}return[x/n/10,z/n/10,Math.abs(A)/200,h,P]}),N=['LAKBAY','PETROLINA','OILAKAS','GASOLINAHAN'];let c=0;
    for(const k of Object.keys(D.route)){const L=[];this.walk(k,(S,x,z,tx,tz,w)=>L.push([S,x,z,tx,tz,w]));const len=L[L.length-1][0],W=[];for(const q of D.pois)if(q.c==='fuel'){let b=null,bd=80;for(const l of L){const d=Math.hypot(l[1]-q.x/10,l[2]-q.y/10);if(d<bd){bd=d;b=l}}if(b&&b[0]>160&&b[0]<len-160&&!W.some(s=>Math.abs(s-b[0])<600))W.push(b[0])}W.splice(4);for(const f of[.32,.72])if(W.length<2&&!W.some(s=>Math.abs(s-len*f)<700))W.push(len*f);
      for(const want of W){let best=null,bs=1e9;for(const q of L){const ds=Math.abs(q[0]-want);if(ds>230||q[0]<120||q[0]>len-120)continue;const o=q[5]/2,at=(a,b)=>[q[1]+q[3]*a-q[4]*(o+b),q[2]+q[4]*a+q[3]*(o+b)];let ok=true;for(let a=-10;a<=10&&ok;a+=4)for(let b=1.2;b<=14.5&&ok;b+=3.3){const[X,Z]=at(a,b);if(this.onRoad(X,Z,.4)||this.mask(X,Z)[1]>100||this.gas.some(g=>Math.hypot(g.x-X,g.z-Z)<34))ok=false}if(!ok)continue;const h=this.h(q[1],q[2]);let sc=ds*.6;for(const[a,b]of[[-9,1],[9,1],[-9,14],[9,14]])sc+=Math.abs(this.h(...at(a,b))-h)*45;if(sc>=bs)continue;const cut=[];for(let i=0;i<B.length;i++){const b=B[i];if(Math.hypot(b[0]-q[1],b[1]-q[2])>30+Math.sqrt(b[2]))continue;let hit=0;const P=b[4],t=(X,Z)=>{const dx=X-q[1],dz=Z-q[2],u=dx*q[3]+dz*q[4],v=-dx*q[4]+dz*q[3]-o;return Math.abs(u)<10&&v>.5&&v<15};for(let j=0;j<P.length&&!hit;j+=2){const e=(j+2)%P.length;for(let f=0;f<1;f+=.2)if(t((P[j]+(P[e]-P[j])*f)/10,(P[j+1]+(P[e+1]-P[j+1])*f)/10)){hit=1;break}}if(hit){cut.push(i);sc+=b[2]*.35+(b[3]>=17?900:0)}}if(sc<bs){bs=sc;best=[q,cut]}}
        if(!best)continue;const[q,cut]=best;for(const i of cut)this.cut.add(i);const o=q[5]/2,at=(a,b)=>[q[1]+q[3]*a-q[4]*(o+b),q[2]+q[4]*a+q[3]*(o+b)],[X,Z]=at(0,.4),g={leg:k,s:q[0],x:X,z:Z,tx:q[3],tz:q[4],a:Math.atan2(-q[4],q[3]),n:N[c++%4]};this.gas.push(g);for(let a=-10;a<=10;a+=2)for(let b=1;b<=15;b+=2){const[u,v]=at(a,b),K=(u/4|0)+','+(v/4|0);oB.add(K);this.occ.add(K)}
        for(const[a,b,r]of[[-2.7,4.6,.55],[2.7,4.6,.55],[0,4.6,.5],[-2.7,9.2,.55],[2.7,9.2,.55],[0,9.2,.5],[-8.6,1.5,.4]])this.solid(...at(a,b),r);for(let a=-4.5;a<=4.5;a+=1.5)this.solid(...at(a,13.8),1.2)}}}
  // eating places on the right-hand side of each direction, where a jeepney can pull over: big ones on empty lots, carts on the pavement
  placeEats(oB){for(const k of Object.keys(this.D.route)){const L=[];this.walk(k,(S,x,z,tx,tz,w)=>L.push([S,x,z,tx,tz,w]));const len=L[L.length-1][0],n=Math.max(4,Math.round(len/620)),kinds=['cart','karinderya','fast','cart','karinderya','cart','fast'],C=['fishball','ihaw','buko'];let nk=0,nf=0,nc=0;
      for(let i=0;i<n;i++){const want=len*(i+.6)/(n+.2),kd=kinds[(i+(k==='back'?2:0))%7],big=kd!=='cart',W=kd==='fast'?8.2:4,dp=kd==='fast'?12:7,at=(q,a,b)=>[q[1]+q[3]*a-q[4]*b,q[2]+q[4]*a+q[3]*b];let best=null;
        const fits=q=>{for(let a=-W;a<=W;a+=2)for(let b=1.4;b<=dp;b+=2){const[X,Z]=at(q,a,q[5]/2+b);if(this.onRoad(X,Z,.8)||this.inB(X,Z)||this.mask(X,Z)[1]>100)return false}return true};
        if(big){const c=L.filter(q=>Math.abs(q[0]-want)<230&&q[0]>90&&q[0]<len-90).sort((a,b)=>Math.abs(a[0]-want)-Math.abs(b[0]-want));best=c.find(fits)}
        const type=best?kd:'cart';if(!best){const c=L.filter(q=>Math.abs(q[0]-want)<120&&q[0]>70&&q[0]<len-70).sort((a,b)=>Math.abs(a[0]-want)-Math.abs(b[0]-want));best=c.find(q=>[-1.2,0,1.2].every(a=>{const[X,Z]=at(q,a,q[5]/2+1.25);return!this.onRoad(X,Z,.7)&&!this.inB(X,Z)}))}if(!best)continue;
        const q=best,off=q[5]/2+(type==='cart'?1.45:type==='fast'?2.4:4.6),[X,Z]=at(q,0,off),nx=q[4],nz=-q[3],e={leg:k,s:q[0],kind:type,x:X,z:Z,a:Math.atan2(-nx,-nz),mesh:type==='cart'?C[nc%3]:type==='fast'?'fastfood':'karinderya'};
        if(type==='cart'){e.name=['Fishball at kwek-kwek','Ihaw-ihaw','Buko juice'][nc++%3];this.solid(X,Z,1.1,1)}
        else if(type==='fast'){const b=[['MANOK HARI','#7d251d','#efe3c8'],['BURGER KANTO','#a67a2c','#241710'],['PANSITAN 88','#23483a','#e9dcc0']][(nf+++(k==='back'?1:0))%3];e.name=b[0];e.col=[b[1],b[2]]}else e.name=['Karinderya ni Aling Nena','Lutuan ni Mang Boy','Eatery ni Ate Weng',"Tita Baby's Eatery"][(nk+++(k==='back'?2:0))%4];
        if(type!=='cart')for(let a=-W;a<=W;a+=2)for(let b=1;b<=dp+1;b+=2){const[u,v]=at(q,a,q[5]/2+b);oB.add((u/4|0)+','+(v/4|0));this.occ.add((u/4|0)+','+(v/4|0));if(b>=(type==='fast'?3:2.4)&&b<dp-1)this.solid(u,v,1)}
        this.eats.push(e)}}}
  // columns under viaducts and skyways: one in the middle where nothing drives there, otherwise a portal frame over the road
  piers(){for(const[,B]of[...this.buckets])for(const s of B.el){const dx=s.b[0]-s.a[0],dz=s.b[1]-s.a[1],l=Math.hypot(dx,dz);if(l<.3)continue;const ux=dx/l,uz=dz/l,nx=-uz,nz=ux,mx=(s.a[0]+s.b[0])/2,mz=(s.a[1]+s.b[1])/2,up=(s.ea+s.eb)/2;s.cols=null;const at=o=>[mx+nx*o,mz+nz*o],free=(o,m)=>!this.onRoad(...at(o),m);
      if(s.pil&&up>3.2){if(free(0,1.05)){s.cols=[0];this.solid(mx,mz,1.05)}else{const f=g=>{for(let o=2;o<17;o+=.5)if(free(g*o,.75)&&!this.inB(...at(g*o)))return g*o;return null},a=f(-1),b=f(1);if(a!=null&&b!=null){s.cols=[a,b];for(const o of s.cols)this.solid(...at(o),.75)}}}
      if(up>5&&(s.rail?s.pil:s.pil))this.bk(mx,mz).p.push({t:s.rail?'catenary':'lamp2',x:mx,z:mz,a:Math.atan2(ux,uz),y:up+(s.rail?0:.02)})}}
  // sharp bends and U-turns of the route: a long jeep needs the whole corner, so no barriers there
  inBend(x,z){const B=this.bend??=(()=>{const L=[];for(const k of Object.keys(this.D.route)){const H=[];this.walk(k,(S,x,z,tx,tz)=>{H.push([S,x,z,tx,tz]);while(H.length>2&&S-H[1][0]>18)H.shift();const a=H[0];if(a[3]*tx+a[4]*tz<.7){const m=H[H.length>>1];L.push([m[1],m[2]],[x,z])}})}return L})();return B.some(b=>Math.hypot(b[0]-x,b[1]-z)<11)}
  // between two carriageways: barriers where it is tight, a planted island where there is room. Never across the route itself
  medians(){const rt=new Set();for(const k of Object.keys(this.D.route))this.walk(k,(S,x,z)=>{for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++)rt.add(Math.round(x/2+a)+','+Math.round(z/2+b))});
    for(const[,L]of this.rg)for(const s of L){if(s.col!==1||s.w<6||s.md)continue;s.md=1;const dx=s.b[0]-s.a[0],dz=s.b[1]-s.a[1],l=Math.hypot(dx,dz);if(l<1)continue;const ux=dx/l,uz=dz/l,lx=uz,lz=-ux,o=s.w/2,n=Math.max(1,Math.round(l/2.05));for(let i=0;i<n;i++){const t=(i+.5)*l/n,x=s.a[0]+ux*t,z=s.a[1]+uz*t;let gap=0;for(let q=.5;q<11;q+=.5)if(this.onRoad(x+lx*(o+q),z+lz*(o+q),0)){gap=q;break}if(gap<1.1||this.onRoad(x+lx*(o+.55),z+lz*(o+.55),.12))continue;const b=Math.min(gap/2,.75),X=x+lx*(o+b),Z=z+lz*(o+b);if(rt.has(Math.round(X/2)+','+Math.round(Z/2))||this.inB(X,Z)||this.hitSolid(X,Z,.35)||this.inBend(X,Z))continue;const v=hash((s.s0+t)/70|0,s.w|0),face=Math.atan2(lx,lz);
        if(gap<3.4||v<.35){this.bk(X,Z).p.push({t:v<.62?'jersey':v<.8?'plbarrier':'jersey2',x:X,z:Z,a:face});this.solid(X,Z,.42)}else if(i%2===0){const m=gap/2,U=x+lx*(o+m),V=z+lz*(o+m);if(!this.hitSolid(U,V,.5)){this.bk(U,V).p.push({t:v<.7?'island':'island2',x:U,z:V,a:face});this.solid(U,V,.5)}}}}}
  // everything that makes a Philippine street: poles, stalls, parked tricycles, sari-sari stores, walls and plants where lots are empty. Busy near markets, quiet in between
  dress(){const D=this.D,G=!!this.meta.green,low=this.q.tier===0;this.medians();this.poles=[];
    for(const k of Object.keys(D.route)){const r=rng(k==='back'?901:77),nx=[14,14],wl=[0,0],pl=[0,0],last=[null,null];let sd=hash(this.meta.lat*1e4|0,k.length),run=['chbwall','giwall','bouganwall','giwall'];
      const put=(t,x,z,a,rad,o={})=>{const bd=rad&&this.inBend(x,z);if(bd&&!/pole|lamp|light/.test(t))return true;this.bk(x,z).p.push({t,x,z,a,...o});if(rad&&!bd)this.solid(x,z,rad,o.soft);return true};
      this.walk(k,(S,x,z,tx,tz,w)=>{for(const e of[0,1]){const s=e?1:-1,ux=-tz*s,uz=tx*s,at=b=>[x+ux*b,z+uz*b],face=Math.atan2(ux,uz),h=w/2,zn=hash(S/150|0,e*7+k.length+31)*.7+hash(S/55|0,e+5)*.3;
          if(this.eats.some(q=>q.leg===k&&e===1&&Math.abs(q.s-S)<(q.kind==='fast'?11:q.kind==='cart'?4.5:7)))continue;
          // poles down one side, meters and coils and all
          if(S>pl[e]&&(e===0||G)){const[X,Z]=at(h+.62);if(this.clear(X,Z,.16,.3)&&!this.poles.some(p=>Math.abs(p[0]-X)<13&&Math.abs(p[1]-Z)<13&&Math.hypot(p[0]-X,p[1]-Z)<13)){this.poles.push([X,Z]);const q={x:X,z:Z,tx,tz,ty:hash(X|0,Z|0)};put('pole',X,Z,face,.2,{tx,tz});if(last[e]&&Math.hypot(last[e].x-X,last[e].z-Z)<52)this.bk(X,Z).w.push([last[e],q]);last[e]=q;pl[e]=S+(G?38:29)}}
          // frontage: a lot with nothing on it gets a wall and plants rather than bare ground
          if(!G&&S>wl[e]){wl[e]=S+4;const[X,Z]=at(h+2.95);let void_=true;for(const b of[3,5,8])if(this.inB(...at(h+b))||this.onRoad(...at(h+b),.5))void_=false;if(void_&&this.mask(X,Z)[0]<190&&this.clear(X,Z,.5,1.6)&&[-1.9,1.9].every(a=>!this.onRoad(X+tx*a,Z+tz*a,.8)&&!this.inB(X+tx*a,Z+tz*a))){const t=run[(hash(S/36|0,e+9)*4)|0];if(hash(S/4|0,3)>.07)put(t,X,Z,face,1.6);if(r()<.34){const[u,v]=at(h+4.6+r()*2.5);this.bk(u,v).p.push({t:'bananas',x:u,z:v,a:r()*6.28})}if(r()<.3){const[u,v]=at(h+6+r()*6);if(this.clear(u,v,1.5,1.5))this.bk(u,v).t.push([u,v,.85+r()*.6,r()*6.28])}}}
          if(S<nx[e])continue;const busy=!G&&zn>.56,calm=G||zn<.3;nx[e]=S+(busy?4.5+r()*4:calm?11+r()*14:7+r()*8)*(low?1.7:1);const v=r(),[X,Z]=at(h+1.5);
          if(G||this.mask(X,Z)[0]>150){if(v<.62){const[u,q]=at(h+2.6+r()*6);if(this.clear(u,q,1.2,1.4))this.bk(u,q).t.push([u,q,1.1+r()*.7,r()*6.28])}else if(v<.68&&this.clear(X,Z,.8,.9))put('fishball',X,Z,face,1,{soft:1});else if(v<.78&&this.clear(X,Z,.3))put('jeepsign',...at(h+.6),face,.1);else if(v<.86&&this.clear(X,Z,.5))put('aso',X,Z,r()*6.28,0);else if(v<.95&&this.clear(...at(h+1),.7,.6))put('p_moto'+(r()*3|0),...at(h+1.1),face+.5,.6,{car:1,soft:1});continue}
          const T=(t,b,rad,m,a=face,o={})=>{const[u,q]=at(h+b);return this.clear(u,q,rad,m)&&put(t,u,q,a,rad,o)};
          const st=busy?[['fishball',.10,1.45,1.0],['fruit',.13,1.75,1.0],['ihaw',.06,1.5,1.0],['buko',.05,1.45,.9],['crates',.08,1.9,.6],['bollards',.05,.7,.2],['bins',.05,1.8,.6],['p_trike',.14,1.05,.75],['p_moto',.16,1.0,.55],['tubig',.05,2.0,.7],['pots',.05,2.2,.5],['p_car',.05,1.0,.9],['trash',.04,.9,.5],['cctv',.03,.7,.15],['lpgs',.02,2.0,.7],['jeepsign',.06,.6,.15]]:calm?[['pots',.24,2.2,.5],['p_moto',.14,1.0,.55],['aso',.13,1.3,.3],['p_car',.10,1.0,.9],['trash',.08,.9,.5],['hoop',.06,2.2,.5],['planter',.09,1.3,.5],['hydrant',.05,.8,.15],['p_trike',.08,1.05,.75],['bananas',.08,2.4,.5],['jeepsign',.05,.6,.15]]:[['p_moto',.16,1.0,.55],['pots',.09,2.2,.5],['p_trike',.12,1.05,.75],['p_car',.08,1.0,.9],['vulcanizing',.07,1.8,.8],['tubig',.06,2.0,.7],['fishball',.04,1.45,1],['inuman',.06,1.9,.9],['crates',.06,1.9,.6],['aso',.06,1.3,.3],['trash',.05,.9,.5],['plbarrier',.03,.8,.3],['roadwork',.05,1.5,.9],['cones',.04,.8,.3],['urinal',.03,1.6,.6],['bins',.04,1.8,.6],['planter',.05,1.3,.5],['cctv',.03,.7,.15],['hydrant',.02,.8,.15],['jeepsign',.05,.6,.15]];
          let c=0,t=null;for(const q of st)if(v<(c+=q[1])){t=q;break}if(!t)continue;let[nme,,b,rad]=t,m=Math.min(rad,b-.35);
          if(nme==='p_moto'){const n=1+(r()*(busy?5:3)|0);for(let i=0;i<n;i++){const o=i*.72,X1=x+tx*o+ux*(h+b),Z1=z+tz*o+uz*(h+b);if(this.clear(X1,Z1,.3,.55)){put('p_moto'+(r()*3|0),X1,Z1,face+.35+r()*.25,0,{car:1});this.solid(X1,Z1,.42,1)}}}
          else if(nme==='p_trike'){const n=1+(r()*(busy?4:2)|0),a=Math.atan2(-tx*s,-tz*s);for(let i=0;i<n;i++){const o=i*2.6,X1=x+tx*o+ux*(h+b),Z1=z+tz*o+uz*(h+b);if(this.clear(X1,Z1,.6,.4))put('p_trike'+(r()*3|0),X1,Z1,a,.7,{car:1,soft:1})}}
          else if(nme==='p_car')T('p_car'+(r()*4|0),b,.9,.2,Math.atan2(-tx*s,-tz*s),{car:1});else if(nme==='aso')T('aso',b,.25,.3,r()*6.28);else if(T(nme,b,rad,m,nme==='trash'?r()*6.28:face,{soft:1})&&nme==='fishball'&&busy&&r()<.4)nx[e]=S+3.5}});
      // sari-sari stores stand on lot corners and gaps between houses
      let ns=60;this.walk(k,(S,x,z,tx,tz,w)=>{if(G||S<ns)return;for(const s of[1,-1]){const ux=-tz*s,uz=tx*s,X=x+ux*(w/2+3.6),Z=z+uz*(w/2+3.6);if([[0,0],[-1.6,0],[1.6,0],[0,1.6]].every(([a,b])=>this.clear(X+tx*a+ux*b,Z+tz*a+uz*b,.3,1.6))){this.bk(X,Z).p.push({t:'sarisari',x:x+ux*(w/2+2.5),z:z+uz*(w/2+2.5),a:Math.atan2(ux,uz)});this.solid(X,Z,1.5);ns=S+90+r()*90;break}}})}}
  free(x,z,r){for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++)if(this.occ.has(((x+a*r)/4|0)+','+((z+b*r)/4|0)))return false;return this.mask(x,z)[1]<100}
  build(k){
    const[cx,cz]=k.split(',').map(Number),B=this.buckets.get(k),g=new THREE.Group(),M=this.M,add=(b,m,o={})=>{const q=b.geo?b.geo():b;if(!q)return;const s=new THREE.Mesh(q,m);s.castShadow=!!o.c;s.receiveShadow=o.r!==false;s.renderOrder=o.o||0;s.matrixAutoUpdate=false;g.add(s);return s};
    // ground tile (aligned to 20 m terrain grid)
    const c=this.g.c,n=CH/c,p=[],nn=[],ix=[],x0=cx*CH,z0=cz*CH,ox=((x0-this.g.x)/c)%1;
    for(let j=0;j<=n;j++)for(let i=0;i<=n;i++){const x=x0+i*c,z=z0+j*c;p.push(x,this.h(x,z),z);const e=8,a=this.h(x-e,z)-this.h(x+e,z),b=this.h(x,z-e)-this.h(x,z+e),l=Math.hypot(a,2*e,b);nn.push(a/l,2*e/l,b/l)}
    for(let j=0;j<n;j++)for(let i=0;i<n;i++){const a=j*(n+1)+i;ix.push(a,a+n+1,a+1,a+1,a+n+1,a+n+2)}
    const gg=new THREE.BufferGeometry();gg.setAttribute('position',new THREE.Float32BufferAttribute(p,3));gg.setAttribute('normal',new THREE.Float32BufferAttribute(nn,3));gg.setIndex(ix);add(gg,this.ground,{o:-3});
    if(B){
      const r=new Buf(),aR=[],rv=(x,y,z,lat,sv,w,col)=>{aR.push(lat,sv,w,col);return r.v(x,y,z,0,1,0,lat/3,sv/3)};
      const strip=(s,w,col,lift)=>{for(const e of[0]){const pa=[s.a[0]+s.na[0]*-w/2,s.a[1]+s.na[1]*-w/2],pb=[s.a[0]+s.na[0]*w/2,s.a[1]+s.na[1]*w/2],pc=[s.b[0]+s.nb[0]*w/2,s.b[1]+s.nb[1]*w/2],pd=[s.b[0]+s.nb[0]*-w/2,s.b[1]+s.nb[1]*-w/2];
        const v0=s.s0,v1=s.s1,H=w/2,ha=(this.h(...pa)+this.h(...pb)+2*this.h(...s.a))/4,hb=(this.h(...pc)+this.h(...pd)+2*this.h(...s.b))/4;const Y=(q,h)=>Math.max(this.h(...q),h-.12)+lift;
        const ma=rv(s.a[0],this.h(...s.a)+lift,s.a[1],0,v0,w,col),mb=rv(s.b[0],this.h(...s.b)+lift,s.b[1],0,v1,w,col);
        const i=[rv(pa[0],Y(pa,ha),pa[1],-H,v0,w,col),rv(pb[0],Y(pb,ha),pb[1],H,v0,w,col),rv(pc[0],Y(pc,hb),pc[1],H,v1,w,col),rv(pd[0],Y(pd,hb),pd[1],-H,v1,w,col)];
        r.i.push(i[0],ma,mb,i[0],mb,i[3],ma,i[1],i[2],ma,i[2],mb)}};
      const R=B.r.slice().sort((a,b)=>a.rk-b.rk);for(const s of R)if(s.sw)strip(s,s.w+s.sw*2,3,.09);for(const s of R)strip(s,s.w,s.col,.1);
      for(const s of B.big){strip(s,s.w,s.col,.1)}
      if(r.i.length){const rg=r.geo();rg.setAttribute('aR',new THREE.Float32BufferAttribute(aR,4));add(rg,M.road,{o:-2})}
      // curbs, broken wherever a side street or driveway opens
      {const C=new Buf(),k1=new THREE.Color('#dcdcd8'),k2=new THREE.Color('#c3c3c0');for(const s of B.r){if(s.rk<2)continue;const dx=s.b[0]-s.a[0],dz=s.b[1]-s.a[1],l=Math.hypot(dx,dz);if(l<.5)continue;const n=Math.max(1,Math.round(l/2.4));for(const e of[-1,1]){const o=e*(s.w/2+.1),P=t=>[s.a[0]+dx*t+(s.na[0]+(s.nb[0]-s.na[0])*t)*o,s.a[1]+dz*t+(s.na[1]+(s.nb[1]-s.na[1])*t)*o];for(let i=0;i<n;i++){const a=P(i/n),b=P((i+1)/n),x=(a[0]+b[0])/2,z=(a[1]+b[1])/2;if(this.onRoad(x+s.na[0]*e*.25,z+s.na[1]*e*.25,-.02)||this.inLot(x,z,2))continue;const L=Math.hypot(b[0]-a[0],b[1]-a[1]);if(L<.1)continue;const ux=(b[0]-a[0])/L,uz=(b[1]-a[1])/L;if(this.mask(x+s.na[0]*e*3,z+s.na[1]*e*3)[1]>110){C.box(x,this.h(x,z)+.18,z,.4,.5,L+.02,ux,uz,k1);C.box(x,this.h(x,z)+1.02,z,.26,.16,L+.02,ux,uz,k1);for(let q=-1;q<=1;q++)C.box(x+ux*q*L/3,this.h(x,z)+.7,z+uz*q*L/3,.16,.6,.22,ux,uz,k2)}else C.box(x,this.h(x,z)+.12,z,.24,.34,L+.02,ux,uz,hash(s.s0+i|0,e+2)<.5?k1:k2)}}}add(C,M.conc)}
      // buildings
      const W={res:new Buf(),office0:new Buf(),office1:new Buf(),office2:new Buf(),ads:new Buf(),shop:new Buf(),shut:new Buf(),roof:new Buf(),conc:new Buf(),sign:new Buf()},col=new THREE.Color(),dim=new THREE.Color();
      for(const id of B.b){const[h0,P]=this.bpoly[id],n=P.length/2,rn=rng(id*7919+13);let A=0,hm=1e9,hM=-1e9;for(let i=0;i<n;i++){const j=(i+1)%n;A+=P[2*i]*P[2*j+1]-P[2*j]*P[2*i+1];const y=this.h(P[2*i]/10,P[2*i+1]/10);hm=Math.min(hm,y);hM=Math.max(hM,y)}
        const ar=Math.abs(A)/200,sg=A>0?1:-1;let H=h0>8?h0:(ar>350?(6+rn()*6):(rn()<.3?3.4:rn()<.7?6.3:9.3)),off=H>=17||ar>900;if(off)H=Math.max(H,10);const base=hM,top=base+H;
        col.copy(PASTEL[rn()*PASTEL.length|0]);if(off)col.lerp(new THREE.Color(1,1,1),.62);const sh=.82+rn()*.2;col.multiplyScalar(sh);const isShop=rn()<.78,uo=(rn()*8|0)*.125,uo2=(rn()*4|0)*.25,vo=(rn()*4|0)*.25;let run=0;
        for(let i=0;i<n;i++){const j=(i+1)%n,a=[P[2*i]/10,P[2*i+1]/10],b=[P[2*j]/10,P[2*j+1]/10],dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz);if(l<.15)continue;const nx=dz/l*sg,nz=-dx/l*sg,mx=(a[0]+b[0])/2+nx*5,mz=(a[1]+b[1])/2+nz*5,st=l>2.6&&this.near.has((mx/5|0)+','+(mz/5|0));
          const quad=(b_,y0,y1,u0,u1,v0,v1,c)=>{const e=[b_.v(a[0],y0,a[1],nx,0,nz,u0,v0,c),b_.v(b[0],y0,b[1],nx,0,nz,u1,v0,c),b_.v(b[0],y1,b[1],nx,0,nz,u1,v1,c),b_.v(a[0],y1,a[1],nx,0,nz,u0,v1,c)];sg>0?b_.q(e[0],e[3],e[2],e[1]):b_.q(e[0],e[1],e[2],e[3])};
          const pt=(f,o)=>[a[0]+dx*f+nx*o,a[1]+dz*f+nz*o],sheet=(b_,A,B_,C,D_,c,uv)=>{const e=[A,B_,C,D_].map((q,k)=>b_.v(q[0],q[1],q[2],0,.8,0,uv?uv[k][0]:k%3?1:0,uv?uv[k][1]:k>1?1:0,c));b_.q(e[0],e[1],e[2],e[3]);b_.q(e[3],e[2],e[1],e[0])};
          let y0=hm-.6;const bays=(m,per)=>{const k=Math.max(1,Math.round(l/m));return k/per};const fl=u=>sg>0?[u,0]:[0,u];
          if(st&&!off||st&&rn()<.9){const bf=W[isShop?'shop':'shut'],u=bays(4,isShop?8:4),o=isShop?uo:uo2,[p0,p1]=fl(u);quad(bf,base,base+3.6,o+p0,o+p1,.0,1,isShop?dim.set('#ffffff'):col);if(hm<base-.1)quad(W.roof,y0,base,0,l/4,0,1,dim.set('#8a8580'));y0=base+3.6;
            // striped awnings and hanging signs over the shopfronts
            if(l>3){const nb=Math.max(1,Math.round(l/4)),AW=['#6e2a24','#2e4860','#3c5646','#7d6a44','#5a5148','#3a3f46'];for(let k=0;k<nb;k++){const f0=(k+.06)/nb,f1=(k+.94)/nb;if(rn()<.6){const cA=new THREE.Color(AW[rn()*6|0]),cW=new THREE.Color('#cfc6b2'),st=6,dp=1.0+rn()*.5;for(let e=0;e<st;e++){const g0=f0+(f1-f0)*e/st,g1=f0+(f1-f0)*(e+1)/st,p0=pt(g0,.03),p1=pt(g1,.03),q0=pt(g0,dp),q1=pt(g1,dp),c=e%2?cW:cA,yt=base+2.75,yb=base+2.28;sheet(W.conc,[p0[0],yt,p0[1]],[p1[0],yt,p1[1]],[q1[0],yb,q1[1]],[q0[0],yb,q0[1]],c);sheet(W.conc,[q0[0],yb,q0[1]],[q1[0],yb,q1[1]],[q1[0],yb-.2,q1[1]],[q0[0],yb-.2,q0[1]],c)}}
              if(rn()<.42&&top>base+4.6){const f=f0+rn()*(f1-f0),s=.95+rn()*.7,y=base+3.75+rn()*.5,p0=pt(f,.12),p1=pt(f,.12+s),c=rn()*16|0,u0=(c%4)/4+.004,u1=u0+.242,v1=1-(c>>2)/4-.004,v0=v1-.242,w=dim.set('#ffffff');for(const d of[1,-1]){const L=d*sg>0?p0:p1,Rr=d*sg>0?p1:p0,o=.05*d,ox=dx/l*o,oz=dz/l*o,N=[dx/l*d,0,dz/l*d],vv=(p,Y,u,v)=>W.sign.v(p[0]+ox,Y,p[1]+oz,N[0],0,N[2],u,v,w),e=[vv(L,y,u0,v0),vv(Rr,y,u1,v0),vv(Rr,y+s,u1,v1),vv(L,y+s,u0,v1)];W.sign.q(e[0],e[1],e[2],e[3])}}}}
          }
          // window air-con units and ledges
          if(!off&&st&&l>3&&this.q.tier){const nl=Math.floor((top-base-3.6)/3);for(let k=0;k<nl;k++)for(let u=0;u<l/4;u++)if(rn()<.12){const q=pt((u+.3+rn()*.4)/(l/4),.28);if(q)W.conc.box(q[0],base+4.5+k*3,q[1],.75,.45,.5,nx,nz,dim.set('#d9d6cd'))}
            const q=pt(.5,.14);W.conc.box(q[0],top,q[1],l,.22,.4,nx,nz,dim.set('#b9b3a6'))}
          if(st&&!off&&this.q.tier&&l>4&&top-base>6&&rn()<.42){const f=.3+rn()*.4,bw=Math.min(l*.5,3.2),q=pt(f,.5),q2=pt(f,.97),ux=dx/l,uz=dz/l;W.conc.box(q[0],base+3.72,q[1],bw,.12,1,nx,nz,dim.set('#a9a59b'));W.roof.box(q2[0],base+4.62,q2[1],bw,.05,.05,nx,nz,dim.set('#35322e'));for(let k=0;k<=8;k++){const o=(k/8-.5)*bw;W.roof.box(q2[0]+ux*o,base+4.2,q2[1]+uz*o,.03,.86,.03,nx,nz,dim)}if(rn()<.6)for(let k=0;k<4;k++){const o=(k/4-.36)*bw;W.conc.box(q2[0]+ux*o+nx*.04,base+4.36,q2[1]+uz*o+nz*.04,.42,.5+.12*(k%2),.03,nx,nz,dim.set(['#8c8f96','#7a3d38','#48617e','#c9c2b2'][(k+id)%4]))}}
          if(st&&l>7){const cell=rn()*8|0,U0=(cell%2)/2+.002,V1=1-(cell>>1)/4-.002,ad=(A,B_,ya,yb)=>{const w=dim.set('#ffffff'),v=(p,y,u,q)=>W.ads.v(p[0],y,p[1],nx,0,nz,u,q,w),L=sg>0?B_:A,Q=sg>0?A:B_,e=[v(L,ya,U0,V1-.246),v(Q,ya,U0+.496,V1-.246),v(Q,yb,U0+.496,V1),v(L,yb,U0,V1)];W.ads.q(e[0],e[1],e[2],e[3])};
            if(H>7&&rn()<(off?.3:.12)){const w=Math.min(l*.9,8+rn()*3),h=w/2,f=.5,q=w/2/l,A=pt(f-q,-.5),B_=pt(f+q,-.5);ad(A,B_,top+1.1,top+1.1+h);const c=pt(.5,-.62);W.roof.box(c[0],top+1.1+h/2,c[1],w+.3,h+.3,.14,nx,nz,dim.set('#4b4a48'));for(const o of[-.35,0,.35]){const z=pt(.5+o*w/l,-.8);W.roof.box(z[0],top+.7+h/2,z[1],.14,h+1.4,.14,nx,nz,dim.set('#55534f'))}}
            else if(l>9&&top-base>9&&rn()<.22){const w=Math.min(l*.8,9),q=w/2/l;ad(pt(.5-q,.05),pt(.5+q,.05),base+4,base+4+w/2)}}
          if(top>y0+.4){const bf=W[off?'office'+id%3:'res'],u=bays(off?2:4,off?8:4),[p0,p1]=fl(u),fh=Math.max(1,Math.round((top-y0)/3))/4;quad(bf,y0,top,uo2+p0,uo2+p1,vo,vo+fh,col)}
        }
        // roof: tin gables on houses, flat decks on the rest
        const gab=!off&&n===4&&ar<340&&ar>18&&rn()<.62;if(gab){const Q=[];for(let i=0;i<4;i++)Q.push([P[2*i]/10,P[2*i+1]/10]);const L0=Math.hypot(Q[1][0]-Q[0][0],Q[1][1]-Q[0][1]),L1=Math.hypot(Q[2][0]-Q[1][0],Q[2][1]-Q[1][1]);if(L0<L1)Q.push(Q.shift());const S_=Math.min(L0,L1),cx_=(Q[0][0]+Q[1][0]+Q[2][0]+Q[3][0])/4,cz_=(Q[0][1]+Q[1][1]+Q[2][1]+Q[3][1])/4,E=Q.map(([x,z])=>{const d=Math.hypot(x-cx_,z-cz_)||1;return[x+(x-cx_)/d*.75,z+(z-cz_)/d*.75]}),md=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2],R0=md(E[3],E[0]),R1=md(E[1],E[2]),hr=top+Math.min(2.3,S_*.2)+.25,ye=top-.02,rc=ROOF[rn()*ROOF.length|0],
          face=(b_,pts,c,sc=1)=>{const[A,B2,C]=pts,ax=B2[0]-A[0],ay=B2[1]-A[1],az=B2[2]-A[2],bx=C[0]-A[0],by=C[1]-A[1],bz=C[2]-A[2];let X=ay*bz-az*by,Y=az*bx-ax*bz,Z=ax*by-ay*bx,l=Math.hypot(X,Y,Z)||1;const out=Y/l>.05||Math.abs(Y/l)<=.05&&X*(A[0]-cx_)+Z*(A[2]-cz_)>0;if(!out){X=-X;Y=-Y;Z=-Z}const w=Math.hypot(ax,az)/3,i=pts.map((p,k)=>b_.v(p[0],p[1],p[2],X/l,Y/l,Z/l,k===1||k===2?w:0,k>1?S_/5:0,c)),o=out?i:i.slice().reverse();for(let k=1;k<o.length-1;k++)b_.i.push(o[0],o[k],o[k+1])},v3=(p,y)=>[p[0],y,p[1]];
          face(W.roof,[v3(E[0],ye),v3(E[1],ye),v3(R1,hr),v3(R0,hr)],rc);face(W.roof,[v3(E[2],ye),v3(E[3],ye),v3(R0,hr),v3(R1,hr)],rc);const g0=md(Q[3],Q[0]),g1=md(Q[1],Q[2]);face(W.conc,[v3(Q[3],top),v3(Q[0],top),v3(g0,hr-.12)],col);face(W.conc,[v3(Q[1],top),v3(Q[2],top),v3(g1,hr-.12)],col);
          for(const[a,b]of[[E[0],E[1]],[E[2],E[3]]]){const l=Math.hypot(b[0]-a[0],b[1]-a[1])||1;W.roof.box((a[0]+b[0])/2,ye-.05,(a[1]+b[1])/2,l,.16,.06,-(b[1]-a[1])/l,(b[0]-a[0])/l,dim.set('#6c6a64'))}}
        const pts=[];for(let i=0;i<n;i++)pts.push(new THREE.Vector2(P[2*i]/10,P[2*i+1]/10));let T_;try{T_=THREE.ShapeUtils.triangulateShape(pts,[])}catch{T_=[]}const rc=off?dim.set('#9a9893'):ROOF[rn()*ROOF.length|0],b0=W.roof.p.length/3;for(const q of pts)W.roof.v(q.x,top,q.y,0,1,0,q.x/7,q.y/7,rc);if(!gab)for(const t of T_){const[a,b,c]=t,f=(pts[b].x-pts[a].x)*(pts[c].y-pts[a].y)-(pts[b].y-pts[a].y)*(pts[c].x-pts[a].x);f<0?W.roof.i.push(b0+a,b0+b,b0+c):W.roof.i.push(b0+a,b0+c,b0+b)}
        if(!off&&!gab&&ar>30&&rn()<.35){const q=pts[rn()*n|0],mx=(q.x*2+pts[0].x+pts[n>>1].x)/4,mz=(q.y*2+pts[0].y+pts[n>>1].y)/4;W.roof.box(mx,top+.9,mz,1.1,1.8,1.1,0,1,dim.set('#46627a'))}
      }
      for(const t in W)add(W[t],M[t],{c:this.q.tier>0&&t!=='sign'});
      // elevated road / rail
      const E=new Buf(),cc=new THREE.Color('#d6d6d4'),cd=new THREE.Color('#a4a6a8');
      for(const s of B.el){const dx=s.b[0]-s.a[0],dz=s.b[1]-s.a[1],l=Math.hypot(dx,dz);if(l<.3)continue;const ux=dx/l,uz=dz/l,ya=this.h(...s.a)+s.ea,yb=this.h(...s.b)+s.eb,mx=(s.a[0]+s.b[0])/2,mz=(s.a[1]+s.b[1])/2,w=s.w,nx=-uz,nz=ux,th=s.rail?1.5:Math.min(1,Math.max(s.ea,s.eb)+.2);
        const P=(p,y,o)=>[p[0]+nx*o,y,p[1]+nz*o],face=(a,b,c,d,N,k)=>{const i=[a,b,c,d].map((q,e)=>E.v(...q,...N,e===0||e===3?0:l/4,e<2?0:.5,k));E.q(...i);E.q(i[3],i[2],i[1],i[0])};
        const o=w/2;face(P(s.a,ya,-o),P(s.b,yb,-o),P(s.b,yb,o),P(s.a,ya,o),[0,1,0],s.rail?cd:cd);face(P(s.a,ya-th,-o),P(s.b,yb-th,-o),P(s.b,yb-th,o),P(s.a,ya-th,o),[0,-1,0],cd);
        for(const e of[-1,1])face(P(s.a,ya-th,o*e),P(s.b,yb-th,o*e),P(s.b,yb+.9,o*e),P(s.a,ya+.9,o*e),[nx*e,0,nz*e],cc);
        const gy=this.h(mx,mz),y=(ya+yb)/2;if(s.cols){const T_=y-th,N8=10,one=s.cols.length<2,hw=Math.min(w*.47,4.6);for(const o of s.cols){const px=mx+nx*o,pz=mz+nz*o,g0=this.h(px,pz),ring=(yy,rw,rl)=>Array.from({length:N8},(_,i)=>{const a=i/N8*6.2832,c=Math.cos(a),q=Math.sin(a),X=c*rw,Zz=q*rl;return[px+nx*X+ux*Zz,yy,pz+nz*X+uz*Zz,nx*c+ux*q,nz*c+uz*q]}),RR=one?[ring(g0-.4,.95,.95),ring(T_-2.4,.92,.92),ring(T_-1.2,hw*.64,1.0),ring(T_-.5,hw,1.05),ring(T_,hw,1.05)]:[ring(g0-.4,.7,.7),ring(T_-1.2,.68,.68)];for(let j=0;j<RR.length-1;j++)for(let i=0;i<N8;i++){const p=RR[j],q=RR[j+1],i2=(i+1)%N8,v=[p[i],p[i2],q[i2],q[i]].map((c,e)=>E.v(c[0],c[1],c[2],c[3],one&&(j===1||j===2)?-.4:0,c[4],(i+(e===1||e===2?1:0))*.3,c[1]/4,cc));E.q(v[0],v[3],v[2],v[1])}}
          if(!one){const c=(s.cols[0]+s.cols[1])/2,L=s.cols[1]-s.cols[0]+2;E.box(mx+nx*c,T_-.7,mz+nz*c,L,1.4,1.5,ux,uz,cc)}}}
      add(E,M.conc,{c:true});
      // vegetation
      if(B.t.length){const kd=this.meta.trees,lim=[.55,.85,1][this.q.tier],L=B.t.slice(0,Math.ceil(B.t.length*lim)),m=new THREE.Matrix4(),qn=new THREE.Quaternion(),up=new V3(0,1,0);const kinds=kd==='palm'?['palm','tree']:[kd];
        kinds.forEach((K,ki)=>{const S=L.filter((_,i)=>kinds.length<2||(i%2===ki));if(!S.length)return;const gs=K==='palm'?[[this.props.palm,M.prop]]:[[this.trunk(K)[0],M.conc],[this.trunk(K)[1],K==='pine'?M.needle:M.leaf]];
          for(const[ge,mt]of gs){const im=new THREE.InstancedMesh(ge,mt,S.length);S.forEach((t,i)=>im.setMatrixAt(i,m.compose(new V3(t[0],this.h(t[0],t[1])-.1,t[1]),qn.setFromAxisAngle(up,t[3]),new V3(t[2],t[2]*(K==='tree'?.9:1),t[2]))));im.castShadow=this.q.tier>0;im.receiveShadow=true;im.computeBoundingSphere();g.add(im)}})}
      // props
      const by={};for(const q of B.p)(by[q.t]??=[]).push(q);for(const t in by){if(!this.props[t])continue;const im=new THREE.InstancedMesh(this.props[t],t==='parol'?M.parol:by[t][0].car?M.car:M.prop,by[t].length),m=new THREE.Matrix4(),qn=new THREE.Quaternion(),up=new V3(0,1,0);by[t].forEach((q,i)=>im.setMatrixAt(i,m.compose(new V3(q.x,this.h(q.x,q.z)+(q.y||0),q.z),qn.setFromAxisAngle(up,q.a),new V3(1,1,1))));im.castShadow=this.q.tier>0&&t!=='parol';im.receiveShadow=true;im.computeBoundingSphere();g.add(im)}
      // tangled wires
      if(B.w.length){const v=[],HW=[[-.88,9.2],[-.42,9.2],[.42,9.2],[.88,9.2],[-.6,8.02],[.6,8.02],[.05,7.1],[-.12,6.5],[.16,6.25],[.02,5.95],[-.05,5.6]];for(const[a,b]of B.w)HW.forEach(([o,y],k)=>{if(this.q.tier===0&&k%2)return;const sg=k<6?.5:.75+hash(a.x|0,k)*.75,t=k<6?.009:k>8?.026:.015,ya=this.h(a.x,a.z)+y,yb=this.h(b.x,b.z)+y;let p;for(let i=0;i<=7;i++){const f=i/7,q=[a.x+(b.x-a.x)*f-a.tz*o,ya+(yb-ya)*f-sg*4*f*(1-f),a.z+(b.z-a.z)*f+a.tx*o];if(p){const w=t*.7,X=-a.tz*w,Z=a.tx*w;v.push(p[0]-X,p[1]-t,p[2]-Z,q[0]-X,q[1]-t,q[2]-Z,q[0]+X,q[1]+t,q[2]+Z,p[0]-X,p[1]-t,p[2]-Z,q[0]+X,q[1]+t,q[2]+Z,p[0]+X,p[1]+t,p[2]+Z)}p=q}});
        const lg=new THREE.BufferGeometry();lg.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.add(new THREE.Mesh(lg,M.cable??=new THREE.MeshBasicMaterial({color:0x17171a,side:THREE.DoubleSide})))}
    }
    this.group.add(g);return g;
  }
  trunk(k){this._t??={};return this._t[k]??=((a)=>{const c=a[0].attributes.position.count;return a})(treeGeos(k,this.q))}
  update(x,z,all){const R=this.q.view+CH*.6,a=Math.ceil(R/CH),cx=Math.floor(x/CH),cz=Math.floor(z/CH),want=[];
    for(let i=-a;i<=a;i++)for(let j=-a;j<=a;j++){const k=(cx+i)+','+(cz+j),d=Math.hypot((cx+i+.5)*CH-x,(cz+j+.5)*CH-z);if(d<R&&!this.chunks.has(k))want.push([d,k])}
    want.sort((p,q)=>p[0]-q[0]);let n=all?999:1;const t0=performance.now();while(n--&&want.length){const k=want.shift()[1];this.chunks.set(k,this.build(k));if(!all&&performance.now()-t0>7)break}
    for(const[k,g]of this.chunks){const[i,j]=k.split(',').map(Number);if(Math.hypot((i+.5)*CH-x,(j+.5)*CH-z)>R+CH){this.group.remove(g);g.traverse(o=>{if(o.isInstancedMesh)o.dispose();else if(o.geometry)o.geometry.dispose()});this.chunks.delete(k)}}
    return want.length}
  patch(x,z,tx,tz,w,len,col){ // crosswalks / clean junctions on top of the road
    const h=len/2;this.bk(x,z).big.push({a:[x-tx*h,z-tz*h],b:[x+tx*h,z+tz*h],na:[-tz,tx],nb:[-tz,tx],w,col,s0:0,s1:len,rk:9})}
  collide(x,z,r,wo){let px=0,pz=0,hit=0;const i=x/8|0,j=z/8|0;for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++){const E=this.edges.get((i+a)+','+(j+b));if(E)for(const e of E){const dx=e[2]-e[0],dz=e[3]-e[1],t=Math.max(0,Math.min(1,((x-e[0])*dx+(z-e[1])*dz)/(dx*dx+dz*dz||1))),qx=x-e[0]-dx*t,qz=z-e[1]-dz*t,d=Math.hypot(qx,qz);if(d<r&&d>1e-4){const k=(r-d)/d;if(r-d>hit){hit=r-d;px=qx*k;pz=qz*k}}}}if(!wo){const q=this.hitSolid(x,z,r-.12);if(q){const ex=x-q[0],ez=z-q[1],d=Math.hypot(ex,ez)||.01,k=q[2]+r-.12-d;if(k>hit){hit=k;px=ex/d*k;pz=ez/d*k}}}return hit?[px,pz,hit]:null}
  dispose(){this.scene.remove(this.group);this.group.traverse(o=>{if(o.isInstancedMesh)o.dispose();else if(o.geometry)o.geometry.dispose()});this.ground.dispose();this.gu.tM.value.dispose()}
}
// ---------------------------------------------------------------- sky, light, weather
const PANO={dawn:[.597,[.537,.49,.464],[.177,.229,.349]],day:[.597,[.343,.373,.449],[.304,.343,.454]],late:[.642,[.507,.585,.612],[.197,.221,.295]],sunset:[.567,[.583,.551,.479],[.126,.211,.365]],dusk:[.581,[.394,.307,.348],[.264,.283,.433]],cloud:[.599,[.244,.262,.301],[.344,.382,.464]]}; // [sun position, mean horizon, mean zenith]
export class Sky{
  constructor(scene,renderer,q){this.scene=scene;this.r=renderer;this.q=q;this.P=q.pano;
    this.u={sA:{value:null},sB:{value:null},mA:{value:new THREE.Color()},mB:{value:new THREE.Color()},ra:{value:0},rb:{value:0},f:{value:0},hor:{value:new THREE.Color()},sC:{value:null},mC:{value:new THREE.Color()},rc:{value:0},fc:{value:0},st:{value:0},md:{value:new V3(0,1,0)}};
    // two photographed skies (Poly Haven, CC0) cross-faded, each turned so its sun sits over the game's sun; haze joins them to the fog
    this.mat=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,uniforms:this.u,vertexShader:'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
      fragmentShader:`varying vec3 d;uniform sampler2D sA,sB,sC;uniform vec3 mA,mB,mC,hor,md;uniform float ra,rb,rc,f,fc,st;
      vec3 S(sampler2D s,float a,float y){return textureLod(s,vec2(a,1.-y),0.).rgb;}
      void main(){vec3 v=normalize(d);float a=atan(v.z,v.x)/6.2831853+.5,y=clamp((.5-asin(clamp(v.y,-1.,1.))/3.1415927)/.52,.002,.945);vec3 c=mix(S(sA,a+ra,y)*mA,S(sB,a+rb,y)*mB,f);if(fc>.003)c=mix(c,S(sC,a+rc,y)*mC,fc);float lm=dot(c,vec3(.25,.6,.15));c=mix(vec3(lm)*vec3(1.05,1.,.92),c,.62);c=mix(hor,c,smoothstep(-.02,.26,v.y));
      if(st>.01&&v.y>.03){vec2 g=vec2(a*420.,asin(v.y)*67.),i=floor(g),o=fract(g)-.5;float h=fract(sin(dot(i,vec2(127.1,311.7)))*43758.5453),k=fract(h*917.3);c+=vec3(.9,.93,1.)*step(.955,h)*smoothstep(.3,.0,length(o-(vec2(k,fract(k*37.))-.5)*.4))*(.12+.4*k*k)*st*smoothstep(.03,.4,v.y);
        float d_=distance(v,md);c+=vec3(1.,.97,.88)*st*(smoothstep(.026,.023,d_)*.95+.1*exp(-d_*9.));}
      c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.;
      gl_FragColor=vec4(max(c,0.),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`});
    this.mesh=new THREE.Mesh(new THREE.SphereGeometry(1,24,16),this.mat);this.mesh.frustumCulled=false;this.mesh.renderOrder=-10;scene.add(this.mesh);
    if(q.sky){this.su={a:{value:q.sky[0]},g:{value:q.sky[1]},c:{value:new THREE.Color()},f:{value:new THREE.Color()},n:{value:0}};this.sk=new THREE.Mesh(new THREE.CylinderGeometry(1,1,.17,48,1,true),new THREE.ShaderMaterial({uniforms:this.su,side:THREE.BackSide,transparent:true,depthWrite:false,fog:false,vertexShader:'varying vec2 u;void main(){u=uv;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position+vec3(0.,.07,0.),1.);gl_Position=p.xyww;}',fragmentShader:`varying vec2 u;uniform sampler2D a,g;uniform vec3 c,f;uniform float n;void main(){vec2 q=vec2(u.x*2.,u.y);float A=texture2D(a,q).a;vec3 k=mix(f,c,smoothstep(.05,.95,u.y)*.75+.1)+texture2D(g,q).rgb*n*A;gl_FragColor=vec4(k,A*smoothstep(0.,.12,u.y));
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`}));this.sk.frustumCulled=false;this.sk.renderOrder=-9;scene.add(this.sk)}
    this.sun=new THREE.DirectionalLight(0xffffff,3);this.sun.castShadow=q.shadow>0;this.hemi=new THREE.HemisphereLight(0xffffff,0x888888,1);scene.add(this.sun,this.sun.target,this.hemi);
    if(q.shadow){const s=this.sun.shadow;s.mapSize.set(q.shadow,q.shadow);const R=q.tier>1?52:38;Object.assign(s.camera,{left:-R,right:R,top:R,bottom:-R,near:1,far:260});s.bias=-.0004;s.normalBias=.06}
    this.pm=new THREE.PMREMGenerator(renderer);scene.fog=new THREE.Fog(0xffffff,60,q.view);this.es=new THREE.Scene();this.em=new THREE.Mesh(new THREE.SphereGeometry(1,24,16),this.mat);this.es.add(this.em);const gm=new THREE.Mesh(new THREE.CircleGeometry(30,24).rotateX(-Math.PI/2),this.gm=new THREE.MeshBasicMaterial({color:0x777066}));gm.position.y=-1.5;this.es.add(gm);
  }
  set(hour,wx,cool){const X_=typeof wx==='object'&&wx?wx:{c:wx?1:0,r:wx?.8:0,f:wx?.3:0},rain=X_.c; // sunlight keyed by hour: [hour, colour, strength]
    const K=[[0,'#000000',0],[5.1,'#ff9c6a',0],[5.7,'#ffa878',1.1],[6.4,'#ffc796',2.4],[7.6,'#ffe2be',3.3],[10,'#fff1dc',4.0],[14,'#fff0d8',4.1],[16.4,'#ffd9a4',3.5],[17.6,'#ffab6c',2.0],[18.3,'#e08a6a',.45],[19.1,'#000000',0],[24,'#000000',0]];
    let i=1;while(K[i][0]<hour)i++;const a=K[i-1],b=K[i],f=(hour-a[0])/(b[0]-a[0]),u=this.u,sc=new THREE.Color(a[1]).lerp(new THREE.Color(b[1]),f);let I=a[2]+(b[2]-a[2])*f;
    const day=Math.max(0,Math.min(1,I/2.6)),nt=this.night=1-Math.min(1,I/.9),low=this.low=Math.max(0,1-I/3.4)*(1-nt);const an=(hour-6)/12*Math.PI,el=Math.max(.12,Math.sin(an));this.dir=new V3(Math.cos(an)*.9,el,.42).normalize();
    const N=['cloud',.085,'#a9b6d8'],W=[[0,...N],[4.6,...N],[5.5,'dawn',.5,'#ffffff'],[6.5,'dawn',.95,'#ffffff'],[8,'day',1.5,'#ffffff'],[15,'day',1.5,'#ffffff'],[16.5,'late',1.2,'#ffffff'],[17.6,'sunset',1.05,'#ffeedd'],[18.4,'dusk',.62,'#ffffff'],[19.1,...N],[24,...N]];let j=1;while(W[j][0]<hour)j++;let A=W[j-1],B=W[j],w=(hour-A[0])/(B[0]-A[0]);
    const cg=(.12+1.05*day)*(1-.2*X_.r),CL=[0,'cloud',cool?cg*1.1:cg,nt>.5?'#a9b6d8':'#eef2f4'];if(cool&&day>.9)w=Math.min(w,.5);
    const PH=PANO,az=Math.atan2(this.dir.z,this.dir.x)/6.2831853+.5,put=(X,s,m,r)=>{s.value=this.P[X[1]];m.value.set(X[3]).multiplyScalar(X[2]);r.value=PH[X[1]][0]-az};put(A,u.sA,u.mA,u.ra);put(B,u.sB,u.mB,u.rb);put(CL,u.sC,u.mC,u.rc);u.f.value=w;u.fc.value=rain;u.st.value=Math.max(0,nt-.55)/.45*(1-rain)*(1-X_.f);
    const avg=k=>{const o=new THREE.Color(0,0,0);for(const[X,m,q]of[[A,u.mA,(1-w)*(1-rain)],[B,u.mB,w*(1-rain)],[CL,u.mC,rain]]){const c=PH[X[1]][k];o.r+=c[0]*m.value.r*q;o.g+=c[1]*m.value.g*q;o.b+=c[2]*m.value.b*q}return o},H=avg(1),Tp=avg(2);if(nt>.3)H.lerp(new THREE.Color('#5a4636').multiplyScalar(.5),nt*.45);if(nt<.5){const l_=H.r*.3+H.g*.55+H.b*.15;H.lerp(new THREE.Color(l_*1.13,l_*1.0,l_*.83),(.62-.42*low)*(1-rain))}u.hor.value.copy(H);I*=1-.66*rain;if(nt>.95)this.dir.set(.55,.78,.34).normalize();u.md.value.copy(this.dir);
    const nz=c=>{const m=Math.max(c.r,c.g,c.b,.001);return c.clone().multiplyScalar(.9/m)};
    this.sun.color.copy(nt>.95?new THREE.Color('#8fa8ff'):sc.lerp(new THREE.Color('#fff'),.3));this.sun.intensity=nt>.95?.75*(1-.7*rain):I*(1.5+low*1.1);this.hemi.color.copy(nz(Tp)).lerp(nz(H),.5).lerp(new THREE.Color('#aab4cc'),nt*.5);this.hemi.groundColor.set(nt>.5?'#6b5f56':'#948d82').multiplyScalar(.9);this.hemi.intensity=(this.q.tier?.46:1.9)+nt*(this.q.tier?1.5:1)+.6*rain+.9*low;
    this.scene.fog.color.copy(H);this.scene.fog.near=this.q.view*.12*(1-.95*X_.f);this.scene.fog.far=this.q.view*Math.max(.34,1-.24*rain*Math.min(1,X_.r*1.4)-.62*X_.f);
    if(this.sk){this.su.f.value.copy(this.scene.fog.color);this.su.c.value.copy(Tp).lerp(H,.4).multiplyScalar(.5);this.su.n.value=nt*(.8-.4*rain)*(1-.8*X_.f)}
    this.gm.color.copy(this.hemi.groundColor);if(this.q.tier){this.mat.toneMapped=false;const tm=this.r.toneMapping;this.r.toneMapping=THREE.NoToneMapping;this.rt?.dispose();this.rt=this.pm.fromScene(this.es,0,.1,50);this.r.toneMapping=tm;this.mat.toneMapped=true;this.scene.environment=this.rt.texture;this.scene.environmentIntensity=nt>.5?.9:.75}
  }
  follow(p,cam,dt){this.mesh.position.copy(cam.position);this.mesh.scale.setScalar(50);if(this.sk){this.sk.position.copy(cam.position);this.sk.scale.setScalar(48)}const s=this.sun,S=this.q.shadow?2*this.sun.shadow.camera.right/this.q.shadow*4:1;const x=Math.round(p.x/S)*S,z=Math.round(p.z/S)*S;s.target.position.set(x,p.y,z);s.position.set(x,p.y,z).addScaledVector(this.dir,120)}
}
