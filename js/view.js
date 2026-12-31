// Landscape only. A phone held upright (or with auto-rotate off) gets the whole game turned 90 degrees,
// so the player just tilts the phone. Everything else reads its size from here, never from the window.
export const view={w:innerWidth,h:innerHeight,rot:false,upright:false};
const el=document.getElementById('app'),coarse=matchMedia('(pointer:coarse)');
export function layout(){const W=innerWidth,H=innerHeight,r=coarse.matches&&H>W&&!view.upright;view.rot=r;view.w=r?H:W;view.h=r?W:H;el.classList.toggle('rot',r);
  Object.assign(el.style,r?{width:H+'px',height:W+'px',transform:`translateX(${W}px) rotate(90deg)`}:{width:'',height:'',transform:''})}
// screen rectangle -> rectangle inside the game
export function rectOf(e){const r=e.getBoundingClientRect();return view.rot?{left:r.top,top:innerWidth-r.right,width:r.height,height:r.width}:r}
// typing needs the keyboard the right way up, so account forms are shown upright
export function upright(on){if(view.upright===!!on)return;view.upright=!!on;layout();dispatchEvent(new Event('resize'))}
// where the browser allows it, go full screen and lock to landscape for real
export async function goWide(){if(!coarse.matches||document.fullscreenElement)return;try{await document.documentElement.requestFullscreen({navigationUI:'hide'});await screen.orientation.lock('landscape')}catch{}}
layout();addEventListener('resize',layout);
