// Opening film: 24 seconds in the real game world, cut to the beat of audio/intro.mp3, then the title.
import {view} from './view.js';
import * as THREE from 'three';
import {Game} from './game.js';
import {lang} from './lang.js';
const V3=THREE.Vector3;
const CAPS=[[.5,4.3,'n1','Alas-sais ng umaga. Gising na ang kalsada.','Six in the morning. The road is already awake.'],[4.8,7.9,'n2','Isang lumang jeep. Isang pamilyang umaasa.','One old jeep. One family counting on it.'],[9,12.2,'n3','Bawat barya, may kuwento.','Every coin has a story.'],[16.1,20,'n4','May malas. May suwerte. At laging may trapik.','Bad luck. Good luck. And always traffic.'],[20.6,23.8,'n5','Handa ka na ba? Tara, pasada na!','Are you ready? Come on, let us drive!']];
// [start, minute of day, rain, position on route (0-1), speed, camera(k 0..1)] ; camera offsets are in jeep space, -z is forward
const SHOTS=[
 [0,352,0,.3,0,k=>[[-2.1+k*.5,.5,-3.6+k*.3],[0,.75,-1.2],38]],
 [4,368,0,.3,3,k=>[[.5-k*1.1,1.15,-6.4+k*1.5],[0,1.35,0],40]],
 [8,430,0,.34,11,k=>[[-6.2,1.7,-2+k*3.4],[0,1.3,.2],46]],
 [12,470,0,.4,11,k=>[[.12,2.05,-.6],[-.05,1.42,4],72]],
 [14,520,0,.44,13,k=>[[3.6,.75,-5.6+k*1.2],[-.4,1.35,2],52]],
 [16,1160,1,.5,8,k=>[[-3.4+k*1.6,1.0,-6.6],[0,1.5,0],48]],
 [18,1170,1,.53,9,k=>[[2.4,3.3,7.5],[0,1.3,-4],54]],
 [20,1055,0,.6,14,k=>[[-1.7,.45,-1.4],[-.9,.45,-3.4],64]],
 [21,1058,0,.62,14,k=>[[-.44,1.95,-.1],[-.44,1.7,-9],72]],
 [22,1062,0,.64,15,k=>[[0,2.1,7.2],[0,1.5,-6],58]],
 [23,1066,0,.66,15,k=>[[1.2,.55,-6.2+k*2.4],[0,1.3,0],44]],
 [24,1072,0,.7,9,k=>{const a=2.55+k*.55;return[[Math.sin(a)*(9+k*4),3.1+k*5,Math.cos(a)*(9+k*4)],[0,1.7,0],50]}]];
export class Film{
  constructor(app,replay){this.app=app;this.replay=replay}
  async start(){const A=this.app,g=this.g=new Game(A);await g.start('cubao','umaga',{v:0});A.setSignFor?.(g.jeep);g.jeep.front.f(['QUIAPO','CUBAO · E.ROD · ESPAÑA']);g.fillRiders(8);g.camFn=(c,dt)=>this.cam(c,dt);this.t=0;this.i=-1;this.cap=-1;await A.bloom(g.scene);
    // vibrate through every look once so nothing hitches on a cut
    this.cut(0);A.renderer.compile(g.scene,A.camera);
    const u=this.el=document.createElement('div');u.className='film';u.setAttribute('data-nt','');u.innerHTML=`<button class="b skip" data-a="skipfilm">${lang()==='en'?'Skip':'Laktawan'}</button>`;A.ui.el.innerHTML='';A.ui.el.append(u);A.ui.mode='film';A.ui.loadOff();
    fetch('audio/intro.json').then(r=>r.json()).then(async j=>{for(const k in j)A.snd.v[k]=await A.snd.dec(j[k])}).catch(()=>{})}
  cut(i){this.i=i;const[,m,r,f,v]=SHOTS[i],g=this.g;g.min=m;g.wx.force(r?'ulan':'araw');g.demo.v=v;g.v=v*.95;this.app.snd.wet(r);g.warp(g.path.len*f);g.applySky(true);g.pools();if(r)g.zap()}
  cam(c){this.g.jeep.driver.visible=this.i!==8;const S=SHOTS[this.i],n=SHOTS[this.i+1]?.[0]??44,k=Math.min(1,(this.t-S[0])/(n-S[0])),[p,l,fov]=S[5](k),R=this.g.jeep.root,q=new THREE.Euler(0,this.g.yaw,0),P=new V3(...p).applyEuler(q).add(R.position),L=new V3(...l).applyEuler(q).add(R.position);const e=view.w<view.h?1.38:1;P.y=Math.max(P.y,this.g.w.h(P.x,P.z)+.3);c.position.copy(P);const sh=S[4]*.0009;c.position.y+=Math.sin(this.t*37)*sh;c.lookAt(L);if(Math.abs(c.fov-fov*e)>.05){c.fov=Math.min(92,fov*e);c.updateProjectionMatrix()}}
  update(dt){const A=this.app,g=this.g;this.t+=dt;const t=this.t;
    let i=0;while(i<SHOTS.length-1&&t>=SHOTS[i+1][0])i++;if(i>this.i){this.cut(i);if(i>6||i===2||i===5)this.flash();if(i===1)A.snd.sample('start',.9)}g.update(dt);
    if(t>.2&&!this.r0){this.r0=1;A.snd.sample('rooster',.8)}
    const c=CAPS.findIndex(q=>t>=q[0]&&t<q[1]);if(c!==this.cap&&!this.done){this.cap=c;this.el.querySelector('.cap')?.remove();if(c>=0){const q=CAPS[c],d=document.createElement('div');d.className='cap';const en=lang()==='en';d.innerHTML=en?q[4]:`${q[3]}`;this.el.append(d);A.snd.say(q[2],'o',1.2)}}
    if(t>=24&&!this.done){this.done=1;this.title()}}
  flash(){const f=document.createElement('div');f.className='flash';this.el.append(f);setTimeout(()=>f.remove(),600)}
  title(){const A=this.app,en=lang()==='en';this.flash();A.snd.fx('door');setTimeout(()=>A.snd.horn('musical'),700);this.el.classList.add('end');this.el.querySelector('.cap')?.remove();this.el.querySelector('.skip')?.remove();const d=document.createElement('div');d.innerHTML=`<div class="ttl"><h1 class="logo">Dyip</h1><p class="sub">${en?'Real routes. Real roads. Your jeepney.':'Totoong ruta. Totoong kalsada. Sarili mong jeep.'}</p></div><div class="cta"><button class="b pri xl tap" data-a="skipfilm">${en?'Start driving':'Simulan na!'}</button></div>`;this.el.append(...d.children)}
  stop(){if(!this.g)return;this.g.dispose();this.g=null;this.app.film=null;this.app.snd.wet(0);}
}
