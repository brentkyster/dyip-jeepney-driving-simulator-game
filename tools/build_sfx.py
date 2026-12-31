"""Real recorded effects. Cuts, cleans and loops public-domain (CC0) Freesound recordings from the FSD50K set. usage: build_sfx.py <raw cache dir> <audio dir>
Sources and authors are listed in audio/CREDITS.txt, written by this script."""
import sys,os,json,base64,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import butter,sosfilt,resample_poly
SR=32000;RAW,OUT=sys.argv[1:3];U='https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/'
def raw(i):
    p=f'{RAW}/{i}.wav'
    if not os.path.exists(p):subprocess.run(['curl','-sL','--retry','3','-o',p,U+f"clips/{'dev' if i[0]=='d' else 'eval'}/{i[1:]}.wav"],check=True)
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float)
def flt(x,c,k,o=2):return sosfilt(butter(o,c,k,fs=SR,output='sos'),x)
def rate(x,r):n=int(len(x)/r);return np.interp(np.arange(n)*r,np.arange(len(x)),x)
def fade(x,a=.004,b=.05):
    x=x.copy();n=int(a*SR);m=min(len(x),int(b*SR));x[:n]*=np.linspace(0,1,n);x[-m:]*=np.linspace(1,0,m)**1.5;return x
def trim(x,th=.03):   # drop silence before the hit
    i=np.argmax(np.abs(x)>th*np.abs(x).max());return x[max(0,i-int(.004*SR)):]
def peakcut(x,before,length):   # window around the loudest moment
    e=np.convolve(x**2,np.ones(SR//10)/(SR//10),'same');p=int(np.argmax(e))-int(before*SR);p=max(0,p);return x[p:p+int(length*SR)]
def quiet_loop(x,L,f=.6):   # the steadiest L seconds, crossfaded into a loop
    n=int(L*SR);m=int(f*SR);h=SR//10;e=np.sqrt(np.array([(x[i:i+h]**2).mean() for i in range(0,len(x)-h,h)]));w=(n+m)//h;best=min(range(max(1,len(e)-w)),key=lambda i:e[i:i+w].std()/e[i:i+w].mean());y=x[best*h:best*h+n+m];n=len(y)-m
    t=np.linspace(0,1,m);z=y[:n].copy();z[:m]=y[:m]*np.sqrt(t)+y[n:n+m]*np.sqrt(1-t);return z
def level(x,w=.4):   # even out slow swells in a loop
    n=int(w*SR);e=np.sqrt(np.convolve(np.pad(x**2,(n,n),'wrap'),np.ones(n)/n,'same')[n:-n]);return x/(e+.15*e.mean())*e.mean()
def mix(*p):
    n=max(int(t*SR)+len(x) for x,t,g in p);y=np.zeros(n)
    for x,t,g in p:i=int(t*SR);y[i:i+len(x)]+=x*g
    return y
N=lambda x:x/np.abs(x).max()
S={}
R={}
IDS='d268526 d181900 e181900 d379382 d393663 d421134 d400115 d400113 d349277 d209578 d346299 d332058 e178889 d185479 d424603 d331542 d331540 d164626 d125520 d406164 d405019 d3188 d3184 d237336 d243778 d427417 d200339 d364662 d426217 d397434 d162443 d222640 d420469 d398737 d202909 d164220 d404300 e125169 d118242 d417995 d400926 d422864 e346960 d364785 d267921 d341937 d407143 d173009'.replace('d181900 ','').split()
with ThreadPoolExecutor(8) as p:R=dict(zip(IDS,p.map(raw,IDS)))
def cut(i,a,b):return R[i][int(a*SR):int(b*SR)]
S['eng']=N(level(flt(quiet_loop(R['d268526'],5),70,'high')))*.8             # diesel clatter at idle
S['rum']=N(level(flt(quiet_loop(R['e181900'],3,.4),(38,900),'band')))*.8     # low exhaust note
S['start']=fade(flt(trim(R['d379382']),60,'high'),b=.6)
S['rev']=fade(flt(peakcut(R['e125169'],1.0,2.2),60,'high'),.05,.7)
S['air']=fade(flt(peakcut(R['d393663'],.08,1.2),250,'high'),b=.5)
S['step']=fade(trim(R['d421134']),b=.1);S['door']=fade(peakcut(R['d404300'],.05,.7),b=.2)
S['coin']=fade(mix((trim(N(R['d400115'])),0,.9),(trim(N(R['d349277'])),.13,.7)),b=.15);S['coins']=fade(mix((trim(N(R['d400113'])),0,.8),(trim(N(R['d400115'])),.1,.8),(trim(N(R['d349277'])),.22,.8),(trim(N(R['d400113'])),.36,.6)),b=.2)
S['register']=fade(trim(R['d209578'])[:int(1.7*SR)],b=.5)
S['crash']=fade(peakcut(flt(R['d346299'],50,'high'),.06,1.9),b=.7);S['bump']=fade(trim(R['d332058'])[:int(.7*SR)],b=.3)
S['skid']=N(level(flt(quiet_loop(cut('e178889',0,7),1.8,.35),300,'high'),.25))*.7
S['beep']=fade(trim(R['d185479'])[:int(.45*SR)],b=.1);S['musical']=fade(trim(R['d424603'])[:int(3.4*SR)],b=.2)
h=trim(R['d331542'])[:int(1.0*SR)];S['airhorn']=fade(mix((rate(h,.42),0,1),(rate(h,.53),0,.8)),.02,.25);q=trim(R['d331540'])[:int(.3*SR)];S['budots']=fade(mix(*[(fade(rate(q,(1.0,.75,.89,.67)[k%4])[:int(.13*SR)],b=.03),k*.15,1) for k in range(10)]),b=.05)
S['h1']=fade(peakcut(R['d164626'],.1,.6),.01,.1);S['h2']=fade(trim(R['d125520'])[:int(.4*SR)],.01,.08);S['h3']=fade(peakcut(R['d406164'],.15,.9),.02,.3)
S['moto']=fade(flt(peakcut(R['d405019'],1.3,2.8),60,'high'),.4,.9);S['moto2']=fade(flt(peakcut(R['d3188'],1.4,3.0),60,'high'),.4,.9);S['car']=fade(flt(peakcut(R['d237336'],1.1,2.4),90,'high'),.4,.8);S['truck']=fade(flt(peakcut(R['d3184'],1.2,2.8),60,'high'),.4,.9)
S['thunder']=fade(trim(R['d243778'],.05)[:int(6.5*SR)],.01,2.5);S['thunder2']=fade(peakcut(R['d427417'],1.0,6),.2,2.5)
S['rooster']=fade(peakcut(R['d200339'],1.4,3.0),.05,.4);S['dog']=fade(trim(R['d364662'],.08)[:int(2.4*SR)],b=.3);S['bell']=fade(trim(R['d426217'])[:int(8*SR)],.01,2.5);S['cheer']=fade(peakcut(R['d397434'],.8,3.2),.15,1.4)
S['day']=N(level(flt(quiet_loop(R['d162443'],9,1.2),90,'high'),1.0));S['night']=N(flt(quiet_loop(R['d222640'],9,1.0),200,'high'));S['market']=N(flt(quiet_loop(R['e346960'],8,1.0),160,'high'))
r=quiet_loop(R['d420469'],7,1.0);r2=quiet_loop(R['d398737'],7,1.0);k=min(len(r),len(r2));S['rain']=N(N(flt(r[:k],180,'high'))+.8*N(flt(r2[:k],300,'high')))
S['click']=fade(trim(R['d202909'],.15)[:int(.12*SR)],b=.04);S['knock']=fade(mix((trim(N(R['d364785']))[:int(.3*SR)],0,1),(trim(N(R['d364785']))[:int(.35*SR)],.17,.9)),b=.1);S['thud']=fade(trim(R['d173009'],.05)[:int(.45*SR)],b=.2)
S['gear']=fade(trim(R['d118242'])[:int(.3*SR)],b=.1);S['fry']=fade(quiet_loop(R['d341937'],2.6,.3),.3,.9);S['munch']=fade(R['d400926'][:int(2.0*SR)] if len(R['d400926'])>SR else R['d400926'],.02,.3)
t=np.arange(int(.75*SR))/SR;nz=np.random.default_rng(2).standard_normal(len(t));tr=1+.55*np.sin(2*np.pi*38*t);y=(np.sin(2*np.pi*np.cumsum(2850+60*np.sin(2*np.pi*38*t))/SR)*.7+flt(nz,(2400,3400),'band')*.6)*tr*np.minimum(1,t/.015)*np.minimum(1,(t[-1]-t)/.05);S['whistle']=mix((y[:int(.2*SR)]*np.linspace(1,.2,int(.2*SR)),0,.8),(y,.27,1))   # pea whistle: the one modelled sound
LV=dict(day=.5,night=.32,market=.5,rain=.7,step=.8,click=.6,car=.7,h1=.8,h2=.8,h3=.8)
def enc(k):
    x=np.nan_to_num(S[k]);loop=k in('eng','rum','skid','day','night','market','rain')
    if loop:x=x/np.percentile(np.abs(x),99.8);x=np.tanh(x*.9)
    x=x/np.abs(x).max()*LV.get(k,.9);return k,base64.b64encode(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-ar','32000','-b:a','72k' if loop or k in('crash','thunder','start') else '56k','-f','mp3','-'],input=x.astype('<f4').tobytes(),check=True,capture_output=True).stdout).decode()
with ThreadPoolExecutor(6) as p:J=dict(p.map(enc,S))
json.dump(J,open(OUT+'/sfx.json','w'));print({k:(round(len(S[k])/SR,1),len(J[k])*3//4096) for k in S})
try:
    M={}
    for s in('dev','eval'):
        f=f'{RAW}/{s}_info.json'
        if not os.path.exists(f):subprocess.run(['curl','-sL','-o',f,U+f'metadata/{s}_clips_info_FSD50K.json'],check=True)
        M.update({s[0]+k:v for k,v in json.load(open(f)).items()})
    bad=[i for i in IDS if 'zero' not in M[i]['license']];assert not bad,bad
    open(OUT+'/CREDITS.txt','w').write('Sound effects: Freesound recordings, all released under CC0 (public domain), via the FSD50K dataset.\n\n'+'\n'.join(f"{M[i]['title']}  -  {M[i].get('uploader','')}  -  https://freesound.org/s/{i[1:]}/" for i in IDS)+'\n')
except AssertionError as e:print('NOT CC0',e);raise
