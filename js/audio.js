// WebAudio: everything heard on the road is a real recording (see audio/CREDITS.txt), plus Tagalog voices and an optional radio
const LOOP=['eng','rum','skid','rain'];
export class Sound{
  constructor(){this.on=false;this.v={};this.s={};this.vol={music:.55,sfx:.8,voice:.9};this.track=null}
  async start(){if(this.on){this.c.resume?.();return}try{const C=window.AudioContext||window.webkitAudioContext,c=this.c=new C();this.on=true;const cp=c.createDynamicsCompressor();cp.threshold.value=-16;cp.ratio.value=5;cp.connect(c.destination);this.m={};for(const k of['sfx','voice','music']){const g=c.createGain();g.gain.value=this.vol[k];g.connect(cp);this.m[k]=g}
      // soft tyre-and-wind noise under the engine
      const n=c.createBuffer(1,c.sampleRate*2,c.sampleRate),d=n.getChannelData(0);let b=0;for(let i=0;i<d.length;i++){b=(b+.02*(Math.random()*2-1))/1.02;d[i]=b*3}const s=c.createBufferSource(),f=c.createBiquadFilter(),g=c.createGain();s.buffer=n;s.loop=true;f.type='lowpass';f.frequency.value=520;g.gain.value=0;s.connect(f).connect(g).connect(this.m.sfx);s.start();this.road=g;
      this.L={};this.el=new Audio();this.el.loop=true;this.el.volume=this.vol.music;this.samples()}catch(e){this.on=false}}
  set(k,v){this.vol[k]=v;if(!this.on)return;this.m[k].gain.value=v;if(k==='music')this.el.volume=v}
  dec(b){return this.c.decodeAudioData(Uint8Array.from(atob(b),c=>c.charCodeAt(0)).buffer)}
  async voices(j){if(!this.on||this.vl)return;this.vl=1;for(const k in j)try{this.v[k]=await this.dec(j[k])}catch{}}
  say(k,t='m',vol=1){if(!this.on)return;const b=this.v[k+'_'+t]||this.v[k+'_m'];if(!b)return;const s=this.c.createBufferSource(),g=this.c.createGain();s.buffer=b;s.playbackRate.value=.96+Math.random()*.09;g.gain.value=vol;s.connect(g).connect(this.m.voice);s.start();this.el.volume=this.vol.music*.35;clearTimeout(this.dt);this.dt=setTimeout(()=>this.el.volume=this.vol.music,b.duration*1000+200)}
  async samples(){if(this.sl)return;this.sl=1;try{const j=await fetch('audio/sfx.json').then(r=>r.json());for(const k of[...LOOP,...Object.keys(j).filter(k=>!LOOP.includes(k))])try{this.s[k]=await this.dec(j[k])}catch{}
      for(const k of LOOP)if(this.s[k]){const s=this.c.createBufferSource(),g=this.c.createGain(),f=this.c.createBiquadFilter();s.buffer=this.s[k];s.loop=true;f.type='lowpass';f.frequency.value=k==='eng'?2200:9000;g.gain.value=0;s.connect(f).connect(g).connect(this.m.sfx);s.start(0,Math.random()*s.buffer.duration);this.L[k]={s,g:g.gain,f:f.frequency}}
      if(this.wt)this.wet(this.wt);if(this.am0)this.amb(this.am0)}catch{}}
  sample(k,vol=1,rate=1,pan=0,o={}){const b=this.on&&this.s[k];if(!b)return false;const c=this.c,t=c.currentTime+(o.at||0),s=c.createBufferSource(),g=c.createGain();s.buffer=b;s.playbackRate.value=rate;g.gain.value=vol;let e=s.connect(g);if(pan&&c.createStereoPanner){const p=c.createStereoPanner();p.pan.value=Math.max(-1,Math.min(1,pan));e=e.connect(p)}e.connect(this.m.sfx);if(o.d){g.gain.setValueAtTime(vol,t);g.gain.linearRampToValueAtTime(0,t+o.d);s.start(t,o.off||0,o.d*rate)}else s.start(t);return true}
  amb(k){this.am0=k;if(!this.on||this.am===k)return;const b=k&&this.s[k];if(k&&!b)return;const t=this.c.currentTime;if(this.an){this.an.g.gain.setTargetAtTime(0,t,1.2);this.an.s.stop(t+6);this.an=null}this.am=k;if(!b)return;const s=this.c.createBufferSource(),g=this.c.createGain();s.buffer=b;s.loop=true;g.gain.value=0;g.gain.setTargetAtTime(k==='night'?.3:.34,t,1.5);s.connect(g).connect(this.m.sfx);s.start(0,Math.random()*b.duration);this.an={s,g}}
  music(id){if(!this.on){this.want=id;return}if(this.track===id){if(id&&this.el.paused)this.el.play().catch(()=>{});return}this.track=id;if(!id){this.el.pause();return}this.el.src='audio/'+id+'.mp3';this.el.volume=this.vol.music;this.el.play().catch(()=>{})}
  // the diesel: a clatter layer and an exhaust layer, pitched and opened up by revs and throttle
  engine(v,gas,on=true,rp){if(!this.on)return;const t=this.c.currentTime,L=this.L,T=(p,x,k)=>p.setTargetAtTime(x,t,k);if(!on){for(const k of['eng','rum','skid'])if(L[k])T(L[k].g,0,.15);T(this.road.gain,0,.2);return}
    const r=rp??(v<.4?.16+gas*.35:.5);if(L.eng){T(L.eng.s.playbackRate,.86+r*.85,.07);T(L.eng.g,.2+gas*.14+r*.06,.09);T(L.eng.f,1300+r*2600+gas*2200,.1);T(L.rum.s.playbackRate,.72+r*1.25,.07);T(L.rum.g,.13+gas*.2+r*.1,.09)}T(this.road.gain,Math.min(.34,v*.017),.12)}
  skid(a){if(this.L?.skid)this.L.skid.g.setTargetAtTime(a*1.6,this.c.currentTime,a?.05:.12)}
  wet(a){this.wt=a;if(this.L?.rain)this.L.rain.g.setTargetAtTime(a*.42,this.c.currentTime,.6)}
  splash(){this.sample('rain',.7,1.25,0,{d:.55,off:Math.random()*4})}
  fx(k){const S=(...a)=>this.sample(...a),r=.96+Math.random()*.08;switch(k){case'shift':S('gear',.35,r);break;case'boost':S('rev',.6);break;case'air':S('air',.4,r);break;case'coin':S('coin',.7,r);break;case'good':S('coins',.6);break;case'lucky':S('cheer',.55);S('coins',.5,1,0,{at:.25});break;case'bad':S('thud',.8,.8);break;case'crash':S('crash',.85,r);break;case'bump':S('bump',.7,r);break;case'step':S('step',.45,r);break;case'door':S('door',.5,r);break;case'click':case'step2':S('click',.35,k==='step2'?1.25:1);break;case'para':S('knock',.75,r);break;case'buy':S('register',.6);break;case'eat':S('munch',.8);break;case'fry':S('fry',.5);break;case'whistle':S('whistle',.35);break}}
  horn(k='beep'){this.sample({musical:'musical',air:'airhorn',budots:'budots'}[k]||'beep',.6)}
  // other drivers: their horn when stuck behind you, and the rush of air when you go by
  honk(k,D=20,pan=0){this.sample(/moto|tricycle/.test(k)?'h2':/bus|truck/.test(k)?'h3':'h1',.5/(1+D*.06),.94+Math.random()*.12,pan)}
  pass(k,lt=3,pan=0){this.sample(/motobox/.test(k)?'moto2':/moto|tricycle/.test(k)?'moto':/bus|truck|jeep/.test(k)?'truck':'car',.45/(1+lt*.12),.94+Math.random()*.14,pan)}
}
