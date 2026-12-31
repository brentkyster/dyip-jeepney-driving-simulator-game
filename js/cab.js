// Main menu: you are already in the driver's seat. Two path-traced layers (street, cabin) with real rain between them.
import {view} from './view.js';
const A={wide:[1920,1080,{key:[.4142,.856],radio:[.5575,.813],coins:[.54,.6597],routes:[.7138,.5737],mirror:[.5188,.168]}],tall:[1080,1920,{key:[.26,.795],radio:[.63,.776],coins:[.424,.648],routes:[.865,.592],mirror:[.527,.26]}]};
// hit area (share of plate width), label offset below the middle (share of that height), label tilt
const HB={key:[.075,.13,-.3,0],radio:[.125,.1,1.0,-3],coins:[.18,.07,1.0,-2],routes:[.2,.14,1.0,2],mirror:[.25,.11,1.02,1]},TB={key:[.14,.2,.78,0,.75],radio:[.3,.1,1.06,1],coins:[.46,.08,1.02,1],routes:[.27,.14,-.3,2],mirror:[.56,.14,1.02,0]};
export const shape=()=>view.w/view.h>1.02?'wide':'tall';
export function preload(){const s=shape();return Promise.all(['in','out'].map(k=>new Promise(r=>{const i=new Image();i.onload=i.onerror=r;i.src=`img/${s}_${k}.webp`})))}
export class Cab{
  constructor(root,labels){this.root=root;this.L=labels;this.t={x:0,y:0};this.p={x:0,y:0};this.build();this.ac=new AbortController();const o={signal:this.ac.signal,passive:true};
    addEventListener('resize',()=>{if(shape()!==this.s)this.build();else this.fit()},o);
    addEventListener('pointermove',e=>{if(e.pointerType==='mouse'){this.t.x=e.clientX/view.w*2-1;this.t.y=e.clientY/view.h*2-1}},o);
    addEventListener('deviceorientation',e=>{if(e.gamma==null)return;this.g0??=[e.beta,e.gamma];const c=v=>Math.max(-1,Math.min(1,v/16));const w=view.w>view.h;this.t.x=c(w?e.beta-this.g0[0]:e.gamma-this.g0[1]);this.t.y=c(w?-(e.gamma-this.g0[1]):e.beta-this.g0[0]);for(let i=0;i<2;i++)this.g0[i]+=([e.beta,e.gamma][i]-this.g0[i])*.01},o);
    this.calm=matchMedia('(prefers-reduced-motion:reduce)').matches;this.drops=Array.from({length:130},()=>[Math.random(),Math.random(),.5+Math.random()]);this.last=performance.now();this.loop=t=>{if(!this.root.isConnected){this.ac.abort();return}this.frame(Math.min(.05,(t-this.last)/1000));this.last=t;requestAnimationFrame(this.loop)};requestAnimationFrame(this.loop)}
  build(){const s=this.s=shape(),im=(k,c)=>`<img class="${c}" src="img/${s}_${k}.webp" alt="" draggable="false">`,B=s==='wide'?HB:TB,P=A[s][2];
    this.root.innerHTML=`<div class="plate"><div class="far">${im('out','')}${im('out1','on')}<canvas></canvas></div><div class="near">${im('in','')}${im('in1','on')}</div>${Object.entries(this.L).map(([k,[act,t,aria]])=>`<div class="hot" data-k="${k}" style="left:${P[k][0]*100}%;top:${P[k][1]*100}%"><button class="${k}" data-a="${act}" ${aria?`aria-label="${aria}"`:''}><span class="tape" style="--r:${B[k][3]}deg;left:${(B[k][4]||.5)*100}%">${t}</span></button></div>`).join('')}</div>`;
    this.plate=this.root.firstChild;this.far=this.root.querySelector('.far');this.near=this.root.querySelector('.near');this.cv=this.root.querySelector('canvas');this.fit()}
  fit(){const[w,h,P]=A[this.s],W=view.w,H=view.h,k=Math.max(W/w,H/h)*1.035;this.k=k;this.w=w*k;this.h=h*k;const B=this.s==='wide'?HB:TB;let a=1,b=0,c=1,d=0;for(const q in P){a=Math.min(a,P[q][0]-B[q][0]/2);b=Math.max(b,Math.min(.965,P[q][0]+B[q][0]/2));c=Math.min(c,P[q][1]-.05);d=Math.max(d,P[q][1]+.1)}
    const lim=(v,s,V)=>Math.min(-s*.017,Math.max(V-s+s*.017,v));this.ox=lim(W/2-(a+b)/2*this.w,this.w,W);this.oy=this.s==='wide'?lim(Math.min(H/2-(c+d)/2*this.h,H-.925*this.h),this.h,H):lim(-1e9,this.h,H);
    Object.assign(this.plate.style,{width:this.w+'px',height:this.h+'px'});this.plate.style.setProperty('--fs',Math.max(14,Math.min(26,this.w*(this.s==='wide'?.0105:.032)))+'px');
    for(const e of this.plate.querySelectorAll('.hot')){const b=B[e.dataset.k];e.style.setProperty('--w',Math.max(48,b[0]*this.w)+'px');e.style.setProperty('--h',Math.max(48,b[1]*(this.s==='wide'?this.w*.5625:this.w))+'px');e.style.setProperty('--ty',b[2]*100+'%')}
    const q=Math.min(1,900/this.w);this.cv.width=this.w*q|0;this.cv.height=this.h*q|0}
  frame(dt){const p=this.p,t=this.t,f=this.calm?0:1;p.x+=(t.x-p.x)*Math.min(1,dt*4);p.y+=(t.y-p.y)*Math.min(1,dt*4);const m=this.w*.011*f;this.plate.style.transform=`translate3d(${this.ox-p.x*m}px,${this.oy-p.y*m*.7}px,0)`;this.far.style.transform=`translate3d(${p.x*m*1.7}px,${p.y*m}px,0) scale(1.08)`;
    if(!f)return;const g=this.cv.getContext('2d'),W=this.cv.width,H=this.cv.height;g.clearRect(0,0,W,H);g.strokeStyle='rgba(205,215,225,.2)';g.lineWidth=1;g.beginPath();for(const d of this.drops){d[1]+=dt*(1.5+d[2]);if(d[1]>1){d[1]=-.05;d[0]=Math.random()}const l=H*.024*d[2];g.moveTo(d[0]*W,d[1]*H*.75);g.lineTo(d[0]*W-l*.09,d[1]*H*.75+l)}g.stroke()}
  ignite(){this.root.classList.add('lit');return new Promise(r=>setTimeout(r,this.calm?300:1700))}
}
