// Accounts + cloud saves on Supabase (plain REST, no SDK). Works offline-first: the local save is always written too.
import {SUPABASE_URL as U0,SUPABASE_ANON_KEY as K0} from './config.js';
const LS='pasada_session';
export class Cloud{
  constructor(cfg){this.url=(cfg?.url??U0).replace(/\/+$/,'');this.key=cfg?.key??K0;this.s=null;this.state='guest';this.onstate=()=>{};try{this.s=JSON.parse(localStorage.getItem(LS)||'null')}catch{}}
  get ready(){return!!(this.url&&this.key)}
  get user(){return this.s?.email||null}
  keep(j){this.s=j?{at:j.access_token,rt:j.refresh_token,exp:Date.now()+(j.expires_in||3600)*1000,id:j.user?.id||this.s?.id,email:j.user?.email||this.s?.email}:null;try{j?localStorage.setItem(LS,JSON.stringify(this.s)):localStorage.removeItem(LS)}catch{}}
  set(st){this.state=st;this.onstate(st)}
  async req(path,o={},auth=true){const h={apikey:this.key,'Content-Type':'application/json',...(o.headers||{})};if(auth&&this.s)h.Authorization='Bearer '+this.s.at;let r;try{r=await fetch(this.url+path,{...o,headers:h})}catch{throw Object.assign(new Error('Cannot reach the server. Check your internet.'),{net:1})}
    const t=await r.text();let j=null;try{j=t?JSON.parse(t):null}catch{}if(!r.ok){const m=j?.msg||j?.message||j?.error_description||'Server error '+r.status;throw Object.assign(new Error(m),{status:r.status})}return j}
  async fresh(){if(!this.s)throw new Error('Not logged in');if(this.s.exp-Date.now()>60000)return;this._r??=(async()=>{try{this.keep(await this.req('/auth/v1/token?grant_type=refresh_token',{method:'POST',body:JSON.stringify({refresh_token:this.s.rt})},false))}catch(e){if(!e.net)this.keep(null);throw e}finally{this._r=null}})();return this._r}
  async signup(email,password){const j=await this.req('/auth/v1/signup?redirect_to='+this.here,{method:'POST',body:JSON.stringify({email,password})},false);if(j.access_token){this.keep(j);return'in'}return'confirm'}
  async login(email,password){this.keep(await this.req('/auth/v1/token?grant_type=password',{method:'POST',body:JSON.stringify({email,password})},false))}
  get here(){return encodeURIComponent(location.origin+location.pathname)}
  async recover(email){await this.req('/auth/v1/recover?redirect_to='+this.here,{method:'POST',body:JSON.stringify({email})},false)}
  async setPassword(password){await this.fresh();await this.req('/auth/v1/user',{method:'PUT',body:JSON.stringify({password})});this.recovering=false}
  // Links in Supabase emails come back with the session in the URL fragment.
  async fromLink(){const h=new URLSearchParams(location.hash.slice(1));if(!this.ready||!h.get('access_token'))return;history.replaceState(null,'',location.pathname+location.search);const at=h.get('access_token'),old=this.s;this.s={at};try{const user=await this.req('/auth/v1/user');this.keep({access_token:at,refresh_token:h.get('refresh_token'),expires_in:+h.get('expires_in')||3600,user});this.recovering=h.get('type')==='recovery'}catch{this.s=old}}
  async logout(){try{await this.req('/auth/v1/logout',{method:'POST'})}catch{}this.keep(null);this.set('guest')}
  async load(){await this.fresh();const j=await this.req('/rest/v1/saves?select=data,updated_at&user_id=eq.'+encodeURIComponent(this.s.id));return j?.[0]||null}
  async push(data){if(!this.ready||!this.s)return;this.set('saving');try{await this.fresh();await this.req('/rest/v1/saves?on_conflict=user_id',{method:'POST',headers:{Prefer:'resolution=merge-duplicates,return=minimal'},body:JSON.stringify({user_id:this.s.id,data,updated_at:new Date().toISOString()})});this.lastPush='saved';this.set('saved')}catch(e){this.lastPush='failed';this.set(this.s?'offline':'guest')}}
  queue(get){if(!this.s||!this.ready||this.hold)return;clearTimeout(this.t);this.t=setTimeout(()=>this.push(get()),1500)}
}
