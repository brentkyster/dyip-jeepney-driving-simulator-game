// The sky over the route. Weather changes by itself through a shift and eases from one state to the next.
import * as THREE from 'three';
// c cloud, r rain, f fog, w wind
export const WX={
  araw:{n:'Maaraw',c:.05,r:0,f:0,w:.1,i:'sun'},
  ulap:{n:'Maulap',c:.75,r:0,f:.06,w:.25,i:'cloud'},
  ambon:{n:'Ambon',c:.88,r:.34,f:.14,w:.2,i:'rain'},
  ulan:{n:'Malakas na ulan',c:1,r:.72,f:.28,w:.45,i:'rain'},
  bagyo:{n:'Bagyo',c:1,r:1,f:.45,w:1,i:'storm'},
  hamog:{n:'Hamog',c:.62,r:0,f:1,w:0,i:'fog'}
};
const SAY={araw:['Umaaraw na.',''],ulap:['Kumukulimlim.',''],ambon:['Umaambon. Dumudulas ang daan.',''],ulan:['Malakas ang ulan! Mahaba ang preno.','bad'],bagyo:['Bagyo! Dahan-dahan, halos walang makita.','bad'],hamog:['Mahamog. Dahan-dahan lang.','']};
const NEXT={araw:{ulap:3,hamog:1},ulap:{araw:3,ambon:2.4,ulan:1.6},ambon:{ulap:2,ulan:2,araw:1},ulan:{ambon:2.4,bagyo:1,ulap:1},bagyo:{ulan:3,ambon:1},hamog:{araw:2,ulap:2}};
const pick=o=>{const L=Object.entries(o).filter(e=>e[1]>0);let t=Math.random()*L.reduce((a,e)=>a+e[1],0);for(const[k,w]of L)if((t-=w)<=0)return k;return L[0][0]};
export class Weather{
  constructor(hour,cool,lock){this.cool=cool;this.lock=WX[lock]?lock:null;this.k=this.lock||pick(this.odds({araw:5,ulap:3,ambon:1,ulan:.8,hamog:.5},hour));Object.assign(this,{c:0,r:0,f:0,w:0,soak:0});this.snap();this.t=70+Math.random()*60}
  // afternoons bring the rain, early mornings the fog, and Baguio gets more of both
  odds(o,h){const aft=h>13&&h<20,early=h<7.5||h>23,noon=h>9&&h<14;return Object.fromEntries(Object.entries(o).map(([k,w])=>[k,w*(/ambon|ulan|bagyo/.test(k)?(aft?1.9:.7)*(this.cool?1.3:1):k==='hamog'?(early?2:noon?0:this.cool?.8:0)*(this.cool?4:.5):k==='araw'?(noon?1.6:1)*(this.cool?.6:1):1)]))}
  snap(){const T=WX[this.k];this.c=T.c;this.r=T.r;this.f=T.f;this.w=T.w;this.wet=T.r>0?1:0}
  force(k){this.k=k;this.snap()}
  get rainy(){return this.r>.2}
  // returns the new state's message when the weather turns
  tick(dt,hour){let say=null;if(!this.lock&&(this.t-=dt)<0){this.k=pick(this.odds(NEXT[this.k],hour));this.t=(this.k==='bagyo'?50:75)+Math.random()*70;say=SAY[this.k]}
    const T=WX[this.k],go=(k,v,s)=>{const d=v-this[k];this[k]+=Math.sign(d)*Math.min(Math.abs(d),dt*s)};go('c',T.c,.07);go('r',this.c>.7||T.r<this.r?T.r:0,.06);go('f',T.f,.05);go('w',T.w,.05);go('wet',this.r>.05?Math.min(1,.55+this.r):0,this.r>.05?.06:.012);
    this.soak=Math.max(0,this.soak+(this.r>.6?dt:-dt*.3));return say}
}
export const hourOf=m=>(m/60)%24;
export const PERIOD=h=>h<4?'Hatinggabi':h<6?'Madaling-araw':h<12?'Umaga':h<18?'Hapon':h<23.5?'Gabi':'Hatinggabi';
export const clockText=m=>{const t=Math.floor(m%1440),H=Math.floor(t/60);return`${(H%12)||12}:${String(t%60).padStart(2,'0')} ${H<12?'AM':'PM'}`};
// umbrellas over whoever is standing in the rain: one draw call for all of them
const UC=['#3a4048','#a3372d','#3d6187','#5f7d55','#c79a4e','#7a5a78','#d8cfbe'];
export class Umbrellas{
  constructor(scene,mat){const V=[],C=[],N=8,put=(a,b)=>{V.push(...a);C.push(b,b,b)},r=.56;for(let i=0;i<N;i++){const p=(a,k,y)=>[Math.cos(a)*r*k,y,Math.sin(a)*r*k],a=i/N*6.2832,b=(i+1)/N*6.2832,s=i%2?1:.86;const t=[0,2.24,0],m1=p(a,.62,2.16),m2=p(b,.62,2.16),e1=p(a,1,2.0),e2=p(b,1,2.0);for(const q of[t,m2,m1])put(q,s);for(const q of[m1,m2,e2,m1,e2,e1])put(q,s*.92)}
    for(const[dx,dz]of[[.012,0],[0,.012]]){const a=[-dx,1.12,-dz],b=[dx,1.12,dz],c=[dx,2.22,dz],d=[-dx,2.22,-dz];for(const q of[a,b,c,a,c,d])put(q,.35)}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(V,3));g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));g.computeVertexNormals();
    this.m=new THREE.InstancedMesh(g,new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide}),48);this.m.frustumCulled=false;this.m.count=0;this.m.castShadow=true;scene.add(this.m);this.M=new THREE.Matrix4();this.q=new THREE.Quaternion();this.e=new THREE.Euler();this.v=new THREE.Vector3();this.s=new THREE.Vector3(1,1,1);this.c=UC.map(c=>new THREE.Color(c));this.m.setColorAt(0,this.c[0])}
  draw(L,on,t,w){let n=0;if(on)for(const p of L){if(n>=48)break;const h=(p.id*7)%10;if(h>7)continue;const y=p.rotation.y,ox=Math.cos(y)*.17,oz=-Math.sin(y)*.17;this.e.set(Math.sin(t*1.7+p.id)*.04*(1+w*2),h,.1+w*.12);this.q.setFromEuler(this.e);this.v.set(p.position.x+ox,p.position.y,p.position.z+oz);this.M.compose(this.v,this.q,this.s);this.m.setMatrixAt(n,this.M);this.m.setColorAt(n,this.c[p.id%7]);n++}
    this.m.count=n;this.m.visible=n>0;if(n){this.m.instanceMatrix.needsUpdate=true;this.m.instanceColor.needsUpdate=true}}
}
