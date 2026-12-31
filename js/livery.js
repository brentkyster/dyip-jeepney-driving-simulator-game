// Jeepney folk art, painted at runtime: flames, Mayon sunset, eight-ray sun, pinstripes. One atlas wraps the whole body.
import * as THREE from 'three';
const Z0=-3.2,ZL=6.9,YB=.4,YH=1.15,XH=1.1; // body extents in metres
const TAU=Math.PI*2,mix=(a,b,t)=>'#'+new THREE.Color(a).lerp(new THREE.Color(b),t).getHexString();
export const star=(g,x,y,r,rot=0,k=.42,n=5)=>{g.beginPath();for(let i=0;i<n*2;i++){const a=rot-Math.PI/2+i*Math.PI/n,q=i%2?r*k:r;g[i?'lineTo':'moveTo'](x+Math.cos(a)*q,y+Math.sin(a)*q)}g.closePath()};
// lettering in the jeepney way: block shadow, dark outline, gradient face, hot highlight
export function letter(g,t,x,y,w,h,{b='#e9e1cd',sh='rgba(10,8,6,.6)',tilt=0}={}){let s=h;do{g.font=`700 ${s}px "Barlow Condensed", "Arial Narrow", sans-serif`;s-=2}while(g.measureText(t).width>w&&s>10);g.save();g.translate(x,y);g.rotate(tilt);g.textAlign='center';g.textBaseline='middle';g.fillStyle=sh;g.fillText(t,s*.035,s*.035);g.fillStyle=b;g.fillText(t,0,0);g.restore();return s}
export function paintAtlas(o,W=2048){ // rows: side | roof+hood | back, front
  const m=W/ZL,hs=Math.round(YH*m),hr=Math.round(XH*2*m),c=document.createElement('canvas');c.width=W;c.height=hs*2+hr;const g=c.getContext('2d'),P=o.paint,T=o.trim,Hs={};new THREE.Color(P).getHSL(Hs);const lite=Hs.l>.55,D=mix(P,'#0c0907',.38),Lt=mix(P,'#ffffff',lite?.3:.12),deep=mix(P,'#0c0907',lite?.62:.5),X=z=>(z-Z0)*m,Y=y=>(YB+YH-y)*m;
  const base=(y,h)=>{const l=g.createLinearGradient(0,y,0,y+h);l.addColorStop(0,Lt);l.addColorStop(.45,P);l.addColorStop(1,D);g.fillStyle=l;g.fillRect(0,y,W,h)},line=(f,k,w)=>{g.lineCap='round';g.strokeStyle=k;g.lineWidth=m*w;g.beginPath();f();g.stroke()};
  // ---- sides: one deep sweep along the sill, edged with hand-pulled pinstripes
  g.save();g.beginPath();g.rect(0,0,W,hs);g.clip();base(0,hs);
  const sweep=(d)=>{g.moveTo(X(-3.3),Y(.96+d));g.bezierCurveTo(X(-1.9),Y(1.0+d),X(-.9),Y(.98+d),X(-.2),Y(.8+d));g.bezierCurveTo(X(.2),Y(.7+d),X(.7),Y(.72+d),X(1.2),Y(.72+d));g.lineTo(X(3.8),Y(.76+d))};
  g.fillStyle=deep;g.beginPath();sweep(0);g.lineTo(X(3.8),Y(.3));g.lineTo(X(-3.3),Y(.3));g.closePath();g.fill();line(()=>sweep(0),T,.028);line(()=>sweep(.055),T,.009);line(()=>sweep(.08),mix(T,'#ffffff',.5),.005);
  line(()=>{g.moveTo(X(-3.2),Y(1.4));g.lineTo(X(3.7),Y(1.4))},T,.012);line(()=>{g.moveTo(X(-3.2),Y(1.37));g.lineTo(X(3.7),Y(1.37))},mix(T,'#ffffff',.5),.004);
  for(const z of[.9,3.05]){const y=1.13;line(()=>{for(const s of[-1,1])for(const u of[-1,1]){g.moveTo(X(z),Y(y));g.bezierCurveTo(X(z+s*.1),Y(y+u*.1),X(z+s*.26),Y(y+u*.1),X(z+s*.3),Y(y+u*.02))}},T,.009)}
  {const x=X(1.98),y=Y(1.13);g.fillStyle=T;for(let i=0;i<16;i++){const a=i/16*TAU,q=i%2?m*.045:m*.13;g.beginPath();g.moveTo(x+Math.cos(a-.12)*m*.03,y+Math.sin(a-.12)*m*.03);g.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q);g.lineTo(x+Math.cos(a+.12)*m*.03,y+Math.sin(a+.12)*m*.03);g.fill()}line(()=>{g.moveTo(X(1.35),y);g.lineTo(X(1.8),y);g.moveTo(X(2.16),y);g.lineTo(X(2.6),y)},T,.009)}g.restore();
  // ---- roof and bonnet (canvas y runs from +x to -x): sun-faded enamel over ribbed sheet
  const ry=hs,cy=ry+hr/2;g.save();g.beginPath();g.rect(0,ry,W,hr);g.clip();{const l=g.createLinearGradient(0,ry,0,ry+hr);l.addColorStop(0,D);l.addColorStop(.18,P);l.addColorStop(.5,Lt);l.addColorStop(.82,P);l.addColorStop(1,D);g.fillStyle=l;g.fillRect(0,ry,W,hr)}
  g.fillStyle='rgba(214,204,186,.16)';g.fillRect(X(-1.7),ry,W,hr);for(let i=0;i<9;i++){const y=ry+hr*(.12+i*.095);g.fillStyle='rgba(0,0,0,.28)';g.fillRect(X(-1.6),y,W,m*.018);g.fillStyle='rgba(255,255,255,.16)';g.fillRect(X(-1.6),y-m*.018,W,m*.016)}
  for(let i=0;i<60;i++){const x=X(-1.6+Math.random()*5.2),y=ry+Math.random()*hr,q=m*(.05+Math.random()*.3),l=g.createRadialGradient(x,y,0,x,y,q);l.addColorStop(0,`rgba(${i%3?'60,46,34':'225,216,198'},.13)`);l.addColorStop(1,'rgba(60,46,34,0)');g.fillStyle=l;g.fillRect(x-q,y-q,2*q,2*q)}
  g.fillStyle=deep;g.fillRect(X(2.55),ry,W,hr);g.fillStyle=T;g.fillRect(X(2.55),ry,m*.03,hr);g.fillRect(X(2.61),ry,m*.008,hr);g.save();g.translate(X(3.02),cy);g.rotate(-Math.PI/2);letter(g,o.name.toUpperCase(),0,0,m*1.6,m*.4,{b:mix(T,'#ffffff',.25)});g.restore();
  for(const s of[-1,1]){line(()=>{g.moveTo(X(-3.0),cy+s*m*.5);g.lineTo(X(-1.75),cy+s*m*.72)},T,.016);line(()=>{g.moveTo(X(-3.0),cy+s*m*.45);g.lineTo(X(-1.75),cy+s*m*.67)},T,.006)}g.restore();
  // ---- back and front
  const by=hs+hr;base(by,hs);g.fillStyle=deep;g.fillRect(0,by+Y(.76),W,hs);g.fillStyle=T;g.fillRect(0,by+Y(.76),W,m*.026);g.fillRect(0,by+Y(.83),W,m*.008);
  // airbrush speckle and road dust
  g.globalAlpha=.05;for(let i=0;i<W*1.5;i++){g.fillStyle=i%3?'#fff':'#000';g.fillRect(Math.random()*W,Math.random()*c.height,2,2)}g.globalAlpha=1;for(const[y,h]of[[Y(.72),m*.33]]){const l=g.createLinearGradient(0,y,0,y+h);l.addColorStop(0,'rgba(70,50,35,0)');l.addColorStop(1,'rgba(70,50,35,.5)');g.fillStyle=l;g.fillRect(0,y,W,h)}
  return c}
export function wrapUV(geo){ // choose the atlas row per triangle from its facing
  const g=geo.index?geo.toNonIndexed():geo.clone(),p=g.attributes.position,n=p.count,uv=new Float32Array(n*2),m=1/ZL,hs=YH*m,hr=XH*2*m,H=hs*2+hr,A=new THREE.Vector3(),B=new THREE.Vector3(),C=new THREE.Vector3();
  for(let i=0;i<n;i+=3){A.fromBufferAttribute(p,i);B.fromBufferAttribute(p,i+1).sub(A);C.fromBufferAttribute(p,i+2).sub(A);B.cross(C).normalize();const ax=Math.abs(B.x),ay=Math.abs(B.y),az=Math.abs(B.z);for(let k=i;k<i+3;k++){const x=p.getX(k),y=p.getY(k),z=p.getZ(k);let u,v;if(ay>ax*.85&&ay>az*.7){u=(z-Z0)*m;v=hs+(XH-x)*m}else if(ax>=az){u=(z-Z0)*m;v=(YB+YH-y)*m}else{u=(x+XH)*m+(z<0?hr*1.05:0);v=hs+hr+(YB+YH-y)*m}uv[2*k]=u;uv[2*k+1]=1-Math.min(H,Math.max(0,v))/H}}
  g.setAttribute('uv',new THREE.BufferAttribute(uv,2));return g}
// chrome needs something worth reflecting: a painted studio sky, one for day and one for neon nights
export function chromeEnvs(r){const pm=new THREE.PMREMGenerator(r),mk=night=>{const c=document.createElement('canvas');c.width=1024;c.height=512;const g=c.getContext('2d'),l=g.createLinearGradient(0,0,0,512);for(const[t,k]of night?[[0,'#04060f'],[.3,'#0d1118'],[.46,'#2a2420'],[.497,'#c08a58'],[.503,'#1a0d10'],[.6,'#0c0809'],[1,'#030203']]:[[0,'#3f6f9e'],[.26,'#8aaecb'],[.42,'#dfe9ef'],[.495,'#ffffff'],[.503,'#3c2e26'],[.58,'#6b5a4c'],[.8,'#8d7f70'],[1,'#5a5048']])l.addColorStop(t,k);g.fillStyle=l;g.fillRect(0,0,1024,512);
    const bl=(x,y,w,h,k,b)=>{g.filter=`blur(${b}px)`;g.fillStyle=k;g.fillRect(x,y,w,h);g.filter='none'};if(night){for(const[x,y,w,h,k]of[[60,170,90,56,'#ffdcae'],[210,190,60,50,'#e6eef2'],[330,160,110,70,'#ffc684'],[500,196,70,40,'#d8543c'],[640,165,100,60,'#f0ead8'],[800,186,90,46,'#ffdcae'],[930,170,70,60,'#ffd296']])bl(x,y,w,h,k,5);for(let i=0;i<9;i++)bl(i*115+20,60,12,60,'#ffe9c0',4)}else{bl(120,60,190,46,'#fff',12);bl(560,40,240,60,'#fff',14);for(let i=0;i<14;i++)bl(i*75,232-(i*37)%34,60,30+(i*37)%34,'#46505a',2)}
    const t=new THREE.CanvasTexture(c);t.mapping=THREE.EquirectangularReflectionMapping;t.colorSpace=THREE.SRGBColorSpace;const e=pm.fromEquirectangular(t).texture;t.dispose();return e};const E=[mk(false),mk(true)];pm.dispose();return E}
