// Lets the game be installed from the browser and played offline. Does nothing where service workers are not available.
export async function pwa(app){
  if(!('serviceWorker'in navigator)||window.top!==window||!isSecureContext)return;
  try{
    await navigator.serviceWorker.register('sw.js',{updateViaCache:'none'});const r=await navigator.serviceWorker.ready;
    navigator.serviceWorker.addEventListener('message',e=>{if(e.data==='offline-ready')app.ui.toast('Ready to play offline.','good')});
    // the full download (about 36 MB) only happens for people who installed the game
    const on=()=>{navigator.storage?.persist?.().catch(()=>{});setTimeout(()=>r.active?.postMessage('all'),8000)};
    if(['fullscreen','standalone'].some(m=>matchMedia(`(display-mode:${m})`).matches)&&!document.fullscreenElement||navigator.standalone)on();
    addEventListener('appinstalled',on,{once:true});
  }catch(e){console.warn('offline mode unavailable',e.message)}
}
