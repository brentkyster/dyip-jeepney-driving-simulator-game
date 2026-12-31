"""Original royalty-free tracks synthesised from scratch with numpy. usage: build_music.py <outdir> [names]"""
import sys,os,numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=32000;rng=np.random.default_rng(7)
def f(n):return 440*2**((n-69)/12)
def lp(x,c,o=2):return sosfilt(butter(o,min(c,SR*.45),'low',fs=SR,output='sos'),x)
def hp(x,c,o=2):return sosfilt(butter(o,c,'high',fs=SR,output='sos'),x)
def env(n,a,d,s,r,hold):
    t=np.arange(n)/SR;e=np.minimum(t/max(a,1e-4),1)*(s+(1-s)*np.exp(-np.maximum(t-a,0)/d));return e*np.where(t>hold,np.exp(-(t-hold)/r),1)
def T(n):return np.arange(n)/SR
def saw(fr,n,det=(0,)):
    y=np.zeros(n)
    for d in det:
        p=(T(n)*fr*2**(d/1200)+rng.random())%1;y+=2*p-1
    return y/len(det)
class Trk:
    def __init__(s,bpm,bars,sw=0):s.b=60/bpm;s.N=int(bars*4*s.b*SR);s.n=s.N+SR*3;s.L=np.zeros(s.n);s.R=np.zeros(s.n);s.fx=np.zeros(s.n);s.sw=sw;s.duck=np.ones(s.n)
    def add(s,beat,y,g=1,pan=0,rev=0):
        fr=beat%1
        if s.sw and abs(fr-.5)<.01:beat+=s.sw
        i=int(beat*s.b*SR);y=y[:max(0,s.n-i)];s.L[i:i+len(y)]+=y*g*(1-max(pan,0));s.R[i:i+len(y)]+=y*g*(1+min(pan,0))
        if rev:s.fx[i:i+len(y)]+=y*g*rev
    # instruments
    def kick(s,b,g=.9,fq=48,d=.28):
        n=int(.4*SR);t=T(n);s.add(b,np.sin(2*np.pi*(fq*t+ (110*.035)*(1-np.exp(-t/.035))))*np.exp(-t/d*1.8)+.15*rng.standard_normal(n)*np.exp(-t/.003),g)
    def snare(s,b,g=.5,tone=185):
        n=int(.3*SR);t=T(n);s.add(b,hp(rng.standard_normal(n),1200)*np.exp(-t/.07)*.7+np.sin(2*np.pi*tone*t)*np.exp(-t/.05)*.7,g,0,.25)
    def clap(s,b,g=.4):
        n=int(.3*SR);t=T(n);e=sum(np.where(t>=o,np.exp(-(t-o)/.012),0) for o in(0,.011,.022))+np.where(t>.03,np.exp(-(t-.03)/.09),0)*.8;s.add(b,hp(lp(rng.standard_normal(n),6500),900)*e*.5,g,0,.4)
    def hat(s,b,g=.18,o=0):
        n=int((.25 if o else .06)*SR);t=T(n);s.add(b,hp(rng.standard_normal(n),7500)*np.exp(-t/(.09 if o else .018)),g,.25)
    def shk(s,b,g=.1):
        n=int(.09*SR);t=T(n);s.add(b,hp(rng.standard_normal(n),5000)*np.sin(np.pi*np.minimum(t/.09,1)),g,-.4)
    def bass(s,b,n,l,g=.4,br=700,sq=0):
        N=int((l*s.b+.08)*SR);t=T(N);y=saw(f(n),N)*.6+np.sin(2*np.pi*f(n)*t)*.8;s.add(b,lp(y,br)*env(N,.005,.25,.7,.04,l*s.b),g)
    def ep(s,b,ns,l,g=.12,pan=0,bright=1.4):
        N=int((l*s.b+.5)*SR);t=T(N)
        for i,n in enumerate(ns):
            y=np.sin(2*np.pi*f(n)*t+bright*np.exp(-t/.35)*np.sin(2*np.pi*f(n)*t)+.25*np.exp(-t/.06)*np.sin(2*np.pi*f(n)*14*t));s.add(b+i*.012,y*env(N,.004,.9,.35,.18,l*s.b),g,pan+(i-1)*.15,.35)
    def pad(s,b,ns,l,g=.07,c=1800):
        N=int((l*s.b+.8)*SR)
        for i,n in enumerate(ns):s.add(b,lp(saw(f(n),N,(-9,0,8)),c)*env(N,.25,1,.9,.4,l*s.b),g,(i%3-1)*.5,.5)
    def gtr(s,b,ns,l,g=.2,pan=-.3,damp=.996,strum=.018,up=0):
        for i,n in enumerate(ns[::-1] if up else ns):
            N=int((l*s.b+.3)*SR);p=int(SR/f(n));buf=lp(rng.uniform(-1,1,p),5200);y=np.zeros(N);k=0
            reps=N//p+2;cur=buf.copy();o=[]
            for _ in range(reps):o.append(cur);cur=damp*.5*(cur+np.roll(cur,1))
            y=np.concatenate(o)[:N];s.add(b+i*strum/s.b,y*env(N,.001,3,.9,.06,l*s.b),g,pan+i*.06,.22)
    def lead(s,b,n,l,g=.16,kind='saw',pan=.1,vib=5,glide=None):
        N=int((l*s.b+.25)*SR);t=T(N);fr=f(n)*(1+.007*np.sin(2*np.pi*vib*t)*np.minimum(t/.35,1))
        if glide:fr=fr*2**(glide/12*np.exp(-t/.04))
        ph=np.cumsum(fr)/SR
        if kind=='saw':y=lp(2*((ph)%1)-1+2*((ph*1.004)%1)-1,3200)*.6
        elif kind=='sq':y=lp(np.sign(np.sin(2*np.pi*ph)),3800)*.6
        elif kind=='flute':y=np.sin(2*np.pi*ph)+.25*np.sin(4*np.pi*ph)+.04*lp(rng.standard_normal(N),4000)
        elif kind=='sine':y=np.sin(2*np.pi*ph+.8*np.sin(2*np.pi*ph))
        s.add(b,y*env(N,.02 if kind!='sq' else .004,.4,.75,.08,l*s.b),g,pan,.5)
    def kul(s,b,n,g=.2):   # kulintang-like gong chime
        N=int(1.1*SR);t=T(N);s.add(b,sum(a*np.sin(2*np.pi*f(n)*r*t)*np.exp(-t/d) for r,a,d in((1,1,.5),(2.02,.5,.25),(2.98,.3,.15),(4.6,.15,.06))),g,.2,.5)
    def dist(s,b,ns,l,g=.2,drive=9,mute=0,two=1):   # driven electric guitar through a speaker cabinet, double tracked
        N=int((l*s.b+.12)*SR)
        for pan in((-.8,.8) if two else (.1,)):
            y=np.zeros(N)
            for n in ns:
                if n>=70:   # solo notes: exact pitch with finger vibrato
                    t=T(N);y+=lp(2*((np.cumsum(f(n)*(1+.006*np.sin(2*np.pi*5.5*t)*np.minimum(t/.3,1)))/SR)%1)-1,3000)*.5;continue
                p=SR/f(n)*(1+.0012*rng.standard_normal());q=int(p);cur=lp(rng.uniform(-1,1,q),4200 if not mute else 1800);o=[];dm=.9985 if not mute else .955
                for _ in range(N//q+2):o.append(cur);cur=dm*.5*(cur+np.roll(cur,1)) if len(o)>1 else cur
                y+=np.concatenate(o)[:N]
            y=np.tanh(y*drive);y=hp(lp(lp(y,4300,4),5200),95);y+=.5*(lp(y,2600)-lp(y,1200))
            s.add(b+rng.random()*.008,y*env(N,.002,4 if not mute else .09,.9 if not mute else .1,.03,l*s.b),g,pan,.08)
    def crash(s,b,g=.25):
        n=int(1.6*SR);t=T(n);s.add(b,hp(rng.standard_normal(n),4200)*np.exp(-t/.5),g,-.2,.2)
    def rim(s,b,g=.25):
        n=int(.05*SR);t=T(n);s.add(b,np.sin(2*np.pi*1700*t)*np.exp(-t/.007)+.3*hp(rng.standard_normal(n),2500)*np.exp(-t/.004),g,-.25,.25)
    def out(s,name,duck=None):
        once=name=='intro'
        fx=s.fx.copy();w=[np.zeros(s.n),np.zeros(s.n)]
        for c,(ds) in enumerate((( .0297,.0371,.0411,.0537),(.0313,.0353,.0433,.0561))):
            for d in ds:
                k=int(d*SR);y=fx.copy()
                for i in range(k,s.n,k):e=min(i+k,s.n);y[i:e]+=.76*y[i-k:e-k]
                w[c]+=y*.25
        L=s.L+hp(lp(w[0],5000),200)*.5;R=s.R+hp(lp(w[1],5000),200)*.5
        if not once:L[:s.n-s.N]+=L[s.N:];R[:s.n-s.N]+=R[s.N:]          # wrap tails => seamless loop
        if once:L[s.N-SR:s.N]*=np.linspace(1,0,SR);R[s.N-SR:s.N]*=np.linspace(1,0,SR)
        x=np.stack([L[:s.N],R[:s.N]],1);x=np.tanh(x/np.percentile(np.abs(x),99.7)*1.1)*.85
        wavfile.write('/tmp/jp_%s.wav'%name,SR,(x*32767).astype(np.int16))
        subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/jp_%s.wav'%name,'-af','loudnorm=I=-16','-ar','44100','-b:a','96k',f'{sys.argv[1]}/{name}.mp3'],check=True);print(name,s.N/SR)
C={'':(0,4,7),'m':(0,3,7),'7':(0,4,7,10),'M7':(0,4,7,11),'m7':(0,3,7,10),'s':(0,5,7)}
def ch(r,q,o=60):return [o+(r%12)+i for i in C[q]]
def mel(t,start,seq,g=.16,kind='saw',tr=0,**k):
    b=start
    for n,l in seq:
        if n is not None:t.lead(b,n+tr,l*.95,g,kind,**k)
        b+=l
def budots():   # 140 bpm Davao "tiw-tiw" street-dance feel
    t=Trk(140,40);pr=[(9,'m'),(5,''),(0,''),(7,'')]
    hook=[(76,.5),(None,.25),(76,.25),(79,.5),(76,.5),(74,.5),(72,.5),(74,.5),(69,.5)];h2=[(72,.5),(None,.25),(72,.25),(76,.5),(74,.5),(72,.5),(71,.5),(72,.5),(67,.5)]
    for bar in range(40):
        b=bar*4;r,q=pr[bar%4];drop=bar%20>=4;brk=bar in(18,19,38,39)
        for i in range(4):
            if drop and not brk:t.kick(b+i,.95)
            if drop:t.hat(b+i+.5,.2,1)
            if i%2 and not brk:t.clap(b+i,.4)
        if brk:
            for i in range(16):t.snare(b+i*.25,.12+.02*i+(bar%2)*.1,220)
        for i in range(8):
            if drop:t.bass(b+i*.5+(0 if i%2 else .25 if 0 else 0),36+(r if r<8 else r-12)+(12 if i%2 else 0),.4,.36,900)
        t.pad(b,ch(r,q,57),4,.05 if drop else .08,2600)
        if bar%8>=2 or not drop:
            mel(t,b,hook if bar%2==0 else h2,.13,'sq',0,glide=5)
        if drop and bar%4==3:
            for i in range(6):t.lead(b+2+i/3,93-i*2,.22,.09,'sine',glide=12,pan=(-1)**i*.5)   # tiw tiw
    t.out('budots')
def jeepdisco():  # 70s Manila Sound disco
    t=Trk(116,36);pr=[(2,'m7'),(7,'7'),(0,'M7'),(9,'m7'),(2,'m7'),(7,'7'),(4,'m7'),(9,'7')]
    A=[(77,.75),(76,.75),(74,.5),(72,1),(74,1)];B=[(71,.75),(72,.75),(74,.5),(76,2)];Cc=[(79,.75),(77,.75),(76,.5),(74,1),(76,1)];D=[(72,.5),(74,.5),(72,.5),(69,.5),(67,2)]
    for bar in range(36):
        b=bar*4;r,q=pr[bar%8];root=36+(r if r<8 else r-12)
        for i in range(4):
            t.kick(b+i,.8);t.hat(b+i+.5,.2,1);t.hat(b+i,.1);t.hat(b+i+.25,.07);t.hat(b+i+.75,.07)
            if i%2:t.snare(b+i,.42);t.clap(b+i,.2)
            t.bass(b+i,root,.4,.36,1000);t.bass(b+i+.5,root+12,.35,.3,1100)
        if bar%4==3:t.bass(b+3.75,root+10,.2,.3,1200)
        for x in(.5,1.25,2.5,3.25,3.75):t.gtr(b+x,ch(r,q,60),.12,.12,-.45,.98,.004)
        t.ep(b,ch(r,q,60),1.4,.07,.3);t.ep(b+2.5,ch(r,q,60),1,.06,.3)
        if bar>=4 and bar<32:
            t.pad(b,[n+12 for n in ch(r,q,60)],4,.035,3000);mel(t,b,[A,B,Cc,D][bar%4],.13,'saw' if (bar//8)%2 else 'flute')
    t.out('manilasound')
def ballad():   # hugot acoustic ballad
    t=Trk(76,20);pr=[(0,''),(7,''),(9,'m'),(5,''),(0,''),(4,'m'),(5,''),(7,'s')]
    M=[[(76,1),(74,.5),(72,.5),(74,1.5),(67,.5)],[(71,1),(72,.5),(74,.5),(71,2)],[(72,1),(71,.5),(69,.5),(72,1),(76,1)],[(74,.5),(72,.5),(69,1),(69,1),(None,1)],[(76,.5),(77,.5),(79,1.5),(76,.5),(74,1)],[(76,1),(71,1),(71,1.5),(None,.5)],[(69,.5),(71,.5),(72,1),(74,1),(76,1)],[(74,3),(None,1)]]
    for bar in range(20):
        b=bar*4;r,q=pr[bar%8];c=ch(r,q,48);n=[c[0]-(12 if r>7 else 0),c[1],c[2],c[0]+12,c[1]+12]
        for i,k in enumerate((0,2,3,4,3,2,3,1)):t.gtr(b+i*.5,[n[k]],1.4,.26,-.25)
        t.ep(b,ch(r,q,60),3.6,.05,.3,.8)
        if bar>=4:
            t.kick(b,.5);t.kick(b+2.5,.4);t.snare(b+1,.16);t.snare(b+3,.18);t.bass(b,36+(r if r<8 else r-12),1.9,.3,500);t.bass(b+2.5,36+(r if r<8 else r-12),1.4,.26,500)
            for i in range(8):t.shk(b+i*.5,.07)
        if bar>=2:mel(t,b,M[bar%8],.15,'flute')
        if bar>=10:t.pad(b,ch(r,q,60),4,.045,1500)
    t.out('hugot')
def reggae():
    t=Trk(84,20,.08);pr=[(7,''),(0,''),(2,''),(0,'')]
    M=[[(None,.5),(74,.5),(71,.5),(74,.5),(76,1),(74,1)],[(72,.5),(71,.5),(69,.5),(67,.5),(None,2)],[(None,.5),(69,.5),(74,.5),(73,.5),(74,1),(78,1)],[(76,.5),(74,.5),(72,.5),(74,.5),(67,2)]]
    for bar in range(20):
        b=bar*4;r,q=pr[bar%4];root=31+((r-7)%12)
        t.kick(b+2,.8);t.snare(b+2,.3,320)
        for i in range(8):t.hat(b+i*.5,.12 if i%2 else .07)
        for i in range(4):t.gtr(b+i+.5,ch(r,q,60),.16,.2,-.35,.985,.004,i%2)
        for i in(0,1,2,3):t.ep(b+i+.5,ch(r,q,55),.2,.06,.4,2.5)
        for x,n,l in((0,0,.7),(1,7,.4),(1.5,12,.4),(2.5,7,.4),(3,4,.8)):t.bass(b+x,root+n,l,.45,420)
        if bar%8>=2:mel(t,b,M[bar%4],.14,'sine')
        if bar%4==3:
            for i in range(3):t.snare(b+3+i/3,.2,260+60*i)
    t.out('tambay')
def fiesta():  # kulintang + marching fiesta band
    t=Trk(124,32);pr=[(2,''),(2,''),(7,''),(9,'')];P=[62,64,66,69,71,74,76,78]
    M=[[(78,.5),(76,.5),(74,1),(71,.5),(74,.5),(69,1)],[(69,.5),(71,.5),(74,.5),(76,.5),(78,2)],[(79,.5),(78,.5),(76,.5),(74,.5),(71,1),(74,1)],[(76,1),(73,.5),(71,.5),(69,2)]]
    for bar in range(32):
        b=bar*4;r,q=pr[bar%4]
        for i in range(4):t.kick(b+i,.7 if i%2==0 else .45,60)
        for i in range(16):t.snare(b+i*.25,(.32 if i%4==2 else .1 if i%2 else .16),200)
        for i,x in enumerate((0,.5,.75,1,1.5,2,2.25,2.75,3,3.5)):t.kul(b+x,P[(i*3+bar*2)%8]+(12 if i%4==0 else 0),.13)
        t.bass(b,38+((r-2)%12)-(12 if r==9 else 0),.8,.4,500);t.bass(b+2,45+((r-2)%12)-12,.8,.36,500)
        if bar>=4:
            mel(t,b,M[bar%4],.13,'saw')
            if bar%8>=4:mel(t,b,M[bar%4],.09,'saw',-5,pan=-.4)
            for x in(1,3):t.pad(b+x,ch(r,q,60),.4,.09,3500)
    t.out('fiesta')
def garage():   # menu lofi
    t=Trk(82,16,.1);pr=[(5,'M7'),(4,'m7'),(2,'m7'),(0,'M7')]
    for bar in range(16):
        b=bar*4;r,q=pr[bar%4]
        t.ep(b,ch(r,q,60),2.4,.13,0,1);t.ep(b+2.5,ch(r,q,60),1.2,.09,0,1);t.kick(b,.6);t.kick(b+1.75,.4);t.kick(b+2.5,.5);t.snare(b+1,.25);t.snare(b+3,.25)
        for i in range(8):t.hat(b+i*.5,.08)
        t.bass(b,29+(r-5)%12,1.4,.4,380);t.bass(b+2.5,29+(r-5)%12,1.2,.35,380)
        if bar>=4:mel(t,b,[[(76,1.5),(72,.5),(69,2)],[(71,1),(74,1),(67,2)],[(69,.5),(72,.5),(77,1),(76,2)],[(74,1),(71,1),(None,2)]][bar%4],.1,'flute')
    t.out('garahe')
def intro():   # 34 s score cut to the opening film: dawn, road, storm, roll, title hit at 24 s
    t=Trk(120,18);P=[62,64,66,69,71,74,76,78]
    for bar,(r,q) in enumerate([(2,''),(2,''),(7,''),(9,'s')]):   # 0-8 s dawn
        b=bar*4;t.pad(b,ch(r,q,48)+[62+12],4,.07+.01*bar,1100+500*bar);t.ep(b,ch(r,q,60),3,.05,.2,.7)
        for i,x in enumerate((0,1,1.5,2.5,3)):t.kul(b+x,P[(i*2+bar)%8]+(12 if i%2 else 0),.07+.02*bar)
        if bar>1:
            for i in range(8):t.shk(b+i*.5,.05*bar)
    A=[[(74,1),(76,.5),(78,1.5),(76,1)],[(74,1),(71,.5),(69,1.5),(None,1)],[(71,1),(74,.5),(79,1.5),(78,1)],[(76,2),(73,1),(76,1)]]
    for k,(r,q) in enumerate([(2,''),(11,'m'),(7,''),(9,'')]):       # 8-16 s the road
        bar=4+k;b=bar*4;root=38+((r-2)%12)-(12 if r>8 else 0)
        for i in range(4):
            t.kick(b+i,.7 if i%2==0 else .5);t.hat(b+i+.5,.14,1);t.clap(b+i,.22) if i%2 else None
            t.bass(b+i,root,.4,.36,800);t.bass(b+i+.5,root+12,.3,.24,900)
        for x in(.5,1.5,2.5,3.25):t.gtr(b+x,ch(r,q,60),.14,.15,-.4,.985,.004)
        t.pad(b,ch(r,q,60),4,.05,2400);mel(t,b,A[k],.15,'flute')
        for i in range(8):t.kul(b+i*.5,P[(i*3+k)%8],.07)
    for k,(r,q) in enumerate([(11,'m'),(7,'')]):                      # 16-20 s storm
        bar=8+k;b=bar*4;t.pad(b,ch(r,q,48),4,.11,900);t.kick(b,.95,40,.5);t.kick(b+2.5,.7,40,.5);t.bass(b,35 if r==11 else 31,3.6,.42,300)
        mel(t,b,[(78,1.5),(76,.5),(74,2)] if k==0 else [(74,1),(71,1),(74,2)],.13,'saw',-12)
        for i in range(8):t.hat(b+i*.5,.07)
    for k in range(2):                                                # 20-24 s roll
        b=(10+k)*4;t.pad(b,ch(9,'s' if k==0 else '',60),4,.08,1800+1800*k);n=16 if k==0 else 32
        for i in range(n):t.snare(b+i*4/n,.12+.3*(k*.5+i/n*.5),200+i*3)
        for i in range(8):t.kick(b+i*.5,.45+.05*i);t.lead(b+i*.5,69+[0,2,4,7,9,12,14,16][i]+(0 if k==0 else 5),.4,.1,'sq')
        t.bass(b,33,3.8,.36,700)
    H=[[(86,.5),(None,.25),(86,.25),(90,.5),(86,.5),(83,.5),(81,.5),(83,.5),(86,.5)],[(88,.5),(None,.25),(88,.25),(86,.5),(83,.5),(81,1),(78,1)],[(83,.5),(None,.25),(83,.25),(86,.5),(83,.5),(81,.5),(79,.5),(81,.5),(83,.5)],[(85,.5),(83,.5),(81,.5),(85,.5),(88,2)]]
    for k,(r,q) in enumerate([(2,''),(11,'m'),(7,''),(9,''),(2,'')]):  # 24 s title
        bar=12+k;b=bar*4;root=38+((r-2)%12)-(12 if r>8 else 0);end=k==4
        if end:t.kick(b,1);t.pad(b,ch(2,'',48)+ch(2,'',60),7,.1,2600);t.bass(b,26,6,.4,500);t.kul(b,86,.3);t.kul(b+.5,90,.2);t.gtr(b,ch(2,'',50)+ch(2,'',62),6,.2,0);break
        for i in range(4):
            t.kick(b+i,.95);t.hat(b+i+.5,.22,1);t.hat(b+i+.25,.08);t.clap(b+i,.42) if i%2 else None
            t.bass(b+i,root,.4,.4,1100);t.bass(b+i+.5,root+12,.35,.36,1200)
        t.pad(b,ch(r,q,60),4,.08,3800);mel(t,b,H[k],.12,'saw',-12);mel(t,b,H[k],.09,'sq',-12,pan=-.35)
        for i,x in enumerate((0,.5,.75,1,1.5,2,2.25,2.75,3,3.5)):t.kul(b+x,P[(i*3+bar*2)%8]+12*(i%4==0),.12)
    t.n=t.n;t.out('intro')
def pw(r,o=40):n=o+((r-4)%12);return [n,n+7,n+12]
def rock():   # mid-tempo arena rock: riff, verse, big chorus
    t=Trk(126,40);R=[4,4,7,9];Ch=[0,7,9,4];lead=[[(76,1.5),(79,.5),(81,2)],[(83,1),(81,.5),(79,.5),(74,2)],[(76,.5),(79,.5),(81,1),(84,1),(83,1)],[(79,1),(76,1),(74,.5),(76,1.5)]]
    for bar in range(40):
        b=bar*4;sec=(bar%20);cho=sec>=12;r=(Ch if cho else R)[bar%4]
        if cho:
            t.dist(b,pw(r),1.9,.34);t.dist(b+2,pw(r),.9,.34);t.dist(b+3,pw(r),.45,.34);t.dist(b+3.5,pw(r),.45,.34)
        else:
            for i,x in enumerate((0,.5,1,1.5,2,2.5,3,3.5)):
                if i in(0,3,6):t.dist(b+x,pw(r),.45,.34)
                else:t.dist(b+x,[pw(r)[0]],.3,.34,8,1)
        for i in range(8):t.bass(b+i*.5,28+((r-4)%12),.45,.2,800)
        if sec>=4 or bar>=20:
            for x in((0,1.5,2,3.5) if cho else (0,2,2.5)):t.kick(b+x,.95,52,.24)
            for x in(1,3):t.snare(b+x,.62,190)
            for i in range(8):t.hat(b+i*.5,.2 if cho else .13,cho)
        else:
            for i in range(4):t.hat(b+i,.12)
        if sec in(4,12,16):t.crash(b)
        if sec%4==3 and sec>3:
            for i in range(6):t.snare(b+2.5+i*.25,.3+.05*i,240-22*i)
        if cho:
            c=b
            for n,l in lead[bar%4]:t.dist(c,[n],l*.97,.24,14,0,0);c+=l
        elif sec>=8:t.pad(b,ch(r,'s',60),4,.03,2200)
    t.out('rock')
def punk():   # fast garage-band punk
    t=Trk(172,48);P=[(9,5,0,7),(0,7,9,5)];M=[[(81,1),(81,.5),(79,.5),(76,1),(74,1)],[(77,1),(76,.5),(74,.5),(72,2)],[(76,1),(76,.5),(77,.5),(79,1),(76,1)],[(74,1.5),(72,.5),(74,2)]]
    for bar in range(48):
        b=bar*4;s8=(bar//8)%6;brk=s8==3;r=P[s8 in(2,5)][bar%4]
        for i in range(8):
            if not brk:t.dist(b+i*.5,pw(r),.42,.34,8)
            elif i%2==0:t.dist(b+i*.5,[pw(r)[0]],.3,.34,8,1)
            t.bass(b+i*.5,28+((r-4)%12),.42,.2,1100)
        for i in range(4):
            if not brk:t.kick(b+i,.85,55,.18);t.snare(b+i+.5,.5,215)
            t.hat(b+i,.18,not brk);t.hat(b+i+.5,.1)
        if brk:t.kick(b,.9);t.snare(b+2,.5)
        if bar%8==0:t.crash(b)
        if bar%8==7:
            for i in range(8):t.snare(b+2+i*.25,.35+.03*i,250-15*i)
        if s8 in(1,2,4,5):
            c=b
            for n,l in M[bar%4]:t.dist(c,[n],l*.95,.24,12,0,0);c+=l
    t.out('punk')
def hiphop():   # boom-bap with dusty keys
    t=Trk(90,24,.14);pr=[(9,'m7'),(2,'m7'),(5,'M7'),(4,'7')]
    for bar in range(24):
        b=bar*4;r,q=pr[bar%4];ro=33+((r-9)%12)-(12 if (r-9)%12>7 else 0)
        for x in(0,1.75,2.5)if bar%2 else(0,.75,2.5):t.kick(b+x,1,46,.3)
        t.snare(b+1,.6,170);t.snare(b+3,.6,170);t.clap(b+3,.2)
        for i in range(8):t.hat(b+i*.5,.17 if i%2==0 else .1)
        if bar%4==3:t.hat(b+3.25,.12);t.hat(b+3.75,.16,1)
        t.bass(b,ro,.9,.55,260);t.bass(b+1.75,ro,.6,.45,260);t.bass(b+2.5,ro+7,.9,.45,260)
        t.ep(b,ch(r,q,57),.5,.12,.1,1.8);t.ep(b+1.5,ch(r,q,57),.3,.09,.1,1.8);t.ep(b+2.75,ch(r,q,57),.8,.1,.1,1.8)
        if bar%8>=4:mel(t,b,[[(76,.5),(74,.5),(72,.5),(69,1.5),(None,1)],[(74,.5),(72,.5),(69,1),(65,1),(None,1)],[(72,.5),(74,.5),(76,1),(81,1.5),(None,.5)],[(80,1),(76,.5),(74,.5),(71,2)]][bar%4],.1,'flute')
        if bar>=8:t.pad(b,ch(r,q,57),4,.03,900)
    t.out('hiphop')
def bossa():   # nylon guitar cafe
    t=Trk(132,32);pr=[(0,'M7'),(9,'m7'),(2,'m7'),(7,'7'),(4,'m7'),(9,'7'),(2,'m7'),(7,'7')]
    M=[[(76,1.5),(79,1),(83,1.5)],[(81,2),(79,.5),(76,1.5)],[(77,1.5),(76,.5),(74,2)],[(71,1),(74,1),(77,1),(76,1)],[(79,1.5),(78,.5),(79,2)],[(73,1),(76,1),(79,2)],[(77,1),(74,1),(72,1),(69,1)],[(71,3),(None,1)]]
    for bar in range(32):
        b=bar*4;r,q=pr[bar%8];ro=36+(r if r<8 else r-12);c=ch(r,q,57 if r>4 else 60)
        for x,l in((0,.4),(1.5,.4),(2.5,.4)) if bar%2 else((.5,.4),(1.5,.4),(3,.8)):t.gtr(b+x,c,l,.17,-.25,.994,.002)
        t.bass(b,ro,1.3,.34,420);t.bass(b+1.5,ro+7,.4,.26,420);t.bass(b+2,ro+7,1.3,.3,420);t.bass(b+3.5,ro,.4,.24,420)
        for x in((0,1.5,3) if bar%2==0 else(1,2.5)):t.rim(b+x,.22)
        for i in range(8):t.shk(b+i*.5,.10 if i%2 else .06)
        for i in range(4):t.kick(b+i,.22,50,.15)
        if bar%16>=2:mel(t,b,M[bar%8],.13,'flute' if bar<16 else 'sine')
        if bar>=16:t.ep(b+2.5,c,.8,.05,.35,.9)
    t.out('bossa')
def house():   # four-on-the-floor piano house
    t=Trk(124,40);pr=[(5,'M7'),(7,''),(4,'m7'),(9,'m7')]
    for bar in range(40):
        b=bar*4;r,q=pr[bar%4];drop=bar%20>=8;brk=bar%20 in(6,7);ro=29+((r-5)%12);c=ch(r,q,60)
        for i in range(4):
            if not brk:t.kick(b+i,.98,50,.26)
            t.hat(b+i+.5,.22,1)
            if i%2 and not brk:t.clap(b+i,.42)
            for k in(.25,.75):t.hat(b+i+k,.06)
        if brk:
            for i in range(16):t.snare(b+i*.25,.08+.018*i+(bar%2)*.12,230)
        for x in(0,.75,1.5,2.5,3.25):t.ep(b+x,c+[c[0]+12],.3,.10 if drop else .06,0,2.6)
        if bar>=4:
            for x in(.5,1.5,2.5,3.5,3.75):t.bass(b+x,ro+(12 if x==3.75 else 0),.35,.44,700)
        if drop:mel(t,b,[[(81,.75),(79,.75),(76,.5),(None,.5),(76,.5),(79,1)],[(83,.75),(81,.75),(79,.5),(None,.5),(74,.5),(79,1)],[(83,.75),(79,.75),(76,.5),(None,.5),(76,.5),(74,1)],[(76,.75),(79,.75),(84,.5),(None,.5),(83,.5),(81,1)]][bar%4],.11,'saw')
        t.pad(b,c,4,.045 if drop else .07,1200+(bar%8)*350)
    t.out('house')
def pop():   # bright idol pop
    t=Trk(112,36);pr=[(9,'m'),(5,''),(0,''),(7,'')]
    V=[[(72,.5),(72,.5),(74,.5),(76,1),(74,.5),(72,1)],[(69,.5),(72,.5),(72,.5),(77,1),(76,.5),(74,1)],[(76,.5),(76,.5),(79,.5),(76,1),(74,.5),(72,1)],[(74,.5),(74,.5),(76,.5),(74,1.5),(None,1)]]
    H=[[(84,.5),(83,.5),(84,.5),(81,1),(79,.5),(76,1)],[(81,.5),(79,.5),(81,.5),(77,1),(76,.5),(74,1)],[(79,.5),(79,.5),(84,.5),(83,1),(79,.5),(76,1)],[(83,.5),(81,.5),(79,.5),(81,.5),(83,2)]]
    for bar in range(36):
        b=bar*4;r,q=pr[bar%4];sec=bar%18;cho=sec>=10;pre=sec in(8,9);ro=33+((r-9)%12)-(12 if (r-9)%12>9 else 0)
        for x in((0,1,2,3) if cho else(0,1.75,2.5)):
            if not pre:t.kick(b+x,.9)
        for x in(1,3):t.clap(b+x,.4);t.snare(b+x,.3,210)
        for i in range(16):t.hat(b+i*.25,.13 if i%4==2 else .06)
        for i in range(8):
            if not pre:t.bass(b+i*.5,ro+(12 if cho and i%2 else 0),.38,.38,900)
        if pre:
            for i in range(16):t.snare(b+i*.25,.1+.02*i,240)
        for i in range(8):t.ep(b+i*.5,[ch(r,q,72)[(0,1,2,1)[i%4]]],.3,.10,.3*(-1)**i,2)
        t.gtr(b+.5,ch(r,q,60),.2,.13,-.4,.985,.004);t.gtr(b+2.5,ch(r,q,60),.2,.13,.4,.985,.004)
        t.pad(b,ch(r,q,60),4,.07 if cho else .035,3400)
        if sec>=2 and not pre:
            mel(t,b,H[bar%4] if cho else V[bar%4],.13,'saw' if cho else 'sine')
            if cho:mel(t,b,H[bar%4],.07,'sq',-12,pan=-.4)
    t.out('pop')
A=dict(rock=rock,punk=punk,hiphop=hiphop,bossa=bossa,house=house,pop=pop,intro=intro,budots=budots,manilasound=jeepdisco,hugot=ballad,tambay=reggae,fiesta=fiesta,garahe=garage)
for k in sys.argv[2:] or A:A[k]()
