"""Blender source for the traffic and the Philippine street set. usage: python build_street.py <models dir> [preview.png]
Writes street.json: quantised meshes, one material table. Wheels are tagged so the game can roll and steer them."""
import os,sys,re,json,base64,math,random
import numpy as np
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'build_models.py')).read()
exec(compile(src[:src.index('def jeepney():')],'build_models_head','exec'))
P.update(glassc=((.018,.026,.032),.35,.06),black=((.022,.023,.026),.0,.55),alu=((.56,.57,.59),.85,.3),tyre=((.028,.028,.03),0,.92),amberL=((.75,.3,.04),0,.3),amberR=((.75,.3,.04),0,.3),plate=((.82,.83,.8),0,.5),
 jean=((.09,.12,.2),0,.9),sk=((.42,.25,.15),0,.7),hv=((.13,.13,.14),0,.4),box=((.16,.34,.2),0,.6),mono=((.83,.82,.78),0,.45),monor=((.5,.1,.08),0,.5),monob=((.1,.2,.36),0,.5),gi=((.47,.47,.45),.55,.5),rust=((.33,.19,.12),.2,.8),chb=((.45,.44,.41),0,.95),mort=((.33,.32,.3),0,.95),
 food1=((.5,.25,.08),0,.6),food2=((.38,.13,.05),0,.6),food3=((.62,.42,.12),0,.6),leafy=((.13,.28,.07),0,.8),leafd=((.07,.18,.05),0,.85),mango=((.78,.5,.08),0,.5),banana=((.76,.62,.14),0,.5),pine=((.45,.32,.1),0,.8),melon=((.1,.25,.09),0,.5),coco=((.24,.34,.12),0,.7),flower=((.6,.08,.3),0,.8),tarp=((.09,.2,.38),0,.6),tarpg=((.12,.27,.2),0,.6),tarpr=((.4,.1,.08),0,.6),cream=((.72,.66,.52),0,.8),coal=((.05,.045,.04),0,1),ember=((.8,.2,.04),0,1),brown=((.2,.12,.07),0,.85),dog=((.44,.3,.17),0,.95),sack=((.62,.56,.42),0,.95),trash=((.03,.03,.035),0,.35),water=((.16,.38,.52),.1,.2),lpg=((.55,.56,.55),.3,.4),orange=((.68,.22,.05),0,.6),pinkb=((.62,.25,.33),0,.6),glow=((.95,.8,.55),0,.5))
LO=os.environ.get('LO')   # LO=1 writes street_lo.json for phones: no bevels, fewer sides
if LO:
    _b,_c,_l=B.box,B.cyl,B.lathe;import inspect
    def _wrap(f):
        g=inspect.signature(f)
        def h(*a,**k):
            q=g.bind(*a,**k)
            for n in('bev','bevel'):
                if n in q.arguments:q.arguments[n]=0
            q.apply_defaults()
            for n in('bev','bevel'):
                if n in q.arguments:q.arguments[n]=0
            for n in('seg','segs'):
                if q.arguments.get(n):q.arguments[n]=max(5,round(q.arguments[n]*.6))
            return f(*q.args,**q.kwargs)
        return h
    for _n in('box','cyl','lathe','tube'):setattr(B,_n,_wrap(getattr(B,_n)))
TAG=dict(paint=1,paint2=2,lamp=3,red=4,amberL=5,amberR=6)
MODELS={}
class Mo:
    def __init__(s,n):s.n=n;s.parts=[];s.b=B(n);MODELS[n]=s
    def wheel(s,x,y,r,w,kind,front,out):   # one road wheel, axle on X
        b=B('w');h=w/2
        b.lathe((x,y,r),[(-h*.8,r*.6),(-h,r*.8),(-h*.85,r*.96),(0,r),(h*.85,r*.96),(h,r*.8),(h*.8,r*.62)],'tyre',20)
        if kind=='alloy':
            b.lathe((x,y,r),[(h*.82,r*.64),(h*.95,r*.6),(h*.55,r*.54)],'alu',20,out);b.lathe((x,y,r),[(h*.3,r*.55),(h*.28,.001)],'black',12,out)
            for k in range(5):
                a=k*math.tau/5;c=Vector((x+out*h*.72,y+math.cos(a)*r*.33,r+math.sin(a)*r*.33));b.box(c,(h*.3,r*.5,r*.13),'alu',0,Matrix.Rotation(a,3,'X'))
            b.lathe((x,y,r),[(h*.95,r*.13),(h*1.0,.001)],'alu',10,out)
        else:
            b.lathe((x,y,r),[(h*.82,r*.64),(h*.9,r*.58),(h*.35,r*.5),(h*.3,r*.3),(h*.75,r*.22),(h*.8,.001)],'gi' if kind=='steel' else 'black',18,out)
            for k in range(5):
                a=k*math.tau/5;b.box((x+out*h*.36,y+math.cos(a)*r*.4,r+math.sin(a)*r*.4),(.03,.045,.045),'black')
        s.parts.append((b,(1 if front else 2,r,-y,x)));return s
def cr(a,b,c,d,t):return .5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
def body(m,st,kinds,wy,wr,ww,rim='alloy',grille=1,sub=3,paint='paint',under='black'):
    """st: rear->front (y, half width, z sill, z belt, z roof, roof half width); kinds per gap: b body, g side glass, p pillar, w raked glass"""
    b=m.b;bm=b.bm;F=[];K=[]
    for i in range(len(st)-1):
        k=kinds[i];A=st[max(0,i-1)] if i and kinds[i-1]!='x' else st[i];D=st[min(len(st)-1,i+2)];n=1 if k=='p' else sub
        for j in range(n):
            t=j/n;q=[cr(A[c],st[i][c],st[i+1][c],D[c],t) for c in range(6)];q[0]=st[i][0]+(st[i+1][0]-st[i][0])*t
            for c in(3,4):lo,hi=sorted((st[i][c],st[i+1][c]));q[c]=min(max(q[c],lo-.02),hi+.02)
            F.append(q);K.append(k)
    F.append(st[-1])
    def sec(q):
        y,w,z0,zb,zr,rw=q;c=max(0,zr-zb);d=zb-z0;f=min(1,c/.25)
        L=[(w*.8,z0),(w*.95,z0+.03),(w*.985,z0+d*.22),(w,z0+d*.5),(w*.985,z0+d*.72),(w*.992,z0+d*.8),(w*.955,zb-.015),(w*.93+0*f,zb+.004)]
        a=w*.915;L+=[(a+(rw-a)*.0+(-.0),zb+.02*f+.006),(a+(rw*1.04-a)*(1 if f>.02 else .25),zb+(c*.86 if f>.02 else .012)),(rw*.95 if f>.02 else w*.66,zb+(c*.965 if f>.02 else .022)),(rw*.55 if f>.02 else w*.4,zb+(c if f>.02 else .034)),(0,zb+(c+.012*f if f>.02 else .04))]
        return L
    V=[]
    for q in F:
        L=sec(q);V.append([bm.verts.new((x,q[0],z)) for x,z in L]+[bm.verts.new((-x,q[0],z)) for x,z in L[-2::-1]])
    n=len(V[0]);pa=[];gl=[];bl=[]
    for i in range(len(V)-1):
        k=K[i]
        for j in range(n-1):
            jj=min(j,n-2-j);f=bm.faces.new((V[i][j],V[i][j+1],V[i+1][j+1],V[i+1][j]))
            if jj==0 or jj==1:(bl if under else pa).append(f)
            elif k=='g' and jj==8:gl.append(f)
            elif k=='w' and jj in(8,9,10,11):gl.append(f)
            else:pa.append(f)
        bl.append(bm.faces.new((V[i][n-1],V[i][0],V[i+1][0],V[i+1][n-1])))
    pa.append(bm.faces.new(V[0]));pa.append(bm.faces.new(V[-1][::-1]))
    b._f(pa,paint,True);b._f(gl,'glassc',True);b._f(bl,under,True)
    for f in pa[-2:]:f.smooth=False
    def half(y,z=None):
        for a,c in zip(F,F[1:]):
            if a[0]<=y<=c[0]:t=(y-a[0])/((c[0]-a[0])or 1);return a[1]+(c[1]-a[1])*t
        return F[0][1] if y<F[0][0] else F[-1][1]
    for iy,y in enumerate(wy):
        w=half(y)
        for s in(-1,1):   # dark well, body-colour lip, wheel
            b.cyl((s*(w-.32),y,wr*1.02),(s*(w+.004),y,wr*1.02),wr*1.17,'black',22)
            pts=[(s*(w+.004),y+math.cos(a)*wr*1.2,wr*1.02+math.sin(a)*wr*1.2) for a in[math.pi*(k/12*1.16-.08) for k in range(13)]];b.tube(pts,.022,paint if paint!='white' else 'white',5)
            m.wheel(s*(w-ww/2+.012),y,wr,ww,rim,iy==0,s)
    return half,F
def seams(m,half,ys,z0,z1,s=.006):
    for y in ys:
        w=half(y)
        for q in(-1,1):m.b.box((q*(w-.004),y,(z0+z1)/2),(.02,.012,z1-z0),'black')
def handle(m,half,ys,z):
    for y in ys:
        for q in(-1,1):m.b.box((q*(half(y)+.004),y,z),(.03,.15,.03),'alu',.008)
def face(m,y,w,zl,lw,lh,gz,gw,gh,grille='black',rake=0):
    b=m.b
    for s in(-1,1):
        b.box((s*(w-lw/2),y-.05,zl),(lw+.05,.16,lh+.05),'black',.03);b.box((s*(w-lw/2),y-.02,zl),(lw,.14,lh),'lamp',.035);b.box((s*(w-.04),y-.09,zl-.01),(.07,.18,lh*.7),'amberL' if s<0 else 'amberR',.02);b.cyl((s*(w-.12),y,gz-gh*.62),(s*(w-.12),y+.03,gz-gh*.62),.055,'lamp',10)
    b.box((0,y+.0,gz),(gw,.08,gh),'black',.02)
    for k in range(3):b.box((0,y+.045,gz-gh*.32+k*gh*.32),(gw*.94,.02,.022),'alu')
    b.box((0,y+.055,gz+gh*.05),(.13,.03,.1),'alu',.02);b.box((0,y+.03,gz-gh*.95),(gw*1.35,.09,gh*.5),'black',.02);b.box((0,y+.085,gz-gh*.9),(.4,.015,.14),'plate')
def tail(m,y,w,z,lw,lh,pz):
    b=m.b
    for s in(-1,1):b.box((s*(w-lw/2+.01),y+.03,z),(lw,.12,lh),'red',.025);b.box((s*(w-lw/2+.01),y+.022,z-lh*.36),(lw*.8,.12,lh*.22),'amberL' if s<0 else 'amberR',.01)
    b.box((0,y-.012,pz),(.4,.015,.14),'plate');b.box((0,y-.01,pz-.24),(w*1.5,.07,.13),'black',.02)
def mirrors(m,half,y,z,p='paint'):
    for s in(-1,1):m.b.box((s*(half(y)+.1),y,z),(.17,.11,.12),p,.035);m.b.box((s*(half(y)+.1),y-.056,z),(.13,.01,.085),'glassc')
def cars():
    SED=[(-2.12,.74,.38,.84,.84,.5),(-2.02,.83,.3,1.0,1.0,.56),(-1.6,.85,.24,1.03,1.05,.58),(-.98,.86,.22,1.0,1.4,.57),(-.86,.86,.22,.99,1.42,.58),(-.12,.86,.22,.965,1.475,.6),(-.03,.86,.22,.96,1.475,.6),(.55,.86,.22,.945,1.4,.58),(1.32,.85,.23,.93,.95,.58),(1.8,.82,.26,.84,.84,.5),(2.08,.74,.32,.7,.7,.45),(2.16,.66,.36,.58,.58,.4)]
    def sedan(n,paint='paint',extra=None):
        m=Mo(n);h,F=body(m,SED,'bbwpgpgwbbb',(1.33,-1.28),.315,.2,paint=paint);seams(m,h,(-.92,-.08,.95),.36,.93);handle(m,h,(-.72,.2),.82);mirrors(m,h,.72,1.0,paint)
        face(m,2.1,.74,.67,.36,.13,.5,.7,.16);tail(m,-2.12,.8,.86,.34,.17,.66)
        if extra:extra(m.b)
    sedan('sedan')
    def tx(b):b.box((0,-.05,1.53),(.62,.2,.12),'plate',.03);b.box((0,-.05,1.53),(.4,.206,.07),'black')
    sedan('taxi','white',tx)
    HAT=[(-1.72,.72,.38,.9,.9,.5),(-1.68,.79,.3,1.02,1.3,.56),(-1.5,.81,.26,1.02,1.46,.58),(-1.05,.82,.24,1.0,1.5,.6),(-.95,.82,.24,1.0,1.505,.6),(-.15,.82,.24,.97,1.52,.61),(-.05,.82,.24,.965,1.52,.61),(.5,.82,.24,.95,1.45,.59),(1.18,.81,.25,.94,.97,.55),(1.55,.78,.28,.86,.86,.5),(1.78,.7,.34,.72,.72,.42),(1.84,.62,.38,.6,.6,.38)]
    m=Mo('hatch');h,F=body(m,HAT,'wgpgpgpwbbb'[:0]+'wbpgpgwwbbb'.replace('ww','pw')[:11],(1.14,-1.12),.29,.18);seams(m,h,(-.98,-.1,.8),.36,.93);handle(m,h,(-.75,.12),.84);mirrors(m,h,.62,1.0);face(m,1.79,.7,.72,.33,.16,.55,.6,.16);tail(m,-1.73,.77,.9,.2,.26,.68)
    SUV=[(-2.25,.8,.46,1.0,1.0,.6),(-2.2,.88,.42,1.12,1.5,.64),(-2.0,.9,.4,1.12,1.74,.68),(-1.35,.91,.38,1.1,1.8,.7),(-1.24,.91,.38,1.1,1.8,.7),(-.28,.91,.38,1.08,1.81,.7),(-.17,.91,.38,1.08,1.81,.7),(.55,.91,.38,1.07,1.72,.68),(1.2,.9,.39,1.06,1.1,.64),(1.85,.88,.42,1.0,1.0,.6),(2.18,.82,.46,.86,.86,.52),(2.27,.75,.5,.74,.74,.5)]
    m=Mo('suv');h,F=body(m,SUV,'wbgpgpgwbbb',(1.42,-1.36),.38,.25);seams(m,h,(-1.3,-.22,.9),.5,1.05);handle(m,h,(-1.0,.1),.95);mirrors(m,h,.78,1.14);face(m,2.2,.84,.86,.36,.17,.7,.9,.26);tail(m,-2.25,.86,1.02,.24,.26,.8)
    for s in(-1,1):m.b.tube([(s*.6,-1.9,1.82),(s*.6,-1.8,1.87),(s*.6,.2,1.87),(s*.6,.3,1.8)],.022,'alu',6);m.b.box((s*.9,.03,.42),(.16,1.7,.05),'black',.02)
    VAN=[(-2.42,.8,.42,1.05,1.05,.7),(-2.38,.87,.36,1.12,1.7,.76),(-2.24,.88,.34,1.12,2.0,.78),(-1.3,.88,.33,1.1,2.07,.79),(-1.2,.88,.33,1.1,2.07,.79),(-.2,.88,.33,1.08,2.07,.79),(-.1,.88,.33,1.08,2.07,.79),(.75,.88,.33,1.06,2.05,.78),(.85,.88,.33,1.06,2.04,.78),(1.45,.87,.34,1.04,1.86,.76),(2.05,.85,.36,1.02,1.08,.7),(2.32,.78,.42,.84,.84,.6),(2.4,.7,.46,.7,.7,.55)]
    m=Mo('van');h,F=body(m,VAN,'wbgpgpgpgwbb',(1.62,-1.42),.33,.2,'steel');seams(m,h,(-1.25,-.15,.8),.45,2.0);handle(m,h,(.95,),1.0);mirrors(m,h,1.55,1.2,'black');face(m,2.34,.8,.86,.34,.2,.72,.8,.16);tail(m,-2.43,.84,1.0,.16,.4,.72)
    # L300 FB: cab plus open-sided body, the workhorse of every palengke
    FB=[(.35,.8,.42,1.0,1.0,.7),(.4,.82,.38,1.05,1.84,.7),(.5,.82,.36,1.05,1.9,.72),(1.0,.82,.36,1.04,1.9,.72),(1.12,.82,.36,1.04,1.88,.72),(1.45,.82,.36,1.03,1.75,.7),(1.98,.8,.38,1.0,1.04,.66),(2.15,.76,.42,.86,.86,.6),(2.22,.7,.46,.72,.72,.55)]
    m=Mo('fb');h,F=body(m,FB,'bppgpwbb',(1.5,-1.25),.31,.19,'steel');mirrors(m,h,1.5,1.2,'black');face(m,2.16,.76,.8,.28,.18,.66,.8,.16);b=m.b
    b.box((0,-1.05,.62),(1.62,2.75,.1),'black');b.box((0,-1.05,1.0),(1.66,2.75,.7),'gi',.02);b.box((0,-1.05,1.98),(1.72,2.85,.07),'gi',.03)
    for s in(-1,1):
        for y in(-2.36,-1.5,-.6,.26):b.box((s*.8,y,1.65),(.05,.06,.66),'gi')
        b.box((s*.835,-1.05,1.02),(.01,2.6,.05),'paint');b.box((s*.7,-2.44,.72),(.2,.04,.12),'red')
        for k in range(3):b.box((s*.836,-1.05,.76+k*.2),(.012,2.6,.012),'black')
    b.box((0,-1.2,1.5),(1.45,2.2,.34),'sack',.08);b.box((.2,-.7,1.72),(.8,.9,.2),'tarpg',.05);b.box((0,-2.45,.95),(.4,.02,.14),'plate')
    # six-wheel truck (elf) with a load bed
    TK=[(1.2,.92,.6,1.25,1.25,.75),(1.25,.95,.55,1.32,2.2,.8),(1.4,.96,.54,1.32,2.32,.84),(1.95,.96,.54,1.3,2.33,.84),(2.08,.96,.54,1.3,2.32,.84),(2.5,.95,.54,1.28,2.15,.82),(2.95,.93,.56,1.24,1.3,.78),(3.1,.88,.6,1.0,1.0,.7),(3.16,.82,.64,.84,.84,.66)]
    m=Mo('truck');h,F=body(m,TK,'bppgpwbb',(2.25,),.42,.24,'steel');mirrors(m,h,2.6,1.55,'black');face(m,3.1,.88,.95,.3,.18,.82,.8,.18);b=m.b
    for s in(-1,1):
        b.box((s*.42,-.6,.72),(.1,4.6,.18),'black');m.wheel(s*.82,-1.75,.42,.42,'steel',False,s)
        for k in range(8):b.box((s*1.06,-3.05+k*.56,1.5),(.05,.09,1.1),'rust')
        for k in range(4):b.box((s*1.04,-1.1,1.02+k*.29),(.04,4.2,.2),'paint2')
        b.box((s*.85,-3.24,.86),(.26,.05,.13),'red')
    b.box((0,-1.1,.92),(2.1,4.25,.1),'brown');b.box((0,1.0,1.55),(2.08,.06,1.3),'paint2');b.box((0,-3.2,1.4),(2.08,.06,.9),'paint2')
    for i in range(16):b.sph((-.75+(i%4)*.5,-2.8+(i//4)*1.05,1.5+random.random()*.12),.36,'sack',(.8,1.25,.55),8,6)
    b.box((0,-3.24,.72),(.42,.02,.15),'plate')
    # provincial / city bus
    m=Mo('bus');b=m.b;W=1.25
    def ring(y,ins=0,z1=3.12):return[(W-ins,y,.42+ins*.4),(W-ins,y,1.4),(W-ins-.02,y,2.6),(W-ins-.1,y,z1-.14-ins*.6),(W-ins-.3,y,z1-ins*.6),(0,y,z1+.04-ins*.6)]
    rows=[(-5.4,.16),(-5.3,.03),(-5.1,0),(4.9,0),(5.2,.04),(5.38,.12)];V=[]
    for y,i in rows:r=ring(y,i);V.append(r+[(-x,q,z) for x,q,z in r[-2::-1]])
    b.grid(V,'paint');bm=b.bm
    for e in(V[0],V[-1]):b._f([bm.faces.new([bm.verts.new(p) for p in e])],'paint')
    b.box((0,0,.42),(2.4,10.4,.1),'black')
    for s in(-1,1):
        b.box((s*1.252,-.15,2.12),(.02,9.7,.86),'glassc')
        for i in range(9):b.box((s*1.262,-4.95+i*1.2,2.12),(.02,.07,.9),'black')
        b.box((s*1.256,0,1.3),(.02,10.2,.3),'paint2');b.box((s*1.258,0,1.1),(.02,10.2,.05),'plate');b.box((s*1.256,0,.62),(.02,10.2,.26),'black')
        for y in(3.35,-3.1):b.cyl((s*.8,y,.5),(s*1.262,y,.5),.6,'black',24);m.wheel(s*1.1,y,.5,.3,'steel',y>0,s)
        b.box((s*1.45,5.3,2.35),(.1,.18,.42),'black',.03);b.tube([(s*1.1,5.3,2.9),(s*1.45,5.36,2.85),(s*1.45,5.3,2.55)],.02,'black',5)
        b.box((s*.92,5.4,.86),(.42,.08,.2),'lamp',.03);b.box((s*1.16,5.36,.86),(.1,.1,.18),'amberL' if s<0 else 'amberR',.02);b.box((s*1.0,-5.42,1.1),(.2,.05,.5),'red',.02)
    b.box((1.262,4.4,1.55),(.02,.8,2.1),'glassc');b.box((0,5.36,2.05),(2.2,.12,1.15),'glassc',.05);b.box((0,5.44,2.05),(.05,.02,1.1),'black');b.box((0,5.36,2.83),(1.7,.1,.24),'black',.02);b.box((0,5.4,.62),(2.3,.1,.26),'black',.03);b.box((0,5.46,.62),(.44,.02,.15),'plate');b.box((0,-5.42,2.2),(1.9,.04,.8),'glassc');b.box((0,-5.43,.85),(1.2,.03,.5),'black');b.box((0,-2.5,3.22),(1.5,2.0,.2),'gi',.05)
    # modern (class 2) jeepney
    m=Mo('modernjeep');b=m.b;W=1.08
    def ring2(y,i,z1=2.72):return[(W-i,y,.42+i*.4),(W-i,y,1.3),(W-i-.03,y,2.3),(W-i-.12,y,z1-.12-i*.5),(W-i-.3,y,z1-i*.5),(0,y,z1+.03-i*.5)]
    V=[]
    for y,i in[(-3.3,.12),(-3.22,.02),(-3.0,0),(2.5,0),(2.95,.02),(3.2,.08),(3.28,.16)]:r=ring2(y,i);V.append(r+[(-x,q,z) for x,q,z in r[-2::-1]])
    b.grid(V,'paint')
    for e in(V[0],V[-1]):b._f([b.bm.faces.new([b.bm.verts.new(p) for p in e])],'paint')
    b.box((0,0,.42),(2.05,6.3,.1),'black')
    for s in(-1,1):
        b.box((s*1.082,-.35,1.82),(.02,5.2,.82),'glassc')
        for i in range(5):b.box((s*1.09,-2.9+i*1.28,1.82),(.02,.07,.86),'black')
        b.box((s*1.086,-.1,1.12),(.02,6.0,.2),'paint2');b.box((s*1.086,-.1,.55),(.02,6.1,.2),'black')
        for y in(2.1,-2.0):b.cyl((s*.7,y,.4),(s*1.092,y,.4),.48,'black',22);m.wheel(s*.95,y,.4,.24,'steel',y>0,s)
        b.box((s*.8,3.29,.82),(.36,.06,.18),'lamp',.03);b.box((s*1.0,3.24,.82),(.08,.1,.16),'amberL' if s<0 else 'amberR',.02);b.box((s*.92,-3.32,1.0),(.16,.04,.4),'red',.02);b.box((s*1.26,2.95,1.75),(.09,.15,.32),'black',.03);b.tube([(s*1.0,2.95,2.15),(s*1.26,2.95,2.05),(s*1.26,2.95,1.85)],.016,'black',5)
    b.box((1.092,1.9,1.4),(.02,.75,1.75),'glassc');b.box((0,3.25,1.72),(1.86,.1,.95),'glassc',.05);b.box((0,3.24,2.4),(1.4,.08,.2),'black',.02);b.box((0,3.3,.55),(1.9,.08,.22),'black',.03);b.box((0,3.35,.55),(.4,.02,.14),'plate');b.box((0,-3.32,1.85),(1.5,.03,.75),'glassc');b.box((0,-.6,2.82),(1.3,1.6,.18),'gi',.05)
    # motorcycles
    def bike(m,rider=1,box=0,dx=0):
        b=m.b;X=lambda x,y,z:(x+dx,y,z)
        for y,f in((.63,1),(-.6,0)):
            w=B('w');w.lathe((dx,y,.285),[(-.045,.2),(-.05,.25),(0,.287),(.05,.25),(.045,.2)],'tyre',20)
            for o in(-1,1):w.lathe((dx,y,.285),[(.03,.215),(.035,.2),(.02,.19)],'alu',18,o)
            w.lathe((dx,y,.285),[(-.05,.04),(.05,.04)],'alu',8)
            for k in range(6):a=k*math.tau/6;w.cyl((dx,y+math.cos(a)*.03,.285+math.sin(a)*.03),(dx,y+math.cos(a)*.2,.285+math.sin(a)*.2),.012,'black',4)
            m.parts.append((w,(1 if f else 2,.285,-y,dx)))
        b.tube([X(0,.5,.62),X(0,.28,.5),X(0,-.02,.42),X(0,-.35,.6),X(0,-.7,.78)],.075,'paint',8);b.box(X(0,.02,.36),(.24,.34,.26),'black',.05);b.box(X(0,-.5,.66),(.2,.5,.16),'paint',.06);b.box(X(0,-.32,.79),(.25,.78,.09),'black',.04)
        for s in(-1,1):b.tube([X(s*.055,.62,.29),X(s*.06,.5,.72),X(s*.05,.42,.98)],.022,'alu',6);b.tube([X(s*.06,-.6,.3),X(s*.09,-.45,.62)],.022,'black',6);b.box(X(s*.12,.45,.62),(.05,.26,.34),'paint',.04,Matrix.Rotation(.25,3,'X'))
        b.tube([X(-.34,.3,1.03),X(-.14,.4,1.04),X(.14,.4,1.04),X(.34,.3,1.03)],.014,'black',6);b.box(X(0,.5,.93),(.2,.14,.18),'paint',.05);b.box(X(0,.57,.92),(.13,.04,.1),'lamp',.02);b.box(X(0,.64,.56),(.1,.34,.03),'paint',.01)
        for s in(-1,1):b.tube([X(s*.2,.38,1.05),X(s*.27,.36,1.2)],.008,'black',4);b.box(X(s*.28,.36,1.23),(.11,.02,.07),'black',.01);b.cyl(X(s*.13,-.78,.72),X(s*.13,-.8,.72),.025,'amberL' if s<0 else 'amberR',8)
        b.box(X(0,-.77,.76),(.12,.06,.07),'red',.02);b.box(X(0,-.8,.6),(.18,.015,.1),'plate');b.tube([X(.1,.1,.24),X(.14,-.2,.26),X(.16,-.65,.36)],.032,'alu',7)
        if box:b.box(X(0,-.68,1.08),(.46,.46,.44),'box',.03);b.box(X(0,-.68,1.31),(.48,.48,.03),'black',.01)
        if rider:
            cl='paint2'
            b.sph(X(0,-.13,.92),.17,'jean',(1.05,1.0,.75),12,8);b.sph(X(0,-.1,1.14),.18,cl,(1.0,.72,1.35),14,10);b.sph(X(0,-.04,1.33),.18,cl,(1.18,.66,.62),14,8);b.cyl(X(0,-.0,1.4),X(0,.02,1.5),.055,'sk',8)
            b.sph(X(0,.03,1.6),.145,'hv',(.95,1.12,1.05),14,10);b.sph(X(0,.085,1.6),.118,'glassc',(1.0,1.0,.62),12,8)
            for s in(-1,1):
                b.tube([X(s*.19,-.04,1.35),X(s*.29,.08,1.18),X(s*.29,.2,1.12)],.05,cl,8);b.tube([X(s*.29,.18,1.12),X(s*.3,.3,1.06)],.036,'sk',7);b.sph(X(s*.3,.32,1.05),.045,'sk',u=8,v=6)
                b.tube([X(s*.09,-.12,.9),X(s*.17,.12,.84),X(s*.18,.27,.77)],.075,'jean',8);b.tube([X(s*.18,.27,.77),X(s*.16,.16,.5),X(s*.15,.06,.32)],.055,'jean',8);b.box(X(s*.15,.12,.26),(.09,.25,.08),'black',.03)
    m=Mo('moto');bike(m);m=Mo('motobox');bike(m,1,1);m=Mo('motopark');bike(m,0)
    # Philippine tricycle: sidecar on the right, shared roof, rounded nose
    def trike(n,r):
        m=Mo(n);bike(m,r,0,-.42);b=m.b
        prof=[(-.85,.3),(-.9,.62),(-.88,1.0),(.62,1.0),(.86,.8),(.98,.52),(.92,.3)];b.prism(prof,.06,1.16,'paint2')
        for x in(.05,1.17):b.prism([(y*1.0,z) for y,z in prof],x-.012,x+.012,'paint')
        b.box((.61,.0,.34),(1.16,1.9,.05),'alu',.02);b.tube([(.1,.98,.44),(.61,1.1,.44),(1.12,.98,.44)],.022,'chrome',6);b.box((.61,-.35,1.0),(.98,.5,.08),'seat',.03);b.box((.61,-.62,1.24),(.98,.09,.5),'seat',.04)
        roof=[[(x,y,1.86+.10*math.cos((x-.35)/.95*1.3)-.05*(abs(y)/1.0)**3) for y in(-1.05,-.6,0,.6,.95,1.12)] for x in(-.72,-.4,.0,.4,.8,1.24)];b.grid(roof,'paint');b.grid([[(x,y,z-.03) for x,y,z in r_] for r_ in roof],'black')
        for x,y in((.08,.82),(1.15,.82),(.08,-.86),(1.15,-.86),(-.62,-.82)):b.cyl((x,y,.9 if x>0 else .7),(x,y,1.9),.018,'chrome',6)
        b.quad([(.1,.84,1.0),(1.13,.84,1.0),(1.13,.8,1.7),(.1,.8,1.7)],'glassc');b.box((.61,.99,.62),(.34,.03,.12),'lamp',.02);b.box((.61,.93,.86),(.7,.02,.12),'plate');b.box((1.0,-.9,.6),(.12,.03,.1),'red')
        w=B('w');w.lathe((1.26,-.12,.27),[(-.045,.17),(-.05,.23),(0,.27),(.05,.23),(.045,.17)],'tyre',18);w.lathe((1.26,-.12,.27),[(.03,.18),(.04,.03),(.04,.001)],'alu',14);m.parts.append((w,(2,.27,.12,1.26)))
        b.tube([(1.26,.2,.45),(1.26,.02,.58),(1.26,-.24,.58),(1.26,-.42,.45)],.03,'paint',6)
        if r:   # sakay
            b.sph((.62,-.35,1.32),.17,'cloth' if 0 else 'cream',(1.05,.7,1.4),12,8);b.sph((.62,-.33,1.62),.105,'sk',(1,1.05,1.15),10,8);b.sph((.62,-.36,1.66),.112,'hair',(1.02,1.0,.95),10,8)
    trike('tricycle',1);trike('trikepark',0)
# ------------------------------------------------------------------ the street
def chair(b,x,y,a=0,m='mono',z0=0):
    R=Matrix.Rotation(a,3,'Z')
    def T(p):v=R@Vector(p);return(v.x+x,v.y+y,v.z+z0)
    b.box(T((0,0,.43)),(.42,.42,.035),m,.01,R);b.box(T((0,-.2,.68)),(.4,.03,.4),m,.012,R)
    for u in(-.18,.18):
        for v in(-.18,.18):b.cyl(T((u*1.1,v*1.1,0)),T((u,v,.43)),.02,m,5)
def table(b,x,y,m='mono',r=.42,z0=0):
    b.box((x,y,z0+.72),(r*2,r*2,.04),m,.02)
    for u in(-1,1):
        for v in(-1,1):b.cyl((x+u*r*.85,y+v*r*.85,z0),(x+u*r*.8,y+v*r*.8,z0+.72),.025,m,5)
def umbrella(b,x,y,z=2.35,r=1.25,c=('tarpr','cream')):
    b.cyl((x,y,0),(x,y,z+.1),.022,'alu',6);n=8
    for k in range(n):
        a,c2=k*math.tau/n,(k+1)*math.tau/n;A=(x+math.cos(a)*r,y+math.sin(a)*r,z-.42);D=(x+math.cos(c2)*r,y+math.sin(c2)*r,z-.42);M1=(x+math.cos(a)*r*.55,y+math.sin(a)*r*.55,z-.13);M2=(x+math.cos(c2)*r*.55,y+math.sin(c2)*r*.55,z-.13);mt=c[k%2]
        b.quad([A,D,M2,M1],mt);f=b.bm.faces.new([b.bm.verts.new(p) for p in(M1,M2,(x,y,z+.05))]);b._f([f],mt);b.quad([(A[0],A[1],A[2]-.13),(D[0],D[1],D[2]-.13),D,A],mt)
def pot(b,x,y,z,r,food):
    b.lathe((0,0,0),[(0,0)]*2,'gi',3) if 0 else None
    b.cyl((x,y,z),(x,y,z+r*.75),r*.92,'gi',14,r,True);b.cyl((x,y,z+r*.7),(x,y,z+r*.79),r*.88,food,14);
    for s in(-1,1):b.box((x+s*r*1.05,y,z+r*.6),(.06,.09,.02),'black')
def sheetroof(b,x0,x1,y0,y1,z0,z1,m='gi',step=.14):   # corrugated GI, high at y0, low at y1
    n=int((x1-x0)/step*2);b.grid([[(x0+(x1-x0)*i/n,y,z+(.022 if i%2 else -.022)) for y,z in((y0,z0),((y0+y1)/2,(z0+z1)/2),(y1,z1))] for i in range(n+1)],m,False)
def leafblade(b,p,d,L,w,m,droop=.5,seg=4):
    p=Vector(p);d=Vector(d).normalized();u=Vector((-d.y,d.x,0)).normalized();pr=[p-u*.03,p,p+u*.03]
    for k in range(1,seg+1):
        t=k/seg;c=p+Vector((d.x,d.y,0))*L*t*(1-.2*t*droop)+Vector((0,0,d.z*L*t-droop*L*t*t));ww=w*math.sin(math.pi*min(1,.12+t*.86));q=[c-u*ww+Vector((0,0,-ww*.35)),c,c+u*ww+Vector((0,0,-ww*.35))];b.quad([pr[0],pr[1],q[1],q[0]],m);b.quad([pr[1],pr[2],q[2],q[1]],m);pr=q
def bananaplant(b,x,y,h=2.2,n=8,sc=1):
    b.cyl((x,y,0),(x+.06,y,h),.13*sc,'leafy',8,.09*sc)
    for k in range(n):a=k*2.4;leafblade(b,(x+.06,y,h-.1),(math.cos(a),math.sin(a),.75+.25*math.sin(k*1.7)),1.75*sc,.27*sc,('leafy','leafd')[k%2],.62)
def bush(b,x,y,z,r,m='leafy',fl=None,n=16):
    for k in range(n):
        a=k*2.4;q=r*(.35+.6*random.random());c=Vector((x+math.cos(a)*q,y+math.sin(a)*q*.8,z+r*(.35+.7*random.random())));N=Vector((math.cos(a),math.sin(a),.6)).normalized();t=N.cross(Vector((0,0,1))).normalized();v=N.cross(t);s=r*.33;b.quad([c-t*s-v*s,c+t*s-v*s*.6,c+t*s*.8+v*s,c-t*s*.7+v*s],(m if k%3 else 'leafd') if not(fl and k%2) else fl)
def bench(b,x,y,L=1.4,m='brown'):
    b.box((x,y,.42),(L,.26,.04),m)
    for s in(-1,1):b.box((x+s*L*.42,y,.2),(.05,.22,.4),m)
def person(b,x,y,a,top='cream',bot='jean',sit=0,apron=None,z=0):
    R=Matrix.Rotation(a,3,'Z');T=lambda p:tuple(R@Vector(p)+Vector((x,y,z-(.36 if sit else 0))))
    b.sph(T((0,0,1.24)),.17,top,(1.0,.72,1.5),12,8);b.sph(T((0,0,1.42)),.18,top,(1.08,.62,.55),12,8);b.sph(T((0,0,.97)),.17,bot,(1.0,.85,.8),12,8);b.cyl(T((0,0,1.48)),T((0,.01,1.58)),.05,'sk',8);b.sph(T((0,.02,1.68)),.105,'sk',(.92,1.05,1.18),12,8);b.sph(T((0,-.015,1.73)),.115,'hair',(.98,1.0,1.0),12,8)
    for s in(-1,1):
        b.tube([T((s*.19,0,1.42)),T((s*.25,.05,1.2)),T((s*.17,.28,1.12))],.042,'sk',7);b.sph(T((s*.18,.02,1.4)),.075,top,u=8,v=6)
        if sit:b.tube([T((s*.09,0,.95)),T((s*.1,.4,.92)),T((s*.1,.42,.45))],.07,bot,7);b.box(T((s*.1,.48,.41)),(.09,.22,.07),'black',.02,R)
        else:b.tube([T((s*.085,0,.95)),T((s*.09,.02,.5)),T((s*.09,0,.08))],.07,bot,7);b.box(T((s*.09,.05,.045)),(.09,.24,.08),'black',.02,R)
    if apron:b.box(T((0,.135,1.1)),(.27,.02,.62),apron,.005,R)
def street():
    def one(n,f):
        m=Mo(n);f(m.b)
    def pole(b):
        b.cyl((0,0,0),(0,0,9.4),.17,'conc',10,.1);b.box((0,0,8.9),(.09,2.0,.11),'gi');b.box((0,0,8.0),(.09,1.5,.11),'gi')
        for x in(-.88,-.42,.42,.88):b.cyl((0,x,8.95),(0,x,9.18),.05,'brown',8)
        b.cyl((.42,.02,6.6),(.42,.02,7.55),.27,'gi',14);b.cyl((.42,.02,7.55),(.42,.02,7.6),.29,'gi',14)
        for k in range(3):b.cyl((.3+.12*k,.02,7.6),(.3+.12*k,.02,7.8),.03,'brown',6)
        for k in range(7):  # meter cluster
            q=(-.2+(k%3)*.2,.22,1.8+(k//3)*.36);b.box(q,(.16,.1,.24),'gi',.01);b.cyl((q[0],.27,q[2]+.04),(q[0],.32,q[2]+.04),.06,'glassc',10)
        for k in range(9):   # looped telco cable coils
            r=.2+.05*(k%4);z=5.4+.13*(k%5);a=k*.8;b.tube([(math.cos(a)*.16+math.cos(t)*r*math.sin(a),math.sin(a)*.16-math.cos(t)*r*math.cos(a),z-.2+math.sin(t)*r) for t in[j*math.tau/10 for j in range(10)]],.013,'black',4,True)
        b.tube([(0,0,7.2),(0,1.0,7.65),(0,1.9,7.7)],.035,'gi',6);b.box((0,2.1,7.66),(.17,.55,.09),'black',.03);b.box((0,2.12,7.605),(.12,.4,.02),'lamp');b.box((0,.185,3.0),(.34,.01,.5),'cream');b.box((0,.183,1.35),(.3,.01,.36),'tarpr');b.cyl((0,0,0),(0,0,1.1),.185,'black',10,.18);b.cyl((0,0,.4),(0,0,.7),.187,'banana',10,.184)
    one('pole',pole)
    def fishball(b):
        b.box((0,0,.82),(1.5,.72,.42),'tarpr',.02);b.box((0,0,1.05),(1.56,.78,.05),'gi',.01);b.cyl((-.35,.02,1.07),(-.35,.02,1.17),.2,'black',16,.29);b.cyl((-.35,.02,1.13),(-.35,.02,1.15),.26,'food2',16)
        for k in range(16):a=k*2.4;r=.055*math.sqrt(k);b.sph((-.35+math.cos(a)*r,.02+math.sin(a)*r,1.165),.032,('food3','orange')[k%4==0],u=6,v=5)
        for i in range(4):b.cyl((.08+i*.15,.24,1.08),(.08+i*.15,.24,1.28),.055,('food2','tarpr','food1','brown')[i],10)
        b.box((.32,-.12,1.12),(.7,.4,.1),'gi',.01)
        for k in range(24):b.sph((.05+(k%8)*.077,-.24+(k//8)*.11,1.18),.034,('orange','food3','cream')[k//8],u=6,v=5)
        for s in(-1,1):b.lathe((s*.5,-.42 if 0 else 0,.3),[(-.02,.24),(0,.3),(.02,.24)],'tyre',16);b.lathe((s*.5,0,.3),[(-.03,.05),(.03,.05)],'alu',8);b.cyl((s*.5,0,.3),(s*.5,0,.62),.02,'gi',5)
        b.tube([(-.55,-.36,.9),(-.55,-.78,.95),(.55,-.78,.95),(.55,-.36,.9)],.018,'gi',6);umbrella(b,.55,-.2,2.45,1.35,('banana','tarpr'));person(b,.05,-.75,0,'tarpg','jean',apron='cream');person(b,-.6,.85,math.pi-.2,'cream','jean');bench(b,1.55,.2,1.0)
    one('fishball',fishball)
    def ihaw(b):
        b.box((0,.1,.55),(1.5,.5,.06),'black');b.box((0,.1,.78),(1.5,.46,.26),'gi',.01);b.box((0,.1,.9),(1.42,.38,.03),'coal');
        for k in range(14):b.box((-.6+random.random()*1.2,.1+random.uniform(-.14,.14),.92),(.07,.05,.02),'ember')
        for x in(-.68,.68):
            for y in(-.08,.28):b.cyl((x,y,0),(x,y,.7),.02,'black',5)
        for k in range(17):
            x=-.62+k*.078;b.cyl((x,-.2,.985),(x,.42,.985),.006,'cream',4);b.cyl((x,-.02,.985),(x,.33,.985),.022,('food2','food1','brown')[k%3],6)
        b.box((1.5,0,.72),(1.0,.6,.05),'brown');[b.box((1.16+k*.17,.0,.78),(.13,.42,.06),('food2','food1','brown','orange')[k%4],.01) for k in range(5)]
        for x in(1.08,1.92):b.cyl((x,-.22,0),(x,-.22,.72),.02,'brown',5);b.cyl((x,.22,0),(x,.22,.72),.02,'brown',5)
        for x in(-1.0,2.2):b.cyl((x,-1.1,0),(x,-1.1,2.5),.03,'brown',6);b.cyl((x,.9,0),(x,.9,2.15),.03,'brown',6)
        b.grid([[(x,y,2.5-(y+1.1)*.17-.08*math.sin((x+1)/3.2*math.pi)) for y in(-1.15,-.4,.3,1.05)] for x in(-1.1,-.3,.6,1.4,2.3)],'tarp');person(b,.1,-.5,0,'monor','jean',apron='cream');chair(b,-.2,1.35,math.pi,'monor');chair(b,.6,1.45,math.pi+.4,'monob')
    one('ihaw',ihaw)
    def fruit(b):
        cols=['mango','banana','melon','orange','pine','coco']
        for i in range(6):
            x=-1.25+(i%3)*1.25;y=.35-(i//3)*.6;z=.62+(i//3)*.36;R=Matrix.Rotation(.38,3,'X');b.box((x,y,z),(1.18,.56,.07),'brown',0,R);b.box((x,y+.27,z+.02),(1.18,.04,.16),'brown')
            for k in range(18):
                u=-.48+(k%6)*.19;v=-.2+(k//6)*.19;r=.085 if cols[i]!='melon' else .1;p=Vector((x+u,y+v,z+.11))+Vector((0,0,v*-.4));b.sph(p,r,cols[i],(1,1.25 if i<2 else 1,1.0),7,5)
        for x in(-1.8,1.8):b.cyl((x,-.9,0),(x,-.9,2.6),.035,'brown',6);b.cyl((x,.85,0),(x,.85,2.25),.035,'brown',6);b.box((x*.98,-.1,.4),(.05,1.2,.8),'brown')
        sheetroof(b,-2.0,2.0,-1.05,1.15,2.65,2.2,'rust');b.box((0,.86,2.05),(3.6,.03,.35),'tarpg')
        for k in range(5):
            x=-1.4+k*.7;b.cyl((x,.6,2.2),(x,.6,1.95),.01,'black',4)
            for j in range(9):a=j*.7;b.cyl((x+math.cos(a)*.05,.6+math.sin(a)*.05,1.95-.05*(j//3)),(x+math.cos(a)*.13,.6+math.sin(a)*.13,1.82-.07*(j//3)),.024,'banana',5)
        person(b,.3,-1.0,0,'pinkb','jean',apron='cream')
    one('fruit',fruit)
    def buko(b):
        b.box((0,0,.72),(1.7,.85,.1),'brown');b.box((0,.4,.92),(1.7,.05,.32),'cream')
        for k in range(26):b.sph((-.72+(k%7)*.19,-.25+((k//7)%3)*.2,.86+(k//21)*.17+random.random()*.03),.115,'coco',(1,1,1.15),8,6)
        b.cyl((.62,.05,.78),(.62,.05,1.25),.19,'water',14);b.cyl((.62,.05,1.25),(.62,.05,1.3),.2,'mono',14)
        for s in(-1,1):b.lathe((s*.9,-.1,.36),[(-.02,.3),(0,.36),(.02,.3)],'tyre',18);[b.cyl((s*.9,-.1,.36),(s*.9,-.1+math.cos(a)*.31,.36+math.sin(a)*.31),.008,'alu',4) for a in[k*math.tau/8 for k in range(8)]]
        umbrella(b,-.2,-.3,2.4,1.3,('tarpg','cream'));person(b,.1,-.75,0,'cream','jean')
    one('buko',buko)
    def karin(b):   # karinderya, front faces +y; board space above the counter is filled in by the game
        b.box((0,0,.06),(6.4,5.2,.12),'conc');b.box((0,-2.5,1.5),(6.4,.14,3.0),'chb');
        for k in range(13):b.box((0,-2.42,.2*k+.12),(6.4,.01,.012),'mort')
        for s in(-1,1):b.box((s*3.13,-1.5,.7),(.14,2.0,1.3),'chb');[b.cyl((s*3.05,y,.1),(s*3.05,y,2.9-.13*(y+2.5)),.05,'brown',7) for y in(-.4,2.3)]
        sheetroof(b,-3.5,3.5,-2.8,3.0,3.15,2.42,'gi');b.box((0,2.38,2.32),(6.5,.06,.1),'brown')
        b.box((-.6,-.35,.55),(4.2,.7,.95),'cream',.01);b.box((-.6,.01,.55),(4.0,.02,.7),'tarpr');b.box((-.6,-.35,1.05),(4.3,.8,.05),'gi',.01)
        fd=['food2','food1','leafy','food3','food2','leafd','orange'];[pot(b,-2.4+i*.6,-.35,1.08,.24,fd[i]) for i in range(7)]
        b.quad([(-2.7,.02,1.12),(1.5,.02,1.12),(1.5,-.12,1.55),(-2.7,-.12,1.55)],'glassc') if 0 else b.tube([(-2.7,.02,1.5),(1.5,.02,1.5)],.015,'alu',5)
        b.box((2.35,-1.7,.55),(1.1,.7,.9),'gi',.01);pot(b,2.1,-1.7,1.0,.26,'cream');pot(b,2.65,-1.7,1.0,.2,'food1');b.cyl((2.9,-.8,.12),(2.9,-.8,.62),.17,'lpg',12);b.cyl((2.9,-.8,.62),(2.9,-.8,.78),.09,'lpg',8)
        for x,y in((-1.8,1.25),(.1,1.5),(2.0,1.2)):
            table(b,x,y,'mono',.42,.12);[chair(b,x+math.cos(a)*.72,y+math.sin(a)*.72,a+math.pi/2,('monor','monob','monor','mono')[i],.12) for i,a in enumerate((0,math.pi))];b.cyl((x,y,.86),(x,y,1.02),.04,'tarpr',8);b.cyl((x+.14,y+.1,.86),(x+.14,y+.1,.9),.1,'mono',10);b.sph((x+.14,y+.1,.9),.07,'cream',(1,1,.5),8,5)
        person(b,-1.2,-1.05,0,'pinkb','jean',apron='cream');person(b,.5,-1.05,.2,'cream','jean',apron='tarpr');person(b,-1.08,1.25,math.pi/2,'tarp','jean',sit=1,z=.12);person(b,.82,1.5,math.pi/2,'monor','jean',sit=1,z=.12);b.cyl((0,1.0,2.45),(0,1.0,2.62),.12,'black',8);b.cyl((0,1.0,2.38),(0,1.0,2.46),.07,'glow',8)
        for k in range(3):b.box((-2.85,-1.8+k*.42,.36),(.36,.36,.5),('water','water','tarpg')[k],.05)
    one('karinderya',karin)
    def fast(b):    # fast-food branch, sign faces are added by the game
        b.box((0,-4,.08),(13,12.4,.16),'conc');b.box((0,-5,2.2),(12,9,4.2),'cream',.03);b.box((0,-.42,1.65),(11.2,.14,2.7),'glassc');b.box((0,-.36,.32),(11.3,.2,.4),'paint')
        for k in range(8):b.box((-5.6+k*1.6,-.32,1.65),(.09,.12,2.7),'black')
        b.box((0,-.32,3.05),(11.3,.12,.09),'black');b.box((0,-.05,3.75),(12.3,.7,1.15),'paint',.04);b.box((0,.32,3.2),(12.32,.06,.12),'paint2');b.box((0,-5,4.5),(12.3,9.3,.35),'paint',.04)
        for s in(-1,1):b.box((s*.42,-.3,1.35),(.8,.06,2.3),'glassc');b.cyl((s*.1,-.22,1.0),(s*.1,-.22,1.6),.02,'alu',6);b.box((s*6.02,-5,1.8),(.02,7.4,1.3),'glassc')
        for k in range(5):b.cyl((-4.6+k*2.3,.1,3.02),(-4.6+k*2.3,.1,3.08),.12,'glow',10)
        for x in(-4.4,4.4):table(b,x,.95,'brown',.38,.16);chair(b,x-.7,.95,-math.pi/2,'monor',.16);chair(b,x+.7,.95,math.pi/2,'monor',.16);person(b,x-.68,.95,-math.pi/2,'cream','jean',sit=1,z=.16)
        for x in(-6.1,6.1,-2.4,2.4):b.box((x,1.7,.4),(.7,.4,.5),'gi',.03);bush(b,x,1.7,.6,.4)
        for k in range(2):b.box((-2.5+k*4.6,-6,5.0),(1.4,1.2,.9),'gi',.03)
        b.cyl((7.0,1.6,0),(7.0,1.6,6.4),.14,'gi',10);b.box((7.0,1.6,6.6),(2.3,.34,2.1),'paint',.05)
    one('fastfood',fast)
    def sari(b):
        b.box((0,-1.2,1.45),(3.6,2.5,2.9),'chb');b.box((0,.06,1.62),(2.8,.06,1.25),'black');b.box((0,.0,.55),(3.5,.12,.95),'tarpg');b.box((0,.2,1.02),(3.0,.42,.05),'brown');sheetroof(b,-2.0,2.0,-.3,1.15,2.75,2.3,'rust')
        cols=('tarpr','banana','tarpg','tarp','cream','orange','pinkb')
        for i in range(17):
            for j in range(4):b.box((-1.28+i*.16,.1,1.12+j*.3),(.12,.05,.2+.04*((i*j)%2)),cols[(i*3+j*5+(i//3))%7],.01)
        for i in range(12):   # sachets hanging in strips
            for k in range(4):b.box((-1.3+i*.235,.24,2.12-k*.13),(.13,.012,.11),cols[(i*2)%7])
        for i in range(12):b.cyl((-1.32+i*.24,.12,1.0),(-1.32+i*.24,.12,2.25),.009,'gi',4)
        for j in range(5):b.cyl((-1.4,.12,1.05+j*.28),(1.4,.12,1.05+j*.28),.009,'gi',4)
        for i in range(5):b.cyl((-1.1+i*.18,.3,1.05),(-1.1+i*.18,.3,1.26),.06,cols[i],10)
        b.box((0,.62,2.42),(3.4,.04,.44),'tarpr');bench(b,-.7,.95,1.5);person(b,-1.0,.98,0,'cream','jean',sit=1);b.box((1.45,.6,.45),(.55,.5,.9),'tarpr',.02);b.box((1.45,.86,.55),(.42,.02,.5),'glassc')
    one('sarisari',sari)
    def wall(b):    # unfinished hollow-block wall, 4 m
        b.box((0,0,1.0),(4.0,.15,2.0),'chb')
        for k in range(1,10):
            for s in(-1,1):b.box((0,s*.077,k*.2),(4,.004,.014),'mort')
        for k in range(10):
            for i in range(10):
                for s in(1,):b.box((-1.9+i*.4+(k%2)*.2,s*.077,k*.2+.1),(.012,.004,.2),'mort')
        for x in(-1.9,.0,1.9):b.box((x,0,1.08),(.2,.2,2.16),'conc');[b.cyl((x+u,v,2.1),(x+u,v,2.5),.008,'rust',4) for u in(-.06,.06) for v in(-.06,.06)]
        for x,z,w,h in((-1.3,.35,1.0,.62),(.8,.28,1.6,.5),(-.2,1.7,.8,.35)):b.box((x,.082,z),(w,.004,h),'mort')   # patchy render over the blocks
        for x,z,c in((-.62,1.36,'cream'),(-.3,1.30,'cream'),(-.62,.93,'cream'),(.62,1.42,'cream')):   # bills pasted on the wall
            b.box((x,.087,z),(.27,.004,.38),c);b.box((x,.091,z+.11),(.21,.003,.07),'brown');[b.box((x-.02,.091,z+.02-k*.05),(.17,.003,.014),'black') for k in range(3)]
        for k in range(14):b.cyl((-1.8+k*.28,.0,2.0),(-1.8+k*.28+.05*(k%3-1),.0,2.09),.012,'glassc' if k%2 else 'gi',4)   # broken glass on top
    one('chbwall',wall)
    def bwall(b):
        b.box((0,0,.9),(4.0,.16,1.8),'cream');b.box((0,0,1.84),(4.1,.26,.08),'conc');b.box((0,.085,.2),(4,.01,.4),'mort')
        for x in(-1.9,1.9):b.box((x,0,1.0),(.3,.3,2.0),'conc')
        for x in(-1.3,-.5,.4,1.3):bush(b,x,.05,1.65,.62,'leafy','flower',22)
    one('bouganwall',bwall)
    def giw(b):
        n=52;b.grid([[(-2+4*i/n,(.03 if i%2 else -.03),z) for z in(0,1,2.1)] for i in range(n+1)],'gi',False)
        for x in(-1.95,0,1.95):b.box((x,-.08,1.1),(.09,.09,2.2),'brown')
        for i in range(26):   # rust creeps up from the ground, sheet by sheet
            h=.18+.5*abs(math.sin(i*1.7)*math.cos(i*.61))+(.5 if i in(4,5,17,18,19) else 0);b.box((-1.92+i*.154,.036,h/2),(.15,.006,h),'rust')
        for x in(-.98,.98):b.box((x,.036,1.05),(.05,.006,2.1),'rust')
    one('giwall',giw)
    def ban(b):bananaplant(b,0,0,2.3,9);bananaplant(b,.8,.5,1.6,7,.8);bananaplant(b,-.6,.7,1.1,6,.6)
    one('bananas',ban)
    def pots(b):
        for i in range(6):
            x=-1.1+i*.44;h=.24+.05*(i%3);b.cyl((x,0,0),(x,0,h),.13,('rust','cream','monob','gi','tarpr','rust')[i],10,.15);bush(b,x,0,h,.24+.05*(i%2),'leafy',('flower',None,None,'orange',None,'flower')[i],11)
    one('pots',pots)
    def tubig(b):
        b.box((0,0,.12),(2.4,.8,.08),'brown')
        for i in range(18):
            x=-1+(i%6)*.4;y=-.2+((i//6)%2)*.4;z=.16+(i//12)*.42;b.cyl((x,y,z),(x,y,z+.36),.14,'water',12);b.cyl((x,y,z+.36),(x,y,z+.42),.05,'mono',8)
    one('tubig',tubig)
    def lpg(b):
        for i in range(8):
            x=-.75+(i%4)*.5;y=(i//4)*.45;c=('lpg','tarpr','tarp','orange')[(i*3)%4];b.cyl((x,y,.04),(x,y,.5),.17,c,12);b.sph((x,y,.5),.17,c,(1,1,.4),12,6);b.cyl((x,y,.55),(x,y,.72),.1,c,10)
    one('lpgs',lpg)
    def trash(b):
        for i in range(7):b.sph((random.uniform(-.7,.7),random.uniform(-.3,.3),.2+.12*(i%2)),.27,'trash' if i%3 else 'sack',(1,.9,.85),9,7,.12)
        b.box((.6,.1,.16),(.5,.4,.3),'brown',0,Matrix.Rotation(.3,3,'Z'))
    one('trash',trash)
    def crates(b):
        for i in range(7):b.box(((i%3)*.62-.6,(i%2)*.06,.17+(i//3)*.32),(.56,.4,.28),('tarpr','tarpg','banana')[i%3],.02)
        for i in range(3):b.sph((1.2+.2*(i%2),.1*i,.22+.3*(i//2)),.32,'sack',(1,.75,.6),9,7)
    one('crates',crates)
    def plb(b):    # orange/pink plastic road barrier
        b.prism([(-.24,0),(.24,0),(.2,.18),(.1,.35),(.08,.85),(-.08,.85),(-.1,.35),(-.2,.18)],-.95,.95,'orange');b.box((0,.11,.6),(1.2,.01,.2),'plate')
    one('plbarrier',plb)
    def hoop(b):
        b.cyl((0,-.9,0),(0,-.9,2.6),.06,'gi',8);b.tube([(0,-.9,2.5),(0,0,3.0)],.05,'gi',6);b.box((0,0,3.15),(1.5,.05,1.0),'cream');b.box((0,.03,3.0),(.5,.01,.35),'tarpr');b.tube([(math.cos(a)*.22,.28+math.sin(a)*.22,2.78) for a in[k*math.tau/12 for k in range(12)]],.014,'orange',5,True);b.box((0,-.9,.15),(.8,.8,.3),'conc')
    one('hoop',hoop)
    def aso(b):
        b.sph((0,0,.42),.13,'dog',(1,2.3,1.05),12,8);b.sph((0,.36,.56),.095,'dog',(1,1.1,1),10,8);b.box((0,.48,.54),(.07,.14,.06),'dog',.02);b.box((0,.55,.55),(.035,.03,.03),'black');b.tube([(0,-.28,.48),(0,-.42,.62),(0,-.4,.75)],.022,'dog',6)
        for s in(-1,1):b.box((s*.055,.34,.67),(.04,.03,.08),'brown');b.cyl((s*.07,.22,.38),(s*.07,.22,0),.03,'dog',6,.02);b.cyl((s*.07,-.22,.38),(s*.07,-.24,0),.035,'dog',6,.02)
    one('aso',aso)
    def sign(b):
        b.cyl((0,0,0),(0,0,2.7),.035,'gi',7);b.cyl((0,.03,2.45),(0,.05,2.45),.32,'plate',20);b.cyl((0,.05,2.45),(0,.056,2.45),.29,'tarp',20);b.box((0,.06,2.45),(.34,.01,.2),'plate',.01);b.box((0,.066,2.47),(.28,.01,.11),'tarp');b.box((0,.05,1.95),(.6,.02,.24),'plate')
    one('jeepsign',sign)
    def tables(b):
        umbrella(b,0,0,2.4,1.3,('tarpr','cream'));table(b,0,0,'mono',.42);[chair(b,math.cos(a)*.78,math.sin(a)*.78,a+math.pi/2,('monor','monob','mono','monor')[i]) for i,a in enumerate((.2,1.8,3.3,4.9))];person(b,math.cos(.2)*.74,math.sin(.2)*.74,.2+math.pi/2,'tarpg','jean',sit=1)
    one('inuman',tables)
    def vulca(b):
        for i in range(6):b.lathe(((i%3)*.0,0,0),[(0,0)]*1,'tyre',3) if 0 else None
        for i in range(9):
            x=-.9+(i%3)*.75;z=.1+(i//3)*.2;b.tube([(x+math.cos(a)*.24,math.sin(a)*.24,z) for a in[k*math.tau/14 for k in range(14)]],.1,'tyre',8,True)
        b.box((1.5,-.2,.5),(.6,.4,.7),'orange',.03);b.box((-1.7,0,1.0),(.9,.05,1.2),'cream');b.tube([(-1.7+math.cos(a)*.3,.05,1.05+math.sin(a)*.3) for a in[k*math.tau/14 for k in range(14)]],.05,'black',6,True);b.cyl((-1.7,0,0),(-1.7,0,.5),.04,'gi',5)
    one('vulcanizing',vulca)
def roadset():
    def one(n,f):
        m=Mo(n);f(m.b)
    def gas(b):   # three-lane canopy station; faces +y, lot starts at y=0
        b.box((0,-7.6,-.22),(20.6,15.6,.5),'conc')
        for k in range(1,5):b.box((-10.3+k*4.12,-7.6,.032),(.025,15.4,.006),'mort')
        for k in range(1,4):b.box((0,.2-k*3.9,.032),(20.4,.025,.006),'mort')
        b.box((0,-7,5.35),(14.5,9.4,.55),'mono',.03);b.box((0,-7,5.35),(14.62,9.52,.34),'paint',.02);b.box((0,-7,5.16),(14.66,9.56,.05),'paint2');b.box((0,-7,5.06),(14.2,9.1,.04),'cream')
        for y in(-4.6,-9.2):
            b.box((0,y,.11),(8.4,1.15,.22),'conc',.06);b.box((0,y,.1),(8.46,1.21,.1),'banana',.03)
            b.box((0,y,2.65),(.42,.42,5.0),'mono',.03);b.box((0,y,.95),(.5,.5,1.2),'paint2',.03)
            for x in(-2.7,2.7):
                b.box((x,y,1.0),(.95,.52,1.6),'mono',.05);b.box((x,y,1.95),(1.0,.56,.34),'paint',.04);b.box((x,y,.42),(.97,.54,.35),'paint',.02)
                for s in(-1,1):
                    b.box((x,y+s*.268,1.42),(.62,.02,.36),'glassc');b.box((x-.14,y+s*.275,1.47),(.26,.02,.1),'glow')
                    for i,c in enumerate(('tarpg','banana','tarpr')):
                        X=x-.3+i*.3;b.box((X,y+s*.29,.98),(.09,.07,.2),c,.01);b.tube([(X,y+s*.3,.9),(X+.05,y+s*.44,.55),(X+.12,y+s*.42,.38),(X+.2,y+s*.34,.6),(X+.24,y+s*.28,1.15)],.017,'black',5)
                for d in(-.75,.75):b.cyl((x+d,y,.2),(x+d,y,.95),.055,'banana',8)
            b.cyl((3.9,y+.2,.22),(3.9,y+.2,.8),.13,'tarpr',10);b.box((-3.9,y,.55),(.35,.35,.6),'tarpg',.03)
        person(b,-1.5,-3.7,.4,'paint','jean');person(b,1.4,-10.2,2.4,'paint','jean')
        # shop and toilets at the back
        b.box((0,-13.9,1.75),(10.4,2.7,3.5),'cream',.02);b.box((0,-12.5,3.3),(10.6,.3,.7),'paint',.02);b.box((-1.4,-12.53,1.4),(6.2,.06,2.4),'glassc')
        for k in range(6):b.box((-4.5+k*1.24,-12.49,1.4),(.07,.07,2.4),'alu')
        b.box((3.3,-12.52,1.1),(.85,.06,2.05),'tarp');b.box((4.4,-12.52,1.1),(.85,.06,2.05),'tarpr');b.box((-3.6,-12.2,.75),(.9,.6,1.45),'tarpr',.02);b.box((-3.6,-11.89,.85),(.7,.02,1.0),'glassc')
        for x in(1.0,1.5,2.0):b.cyl((x,-12.2,.0),(x,-12.2,.62),.16,'lpg',10)
        for x in(-9.4,9.5):bush(b,x,-14.6,.5,.6);bush(b,x,-13.5,.4,.5)
        b.cyl((8.6,-4,0),(8.6,-4,.95),.05,'tarpr',8);b.box((8.6,-4,1.05),(.34,.26,.4),'tarpr',.03);b.tube([(8.6,-3.86,1.0),(8.75,-3.6,.5),(8.5,-3.5,.25),(8.35,-3.7,.5),(8.5,-3.85,.9)],.02,'black',5)
        # price board
        for y in(-1.9,-.3):b.cyl((-8.6,y,0),(-8.6,y,2.2),.07,'gi',8)
        b.box((-8.6,-1.1,3.7),(.36,2.3,3.6),'mono',.05);b.box((-8.6,-1.1,5.55),(.42,2.36,.16),'paint2');b.box((-8.6,-1.1,.12),(.8,2.6,.24),'conc',.04)
    one('gasstation',gas)
    def jersey(b,st):
        P=[(-.31,0),(-.31,.08),(-.17,.33),(-.09,.84),(.09,.84),(.17,.33),(.31,.08),(.31,0)]
        for i in range(8 if st else 1):
            n=8 if st else 1;x0=-1.02+i*2.04/n;x1=x0+2.04/n;V0=[Vector((x0,y,z)) for y,z in P];V1=[Vector((x1,y,z)) for y,z in P];c=('banana' if i%2 else 'black') if st else 'conc'
            V=[b.bm.verts.new(v) for v in V0+V1];F=[b.bm.faces.new((V[j],V[j+8],V[j+9],V[j+1])) for j in range(7)]
            if i==0:F.append(b.bm.faces.new(V[:8]))
            if i==n-1:F.append(b.bm.faces.new(V[8:][::-1]))
            b._f(F,c,False)
        if not st:
            for x in(-.55,.55):b.box((x,.0,.03),(.34,.66,.06),'mort')
    one('jersey',lambda b:jersey(b,0));one('jersey2',lambda b:jersey(b,1))
    def isl(b,k):
        b.box((0,0,.1),(4.14,1.3,.26),'conc',.03);b.box((0,0,.2),(4.14,1.0,.12),'brown')
        rnd=random.Random(k)
        for i in range(5):bush(b,-1.7+i*.85,rnd.uniform(-.12,.12),.42,rnd.uniform(.3,.42),'leafy' if (i+k)%2 else 'leafd','flower' if k and i%2 else None,12)
        if k:
            b.tube([(0,0,.2),(.05,0,1.6),(-.03,.05,3.0)],.075,'brown',7)
            for i in range(11):leafblade(b,Vector((-.03,.05,3.0)),Vector((math.cos(i*.571),math.sin(i*.571),.75)),1.7,.26,'leafd' if i%2 else 'leafy',.9)
    one('island',lambda b:isl(b,0));one('island2',lambda b:isl(b,1))
    def bridge(b):   # steel footbridge: span on X from -8 to 8, stairs run along Y at both ends
        for s in(-1,1):
            b.box((0,s*1.05,5.62),(16.4,.16,.55),'paint');b.box((0,s*1.05,6.95),(16.4,.07,.07),'paint');b.box((0,s*1.05,6.45),(16.4,.05,.05),'paint')
            for i in range(17):b.box((-8+i,s*1.05,6.4),(.06,.06,1.1),'paint')
            for i in range(65):b.box((-8+i*.25,s*1.05,6.2),(.022,.022,.72),'paint')
        b.box((0,0,5.55),(16.4,2.1,.14),'conc');b.box((0,0,8.5),(16.6,2.7,.08),'gi')
        for i in range(5):
            for s in(-1,1):b.cyl((-8+i*4,s*1.1,5.6),(-8+i*4,s*1.1,8.48),.045,'paint',6)
        for e in(-1,1):
            X=e*8.7;b.box((X,0,5.55),(1.7,2.3,.14),'conc')
            for y in(-.8,.8):b.cyl((X,y,0),(X,y,5.5),.17,'conc',10)
            n=22
            for i in range(n):b.box((X,1.2+i*.29,5.42-i*.245),(1.5,.31,.06),'conc')
            for q in(-.78,.78):
                L=math.hypot(n*.29,n*.245);a=-math.atan2(.245,.29);b.box((X+q,1.05+n*.145,5.48-n*.1225),(.08,L,.34),'paint',0,Matrix.Rotation(a,3,'X'));b.box((X+q,1.05+n*.145,6.4-n*.1225),(.05,L,.05),'paint',0,Matrix.Rotation(a,3,'X'))
                for i in range(0,n,2):b.box((X+q,1.2+i*.29,5.95-i*.245),(.035,.035,.95),'paint')
            b.cyl((X,1.2+n*.145,0),(X,1.2+n*.145,2.7),.13,'conc',8)
    one('footbridge',bridge)
    def gantry(b):   # overhead direction sign on a cantilever, pole at the origin, arm toward -x
        b.box((0,0,.2),(.7,.7,.4),'conc',.03);b.cyl((0,0,.3),(0,0,7.0),.15,'gi',12)
        for z in(5.6,6.7):b.cyl((0,0,z),(-5.2,0,z),.075,'gi',8)
        for i in range(5):b.cyl((-i*1.04,0,5.6),(-(i+1)*1.04,0,6.7),.035,'gi',5)
        b.box((-3.3,.14,6.15),(3.9,.07,1.9),'gi')
        for x in(-4.6,-3.3,-2.0):b.box((x,.07,6.15),(.07,.07,1.9),'gi')
    one('gantry',gantry)
def civic():
    def one(n,f):
        m=Mo(n);f(m.b)
    def cone(b,x=0,y=0):b.box((x,y,.02),(.36,.36,.04),'black');b.lathe((x,y,0),[(.04,.14),(.3,.1)],'orange',10,1) if 0 else None;b.cyl((x,y,.04),(x,y,.3),.12,'orange',10);b.cyl((x,y,.3),(x,y,.46),.085,'mono',10);b.cyl((x,y,.46),(x,y,.7),.05,'orange',10)
    def cones(b):
        for i in range(3):cone(b,-1.2+i*1.2,.06*(i%2))
    one('cones',cones)
    def work(b):   # pipe works on the pavement
        b.box((0,-.1,.05),(2.6,1.0,.1),'black');b.box((1.9,-.2,.22),(1.0,.9,.44),'brown',.12);b.box((1.6,-.1,.3),(.6,.6,.5),'mort',.15)
        for x in(-1.5,1.5):
            for z in(.55,.95):b.box((x*0,.62,z),(3.2,.04,.2),'banana')
            b.box((x,.62,.55),(.07,.4,1.1),'mono')
        for i in range(6):b.box((-1.35+i*.54,.645,.95),(.2,.01,.2),'black',0,Matrix.Rotation(.5,3,'Y'))
        for x in(-2.0,2.4):cone(b,x,.6)
        b.box((-1.9,-.3,.8),(.05,.05,1.6),'gi');b.box((-1.9,-.27,1.5),(.75,.03,.75),'orange',0,Matrix.Rotation(math.pi/4,3,'Y'));person(b,.5,-.75,0,'hvv','jean')
    P['hvv']=((.55,.62,.12),0,.7);one('roadwork',work)
    def urinal(b):   # the pink MMDA roadside urinal
        b.box((0,0,1.0),(1.15,1.0,2.0),'pinkb',.02);b.box((0,.45,1.1),(.95,.14,1.7),'black');b.box((0,0,2.05),(1.3,1.15,.08),'pinkb');b.box((-.4,.52,1.0),(.36,.04,1.5),'pinkb')
    one('urinal',urinal)
    def planter(b):
        for x in(-1.1,0,1.1):b.box((x,0,.28),(.95,.6,.56),'conc',.05);bush(b,x,0,.72,.36,'leafy' if x else 'leafd','flower' if not x else None)
    one('planter',planter)
    def boll(b):
        for i in range(5):b.cyl((-1.6+i*.8,0,0),(-1.6+i*.8,0,.8),.07,'mono',8);b.cyl((-1.6+i*.8,0,.55),(-1.6+i*.8,0,.7),.073,'tarpr',8)
    one('bollards',boll)
    def bins(b):
        for i,c in enumerate(('tarpg','tarp','banana')):b.cyl((-.6+i*.6,0,.12),(-.6+i*.6,0,.85),.24,c,12);b.cyl((-.6+i*.6,0,.85),(-.6+i*.6,0,.92),.26,'black',12)
        b.box((0,-.25,.6),(1.9,.05,1.2),'gi');b.box((0,-.2,1.45),(1.9,.04,.35),'mono')
    one('bins',bins)
    def cctv(b):
        b.cyl((0,0,0),(0,0,5.2),.07,'mono',8);b.cyl((0,0,5),(0,.9,5.15),.035,'mono',6);b.box((0,1.0,5.02),(.13,.36,.13),'mono',.02);b.box((.35,0,5.05),(.3,.13,.13),'mono',.02);b.box((0,.12,1.6),(.4,.22,.6),'gi',.02)
    one('cctv',cctv)
    def hydrant(b):b.cyl((0,0,0),(0,0,.6),.1,'tarpr',10);b.cyl((-.2,0,.42),(.2,0,.42),.06,'tarpr',8);b.cyl((0,0,.6),(0,0,.7),.07,'tarpr',8)
    one('hydrant',hydrant)
    def stand(b):   # enforcer's stand with umbrella
        b.cyl((0,0,0),(0,0,.32),.62,'mono',18);b.cyl((0,0,.1),(0,0,.22),.63,'tarpr',18);umbrella(b,.45,-.3,2.6,1.15,('tarp','cream'));cone(b,-.95,.2);cone(b,.95,.3)
    one('copstand',stand)
    def chk(b):   # checkpoint on the shoulder, front faces +y
        for x in(-1.5,1.5):
            for y in(-3.2,-.9):b.cyl((x,y,0),(x,y,2.35),.035,'gi',6)
        b.box((0,-2.05,2.42),(3.3,2.6,.05),'tarp');b.box((0,-2.05,2.62),(2.2,1.6,.4),'tarp',.18);b.box((0,-.74,2.25),(3.3,.02,.35),'tarp');table(b,0,-2.0,'mono',.5);chair(b,-.8,-2.1,-1.5,'monob');person(b,-.78,-2.1,-1.5,'jean','jean',sit=1);person(b,1.1,-.35,.3,'jean','jean')
        for x in(-3.2,3.2):b.box((x,-.1,.45),(1.5,.4,.9),'orange',.08);b.box((x,-.1,.62),(1.52,.42,.18),'mono',.03)
        for x in(-5.2,-4.6,4.6,5.2):cone(b,x,.0)
        for z in(.35,2.05):b.box((-2.05,-.5,z),(.04,.04,.7),'gi')
    one('checkpoint',chk)
    def lamp2(b):
        b.cyl((0,0,0),(0,0,8.6),.1,'gi',8)
        for s in(-1,1):b.tube([(0,0,8.4),(s*.7,0,8.85),(s*2.2,0,8.95)],.05,'gi',6);b.box((s*2.35,0,8.93),(.75,.24,.1),'gi',.02);b.box((s*2.35,0,8.87),(.6,.18,.03),'glow')
    one('lamp2',lamp2)
    def cat(b):   # overhead line portal of the train
        for s in(-1,1):b.cyl((s*2.45,0,0),(s*2.45,0,5.6),.1,'gi',8)
        b.box((0,0,5.6),(5.2,.12,.18),'gi')
        for s in(-1,1):b.cyl((s*1.1,0,5.5),(s*1.1,0,5.0),.03,'gi',5)
        for s in(-1.8,-.5,.5,1.8):b.box((s,0,.98),(.09,1,.12),'rust')
    one('catenary',cat)
    def sta(b):   # elevated LRT station; origin at rail deck level, tracks on Y
        L=56
        for s in(-1,1):
            b.box((s*4.6,0,.55),(3.8,L,1.1),'conc');b.box((s*2.78,0,1.12),(.18,L,.04),'banana');b.box((s*6.45,0,1.9),(.14,L,1.6),'mono');b.box((s*6.36,0,2.55),(.06,L,.35),'paint')
            b.box((s*4.2,0,-1.3),(5.4,L,.5),'conc')
            for i in range(11):
                y=-L/2+2.6+i*5.08;b.cyl((s*5.9,y,1.1),(s*5.9,y,5.0),.13,'mono',8);b.tube([(s*5.9,y,4.7),(s*4.2,y,5.7),(0,y,6.5)],.09,'mono',6)
                if i%2:bench(b,s*5.4,y+2.4,1.6,'gi')
            b.box((s*4.95,0,5.35),(4.4,L+1,.08),'gi',0,Matrix.Rotation(s*.34,3,'Y'));b.box((s*1.4,0,6.35),(3.0,L+1,.08),'gi',0,Matrix.Rotation(s*.12,3,'Y'))
            for i in range(4):person(b,s*4.4,-18+i*11.5,-s*math.pi/2,('cream','tarp','tarpr','mono')[i],'jean',z=1.1)
    def stair(b):   # one flight to the pavement on the +X side, only placed where it clears the road
        s=1;n=30
        for i in range(n):b.box((8.0,i*.3,-1.2-i*.27),(2.0,.32,.09),'conc')
        for q in(-1,1):b.box((8.0+q*1.0,n*.15,-.75-n*.135),(.08,math.hypot(n*.3,n*.27),.95),'mono',0,Matrix.Rotation(-math.atan2(.27,.3),3,'X'))
        b.box((7.4,-1.4,-1.25),(3.4,2.8,.12),'conc');b.box((8.0,3.6,2.2),(2.6,12,.08),'gi')
        for y in(-2.4,9.2):b.cyl((9.1,y,-1.2),(9.1,y,2.2),.06,'gi',6)
    one('lrtstair',stair)
    one('lrtstation',sta)
cars();street();roadset();civic()
# ------------------------------------------------------------------ export
names=list(P);out={'m':[[*[round(c,4) for c in P[n][0]],P[n][1],P[n][2],TAG.get(n,0)] for n in names],'o':{}}
b64=lambda a:base64.b64encode(a.tobytes()).decode()
for k,m in MODELS.items():
    pos=[];nor=[];mt=[];wh=[];idx=[];seen={}
    for b,w in[(m.b,None)]+m.parts:
        bm=b.bm;bmesh.ops.recalc_face_normals(bm,faces=bm.faces) if w is not None or k not in('sedan','taxi','hatch','suv','van','fb') else bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        me=bpy.data.meshes.new(k);bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(me);ms=[names.index(x) for x in b.m]
        cn=[tuple(n.vector) for n in me.corner_normals]
        wi=-1
        if w:wh.append([round(x,3) for x in w]);wi=len(wh)
        for p in me.polygons:
            for li in p.loop_indices:
                v=me.vertices[me.loops[li].vertex_index].co;n=cn[li];q=(round(v.x*400),round(v.z*400),round(-v.y*400),round(n[0]*100),round(n[2]*100),round(-n[1]*100),ms[p.material_index],max(0,wi))
                j=seen.get(q)
                if j is None:j=seen[q]=len(pos);pos.append(q[:3]);nor.append(q[3:6]);mt.append((q[6],q[7]))
                idx.append(j)
        if len(sys.argv)>2:
            for x in b.m:me.materials.append(M(x))
            m.__dict__.setdefault('obs',[]).append(me)
    out['o'][k]=dict(p=b64(np.array(pos,'<i2')),n=b64(np.array(nor,'i1')),m=b64(np.array(mt,'u1')),i=b64(np.array(idx,'<u2')),w=wh);assert len(pos)<65536
    print(k,len(pos),len(idx)//3)
FN=OUT+('/street_lo.json' if LO else '/street.json')
json.dump(out,open(FN,'w'),separators=(',',':'));print(os.path.getsize(FN)//1024,'KB')
