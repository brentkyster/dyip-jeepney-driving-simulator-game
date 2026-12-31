"""Street fronts for the game, rendered square-on in Cycles from photo-scanned materials (Poly Haven, CC0).
usage: python build_fronts.py <texdir> <outdir> <res|off0|off1|off2|shop|shut>   writes <name>.jpg and <name>_g.png (window light mask)"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import cyc;from cyc import *
TX,OUT,N=sys.argv[1:4];sc=cyc.init(TX);R=random.Random(sum(map(ord,N))*7);FT=os.environ.get('SIGNFONT');GL=[]
ST=plain('st',(.3,.3,.3),1,.45,grime=.3);WHT=plain('wh',(.62,.6,.55),0,.55,grime=.2);DK=plain('dk',(.012,.013,.015),0,.6);AL=plain('al',(.45,.45,.44),1,.4,grime=.3);WOOD=plain('wd',(.12,.065,.035),0,.6,grime=.2)
GLS=[plain('gl%d'%i,c,0,.06,coat=1) for i,c in enumerate([(.02,.03,.035),(.035,.05,.055),(.06,.075,.075),(.025,.028,.03)])]
CUR=[plain('cu%d'%i,c,0,.9) for i,c in enumerate([(.36,.31,.24),(.2,.24,.24),(.3,.17,.13),(.4,.39,.36)])]
CON=scan('con','concrete_wall_008',2.6,val=.85)
V=[(-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),(-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5)];F=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def b(x,y,z,w,d,h,m,bev=0):
    if bev:
        import bmesh
        me=D.meshes.new('b');bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);[setattr(v,'co',(v.co.x*w,v.co.y*d,v.co.z*h)) for v in bm.verts];bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(bev,w*.45,d*.45,h*.45),segments=2,profile=.5,affect='EDGES');bm.to_mesh(me);bm.free();me.materials.append(m);o=D.objects.new('b',me);o.location=(x,y,z);sc.collection.objects.link(o);return o
    me=D.meshes.new('b');me.from_pydata([(p*w,q*d,r*h) for p,q,r in V],[],F);me.materials.append(m);o=D.objects.new('b',me);o.location=(x,y,z);sc.collection.objects.link(o);return o
def grille(x,z,w,h,kind=0):
    n=max(4,round(w/.14))
    if kind==0:[b(x-w/2+w*i/n,-.12,z,.016,.016,h,WHT if N!='off1' else ST) for i in range(n+1)];[b(x,-.12,z+h*q,w,.016,.016,WHT if N!='off1' else ST) for q in(-.48,-.15,.2,.48)]
    else:
        for i in range(n+1):o=b(x-w/2+w*i/n,-.12,z,.014,.014,h*1.02,ST)
        for j in range(3):b(x,-.12,z-h*.33+j*h*.33,w,.02,.02,ST)
def window(x,z,w,h,panes=3,gr=None,sill=True,jal=False):
    b(x,.13,z,w,.02,h,R.choice(GLS));GL.append((x,z,w,h))
    if R.random()<.55:c=R.choice(CUR);s=R.choice((-1,1));b(x+s*w*.3,.11,z,w*.34,.01,h*.97,c)
    if jal:[setattr(b(x,.07,z-h/2+.06+k*.1,w,.012,.085,R.choice(GLS[:3])),'rotation_euler',(.6,0,0)) for k in range(int(h/.1))]
    for i in range(panes+1):b(x-w/2+w*i/panes,.08,z,.045,.07,h,AL)
    b(x,.08,z+h/2,w,.07,.05,AL);b(x,.08,z-h/2,w,.07,.05,AL)
    if sill:b(x,-.09,z-h/2-.07,w+.24,.26,.09,CON,.01);b(x,-.1,z+h/2+.09,w+.3,.34,.07,CON,.01)
    if gr is not None:grille(x,z,w+.04,h+.04,gr)
def wall(m,W,H,holes):  # wall as strips around window holes, so reveals are real
    xs=sorted({0,W,*[q for x,z,w,h in holes for q in(x-w/2,x+w/2)]});zs=sorted({0,H,*[q for x,z,w,h in holes for q in(z-h/2,z+h/2)]})
    for i in range(len(xs)-1):
        run=None
        for j in range(len(zs)-1):
            cx=(xs[i]+xs[i+1])/2;cz=(zs[j]+zs[j+1])/2;hole=any(abs(cx-x)<w/2 and abs(cz-z)<h/2 for x,z,w,h in holes)
            if hole:
                if run is not None:b(cx,.1,(run+zs[j])/2,xs[i+1]-xs[i],.2,zs[j]-run,m)
                run=None
            elif run is None:run=zs[j]
        if run is not None:b((xs[i]+xs[i+1])/2,.1,(run+H)/2,xs[i+1]-xs[i],.2,H-run,m)
    b(W/2,.5,H/2,W,.02,H,DK)
def ac(x,z):b(x,-.2,z,.62,.42,.42,WHT,.02);[b(x,-.415,z-.14+k*.05,.52,.01,.018,ST) for k in range(6)];b(x,-.2,z-.24,.7,.5,.03,ST)
def pipe(x,H):cyl((x,-.05,0),(x,-.05,H),.045,plain('pv%d'%int(x*9),(.42,.41,.38),0,.6,grime=.2))
W,H,PX=16,12,1024
if N=='res':
    P=scan('p','painted_plaster_wall',4,(1.25,1.22,1.15));ho=[]
    for f in range(4):
        for i in range(4):
            x=i*4;z=f*3
            if (i+f)%2:ho+=[(x+1.25,z+1.6,1.5,1.3),(x+3.1,z+1.6,.9,1.3)]
            else:ho+=[(x+1.9,z+1.35,2.4,1.95)]
    wall(P,W,H,ho)
    for k,(x,z,w,h) in enumerate(ho):
        big=h>1.5;window(x,z,w,h,4 if big else 2,None if big else k%2,not big,jal=k%5==0)
        if big:
            b(x,-.5,z-h/2-.06,w+.7,1.0,.12,CON,.01);n=16
            for q in range(n+1):b(x-w/2-.3+(w+.6)*q/n,-.97,z-h/2+.45,.022,.022,.9,ST)
            b(x,-.97,z-h/2+.92,w+.66,.05,.05,ST)
            for q in range(R.randrange(0,4)):b(x-w/2+.3+q*.42,-.88,z-h/2+1.0,.32,.02,.55+R.random()*.25,R.choice(CUR))
        elif R.random()<.45:ac(x,z-h/2+.2)
    for x in(4,12):pipe(x,H)
    for z in(3,6,9,12):b(8,-.02,z-.06,16,.1,.13,CON)
elif N=='off0':  # plain slab block: ribbon windows in pebbled concrete
    P=scan('p','concrete_wall_008',4,(1.5,1.5,1.48));ho=[(1+i*2,f*3+1.65,1.72,1.5) for f in range(4) for i in range(8)];wall(P,W,H,ho)
    for q in ho:window(*q,2,None,False)
    for i in range(9):b(i*2,-.16,6,.18,.34,12,P,.01)
    for f in range(4):b(8,-.1,f*3+.76,16,.24,.08,CON);b(8,-.24,f*3+2.5,16,.5,.07,CON)
    for i in range(5):ac(R.randrange(8)*2+1,R.randrange(4)*3+.45)
elif N=='off1':  # 1960s block with breeze-block stair screens
    P=scan('p','painted_plaster_wall',4,(1.35,1.35,1.35));ho=[]
    for f in range(4):
        for i in range(8):ho.append((1+i*2,f*3+1.55,1.6,2.1 if i%4==1 else 1.45))
    wall(P,W,H,ho)
    for k,(x,z,w,h) in enumerate(ho):
        if k%4==1:
            GL.append((x,z,w*.7,h*.8));b(x,.35,z,w,.02,h,DK)
            for a in range(6):b(x-w/2+a*w/5,0,z,.05,.16,h,CON)
            for a in range(8):b(x,0,z-h/2+a*h/7,w,.16,.05,CON)
            for a in range(5):
                for c in range(7):o=b(x-w/2+(a+.5)*w/5,0,z-h/2+(c+.5)*h/7,.04,.14,.3,CON);o.rotation_euler=(0,pi/4 if (a+c)%2 else -pi/4,0)
        else:window(x,z,w,h,2,0 if k%3 else 1,True,jal=k%3==0)
    for x in(0,8,16):b(x,-.06,6,.34,.3,12,P)
    pipe(5.0,H);pipe(13,H)
elif N=='off2':  # tiled commercial front, aluminium frames
    P=scan('p','concrete_tile_facade',3,(2.6,2.55,2.45));ho=[(2+i*4,f*3+1.6,3.3,1.9) for f in range(4) for i in range(4)];wall(P,W,H,ho)
    for q in ho:window(*q,4,None,False)
    for i in range(4):b(2+i*4,-.3,.9*0+11.75,3.5,.7,.06,CON)
    for f in range(4):b(8,-.03,f*3+.06,16,.12,.12,AL)
    for i in range(6):ac(R.randrange(4)*4+.42,R.randrange(4)*3+.36)
elif N=='shut':
    W,H=16,3.6
    P=scan('p','concrete_wall_008',4,(1.4,1.4,1.4));b(8,.5,1.8,16,.4,3.6,P);S=[scan('s%d'%i,k,2.4,(1.25,)*3) for i,k in enumerate(('worn_corrugated_iron','corrugated_iron_03','rusty_corrugated_iron','worn_corrugated_iron'))]
    for i in range(4):
        x=i*4+2;b(x,.2,1.4,3.3,.1,2.8,S[i]);b(x,.05,2.94,3.5,.36,.32,CON,.01);b(x-1.85,.1,1.8,.3,.5,3.6,CON,.01);b(x+1.0,.12,.95,.12,.05,.1,ST)
        b(x,.12,.04,3.3,.1,.08,ST)
elif N=='shop':
    W,H,PX=32,4,int(os.environ.get('PX',4096))
    P=scan('p','concrete_wall_008',4,(1.1,1.1,1.1));b(16,2.0,2,32,.3,4,DK)
    T=[('SARI-SARI STORE',(.42,.055,.045),(.86,.82,.72),'Aling Bebang'),('BARBERO',(.72,.69,.6),(.06,.1,.19),'Gupit P80'),('CARINDERIA',(.62,.5,.27),(.2,.03,.03),'Lutong bahay'),('VULCANIZING',(.055,.055,.055),(.78,.72,.55),'24 oras'),('BOTIKA',(.75,.74,.68),(.03,.2,.12),'Murang gamot'),('PANADERYA',(.17,.09,.05),(.85,.78,.62),'Mainit na pandesal'),('UKAY-UKAY',(.12,.2,.22),(.85,.82,.74),'Bagong bukas'),('PISONET',(.05,.085,.14),(.8,.82,.82),'Load · Print · Xerox')]
    HUE=[(.40,.04,.03),(.52,.33,.05),(.05,.2,.09),(.04,.1,.3),(.62,.58,.5),(.5,.17,.03),(.18,.07,.04),(.5,.4,.3),(.3,.05,.14),(.08,.25,.3)]
    PK=[plain('pk%d'%i,c,0,.35) for i,c in enumerate(HUE)];LAMP=plain('lamp',(1,.9,.74),0,.5,e=5);TIN=plain('tin',(.55,.55,.53),1,.3);PAP=plain('pap',(.66,.62,.52),0,.8);BRD=[plain('br%d'%i,c,0,.7) for i,c in enumerate([(.42,.2,.06),(.5,.28,.1),(.34,.14,.04),(.55,.36,.16)])]
    SKN=plain('skn',(.28,.14,.08),0,.6);WL=plain('wl',(.42,.4,.35),0,.9,grime=.4);GC=glass('gc');GC.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.05;SCR=[plain('sc%d'%i,c,0,.4,e=1.6) for i,c in enumerate([(.05,.16,.34),(.1,.28,.12),(.3,.12,.06)])]
    def rv(prof,n=14):   # lathe
        me=D.meshes.new('l');vs=[(r*math.cos(k*2*pi/n),r*math.sin(k*2*pi/n),z) for r,z in prof for k in range(n)];fs=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(prof)-1) for k in range(n)];me.from_pydata(vs,[],fs+[tuple(range((len(prof)-1)*n,len(prof)*n))]);me.polygons.foreach_set('use_smooth',[1]*len(me.polygons));me.materials.append(None);return me
    CAN=rv([(1,0),(1,1)]);RIM=rv([(1,0),(1.03,.0),(1.03,.05),(.97,.05),(.97,1),(1.03,1),(1.03,1.05),(.9,1.03)]);BOT=rv([(1,0),(1,.55),(.8,.7),(.34,.84),(.34,1)]);JAR=rv([(.9,0),(1,.06),(1,.78),(.8,.88),(.8,.9)]);POT=rv([(.9,0),(1,.1),(1,1),(1.06,1.02),(1,.98),(.96,.8),(.01,.8)],22);BUN=rv([(.8,0),(1,.25),(.85,.7),(.45,.95),(.05,1)],10)
    def inst(me,x,y,z,r,h,m):o=D.objects.new('i',me);o.location=(x,y,z);o.scale=(r,r,h);o.material_slots[0].link='OBJECT';o.material_slots[0].material=m;sc.collection.objects.link(o);return o
    def cyl(a,c,r,m):
        a,c=Vector(a),Vector(c);d=c-a;o=inst(CAN,*a,r,d.length,m);o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');return o
    def can(x,y,z,r,h):inst(RIM,x,y,z,r*.97,h,TIN);inst(CAN,x,y,z+h*.06,r,h*.86,(m:=R.choice(PK)));inst(CAN,x,y,z+h*.35,r*1.012,h*.28,R.choice((PAP,PAP,PK[1],PK[4])))
    def bottle(x,y,z,r,h):inst(BOT,x,y,z,r,h,R.choice((PK[6],PK[2],PK[5],PK[9])));inst(CAN,x,y,z+h*.18,r*1.02,h*.26,R.choice((PAP,PK[0],PK[1])));inst(CAN,x,y,z+h*.97,r*.4,h*.06,PK[0])
    def pack(x,y,z,w,h,m=None):
        m=m or R.choice(PK);b(x,y,z+h/2,w,.07,h,m,.012);b(x,y-.04,z+h*.62,w*.78,.006,h*.26,R.choice((PAP,PK[1],PK[0],PK[4])));b(x,y-.04,z+h*.25,w*.5,.006,h*.16,R.choice((PAP,PK[3],PK[2])))
    def bag(x,y,z,w,h,m):  # chips: pillow shape
        o=b(x,y,z,w,.09,h,m,.035);o.rotation_euler=(R.uniform(-.1,.1),R.uniform(-.09,.09),0);b(x,y-.052,z+h*.1,w*.62,.006,h*.24,R.choice((PAP,PK[1],PK[4])));b(x,y-.05,z-h*.2,w*.4,.006,h*.18,R.choice((PK[0],PK[5],PK[1])))
    def strip(x,y,z,n,w=.085,h=.1):
        m=R.choice(PK);q=R.choice((PAP,PK[1],PK[4],PK[0]))
        for k in range(n):b(x+R.uniform(-.004,.004),y+R.uniform(-.01,.01),z-k*h*1.04,w,.008,h*.96,m);b(x,y-.006,z-k*h*1.04+.012,w*.7,.006,h*.34,q)
    def shelf(x,z,w,y=.78,d=.34,m=None):b(x,y,z,w,d,.03,m or WOOD)
    def row(x,z,w,y=.72,kinds='cpb'):
        q=x-w/2+.06
        while q<x+w/2-.1:
            k=R.choice(kinds);n=R.randrange(2,6);ww=.1 if k!='p' else .15
            st=R.getstate()
            for j in range(n):
                if q>x+w/2-.09:break
                R.setstate(st)
                if k=='c':can(q+.045,y,z,.045,.125);R.random()<.6 and can(q+.045,y,z+.135,.045,.125)
                elif k=='b':bottle(q+.045,y,z,.043,.3)
                else:pack(q+.07,y,z,.135,.27)
                q+=ww+.008
            R.setstate(st);[R.random() for _ in range(7)]
            if R.random()<.18:q+=R.uniform(.08,.2)
    def sheet(x,y,z,w,h,m,t=None,tm=None,sz=.12):b(x,y,z,w,.006,h,m);t and text(t,(x,y-.008,z),(pi/2,0,0),sz,tm or DK,FT)
    for i,(t,bg,fg,sub) in enumerate(T):
        x=i*4+2;b(x-2,.3,2,.36,1.1,4,P,.01);i==7 and b(x+2,.3,2,.36,1.1,4,P,.01);m=plain('b%d'%i,bg,0,.5,grime=.3);b(x,-.2,3.5,3.76,.1,.82,m,.01);b(x,.2,3.5,3.7,.7,.84,CON)
        f=plain('f%d'%i,fg,0,.6);o=text(t,(x,-.262,3.58),(pi/2,0,0),.56,f,FT);bpy.context.view_layer.update();o.scale=(min(1,3.3/max(.1,o.dimensions.x)),)*3;text(sub,(x,-.262,3.27),(pi/2,0,0),.19,f,FT)
        b(x,1.6,1.55,3.6,.02,3.1,WL if i in(1,2,4,7) else plain('in%d'%i,(.2,.17,.13),0,.9));b(x,.9,.01,3.6,1.6,.02,CON);GL.append((x,1.6,3.3,2.6));GL.append((x,3.5,3.5,.7));cyl((x-.6,.6,2.97),(x+.6,.6,2.97),.02,LAMP);area((x,.2,2.95),(x,1.0,0),2.6,.6,34,(1,.9,.74))
        if i==0:   # sari-sari: grille window, sachet strips, chips, canned goods, candy jars
            b(x,.05,.5,3.5,.5,1.0,scan('ct0','painted_plaster_wall',3,(.62,.8,.74)));b(x,-.02,1.02,3.6,.7,.05,WOOD);sheet(x-.9,-.21,.55,.9,.5,PK[0],'LOAD DITO',PAP,.2);sheet(x+.8,-.21,.5,.7,.42,PAP,'YELO P5',PK[3],.17)
            for r in range(4):shelf(x,1.12+r*.42,3.4);row(x,1.14+r*.42,3.3,kinds='ccpb' if r<3 else 'p')
            for q in range(17):strip(x-1.62+q*.2,-.02,2.72,R.randrange(5,12))
            for q in range(6):bag(x-1.45+q*.24,-.1,1.32+(q%2)*.02,.2,.27,PK[(q*3+1)%10])
            for q in range(5):jx=x+.3+q*.27;inst(JAR,jx,-.1,1.05,.1,.27,PAP) if 0 else None;[inst(BUN,jx+R.uniform(-.055,.055),-.1+R.uniform(-.05,.05),1.06+k*.022,.028,.03,PK[(q*2+k%2)%10]) for k in range(9)];inst(CAN,jx,-.1,1.3,.085,.035,PK[(q+0)%10])
            for q in range(13):cyl((x-1.7+q*.283,-.2,1.05),(x-1.7+q*.283,-.2,2.82),.007,ST)
            for q in range(4):cyl((x-1.7,-.2,1.3+q*.45),(x+1.7,-.2,1.3+q*.45),.007,ST)
        elif i==1: # barber: mirrors, chairs, pole, style posters, open door
            for q in(-1.72,-.55,1.72):b(x+q,.1,1.55,.06,.07,3.1,AL)
            b(x-1.13,.1,.2,1.15,.06,.4,WHT);b(x+.58,.1,.42,2.2,.05,.05,AL);b(x+.58,.1,.2,2.2,.05,.42,WHT)
            for q in(0,1):
                X=x+.05+q*1.05;b(X,1.55,1.75,.8,.03,1.1,ST);b(X,1.52,1.75,.72,.02,1.02,GLS[2]);b(X,1.4,1.1,.9,.3,.05,WOOD);[bottle(X-.3+k*.12,1.38,1.13,.035,.17+.05*(k%2)) for k in range(5)]
                b(X,.8,.62,.55,.55,.14,PK[0],.05);b(X,1.05,1.05,.52,.14,.7,PK[0],.05);b(X,1.05,1.48,.3,.12,.16,PK[0],.04);cyl((X,.8,.05),(X,.8,.56),.05,ST);inst(CAN,X,.8,.02,.26,.04,ST);[b(X+u*.31,.78,.86,.07,.42,.05,ST,.01) for u in(-1,1)]
            inst(CAN,x-1.5,-.12,1.4,.075,.8,PAP);[setattr(b(x-1.5,-.197,1.45+k*.13,.17,.01,.045,PK[0] if k%2 else PK[3]),'rotation_euler',(0,.5,0)) for k in range(6)];inst(BUN,x-1.5,-.12,2.2,.085,.08,ST);inst(CAN,x-1.5,-.12,1.34,.085,.06,ST)
            for k in range(6):X=x-.4+k*.33;b(X,.05,2.6,.27,.006,.36,PAP);b(X,.044,2.56,.12,.006,.16,SKN);b(X,.042,2.66,.14,.006,.08,DK)
            sheet(x-1.05,.04,.9,.8,.42,PAP,'GUPIT P80',PK[0],.17)
        elif i==2: # carinderia: glass food case with pots, tables behind, menu board
            b(x-.3,.0,.42,2.7,.5,.84,scan('ct2','painted_plaster_wall',3,(1.1,1,.8)));b(x-.3,-.02,.86,2.8,.6,.04,ST)
            FD=[(.3,.09,.02),(.38,.2,.05),(.1,.16,.03),(.42,.1,.03),(.22,.1,.04),(.46,.3,.1),(.16,.07,.03)]
            for r in range(2):
                for k in range(6):
                    X=x-1.42+k*.45;Y=-.12+r*.22;Z=1.0+r*.3;g=plain('fd%d%d'%(r,k),FD[(k*3+r*4)%7],0,.3);b(X,Y,Z,.41,.05,.27,TIN,.02);b(X,Y-.026,Z,.36,.02,.22,g)
                    for _ in range(16):inst(BUN,X+R.uniform(-.15,.15),Y-.045,Z+R.uniform(-.1,.08),R.uniform(.018,.034),.03,R.choice([g,g]+BRD+[PK[2],PK[5]]))
            b(x-.3,-.3,1.2,2.8,.012,.66,GC);[b(x-.3+u*1.4,-.1,1.2,.03,.45,.7,AL) for u in(-1,0,1)];b(x-.3,-.05,1.55,2.84,.5,.03,AL)
            sheet(x-.7,1.5,2.35,1.5,.85,plain('mb',(.02,.05,.035),0,.8));[text(q,(x-.7,1.49,2.66-k*.15),(pi/2,0,0),.14,PAP,FT) for k,q in enumerate(['ADOBO 60   SINIGANG 70','MONGGO 40   PRITO 55','TAPSILOG 85   LOMI 50','PARES 70   KANIN 15','SOFTDRINKS 25'])]
            for k in range(2):X=x+.75+k*.62;b(X,.95,.72,.5,.7,.04,PK[1]);[cyl((X+u*.2,.7+v*.5,0),(X+u*.2,.7+v*.5,.7),.015,ST) for u in(-1,1) for v in(0,1)];bottle(X,.8,.74,.035,.2);can(X+.12,.82,.74,.035,.09)
            b(x+1.45,.25,.45,.36,.36,.05,PK[0],.02);b(x+1.45,.43,.72,.36,.04,.45,PK[0],.02);[cyl((x+1.45+u*.15,.25+v*.15,0),(x+1.45+u*.15,.25+v*.15,.43),.018,PK[0]) for u in(-1,1) for v in(-1,1)]
            sheet(x+1.2,1.5,2.2,.55,.8,PK[0],'BUKAS',PAP,.17)
        elif i==3: # vulcanizing
            for q in range(4):
                for r in range(3+q%2):bpy.ops.mesh.primitive_torus_add(major_radius=.26,minor_radius=.1,location=(x-1.32+q*.6,.15+R.uniform(-.05,.05),.36+r*.6),rotation=(pi/2,0,0));bpy.context.object.data.materials.append(DK);bpy.ops.object.shade_smooth();[setattr(b(x-1.32+q*.6+.31*math.cos(k*pi/9),.15,.36+r*.6+.31*math.sin(k*pi/9),.05,.2,.02,GLS[3]),'rotation_euler',(0,-k*pi/9,0)) for k in range(18)]
            o=inst(CAN,x+1.65,.1,.42,.2,.95,PK[0]);o.rotation_euler=(0,-pi/2,0);b(x+1.2,.1,.75,.4,.3,.3,ST,.03);inst(CAN,x+1.05,.1,.88,.09,.12,DK);[bpy.ops.mesh.primitive_torus_add(major_radius=.17+k*.02,minor_radius=.018,location=(x+1.25,.9,1.9),rotation=(pi/2,0,0)) or bpy.context.object.data.materials.append(PK[0]) for k in range(4)]
            shelf(x+1.1,1.45,1.2,.9);[pack(x+.65+k*.17,.85,1.47,.13,.2) for k in range(3)];[cyl((x+.7+k*.13,1.4,2.2),(x+.7+k*.13,1.4,2.65),.012,ST) for k in range(8)];sheet(x-.6,-.12,2.5,1.8,.3,PAP,'VULCATE P60   HANGIN P10',DK,.15)
        elif i==4: # botika: lit white shelves of small boxes, glass counter
            W2=plain('ws',(.7,.7,.66),0,.4)
            for r in range(6):
                b(x,1.4,1.02+r*.32,3.4,.3,.02,W2);q=x-1.65
                while q<x+1.6:
                    m=R.choice(PK);w=R.uniform(.06,.13);h=R.uniform(.1,.22)
                    for k in range(R.randrange(1,5)):
                        if q<x+1.6:b(q+w/2,1.32,1.03+r*.32+h/2,w*.95,.1,h,W2 if R.random()<.72 else m);b(q+w/2,1.266,1.03+r*.32+h*.62,w*.95,.006,h*.22,m);q+=w
                    q+=R.uniform(0,.05)
            b(x-.2,.1,.45,3.0,.5,.9,W2,.01);b(x-.2,-.16,.55,2.8,.012,.5,GLS[2]);b(x-.2,.1,.92,3.06,.56,.04,GLS[1]);[pack(x-1.4+k*.2,-.05,.94,.1,.14) for k in range(5)];b(x+.6,.1,1.08,.42,.3,.28,DK,.03);b(x+1.0,.0,1.1,.03,.03,.4,ST)
            b(x+1.45,-.05,2.45,.18,.03,.5,PK[2]);[b(x+1.45+u*.17,-.05,2.45,.16,.03,.18,PK[2]) for u in(-1,1)];sheet(x-1.1,.02,2.6,.95,.36,PK[2],'GENERIC',PAP,.22)
        elif i==5: # panaderya: slanted glass case of bread trays
            b(x,.05,.3,3.5,.6,.6,scan('ct5','painted_plaster_wall',3,(1.1,.95,.8)))
            for r in range(4):
                z=.68+r*.34;b(x,.35+r*.05,z,3.3,.5,.02,TIN)
                for k in range(5):
                    X=x-1.32+k*.66;m=BRD[(k+r*2)%4];b(X,.3+r*.05,z+.03,.6,.42,.02,WOOD);sh=(k+r)%3;sheet(X,.0+r*.05,z+.0,.2,.08,PAP,'P%d'%(3+((k*7+r*5)%9)),DK,.07)
                    for a in range(5):
                        for c in range(4):
                            if R.random()<.9:
                                if sh==1:b(X-.24+a*.12,.15+c*.1+r*.05,z+.08,.1,.09,.08,m,.03)
                                else:inst(BUN,X-.24+a*.12,.15+c*.1+r*.05,z+.04,.058,.07 if sh else .05,m)
            b(x,-.05,1.35,3.4,.012,1.45,GC);[b(x+u*1.7,.1,1.35,.05,.4,1.5,AL) for u in(-1,0,1)];b(x,.1,2.1,3.45,.5,.04,AL);[pack(x-1.4+k*.24,.1,2.12,.2,.24,BRD[k%4]) for k in range(6)];sheet(x+.9,.0,2.42,1.2,.4,PK[0],'PANDESAL P3',PAP,.2)
        elif i==6: # ukay-ukay: racks of shirts with sleeves, bins, hats
            CL=[plain('cl%d'%k,c,0,.95) for k,c in enumerate([(.3,.06,.05),(.08,.12,.22),(.5,.46,.38),(.1,.18,.12),(.42,.3,.14),(.12,.12,.13),(.34,.2,.24),(.2,.28,.34),(.55,.52,.5),(.3,.24,.18)])]
            for r in range(2):
                Y=.25+r*.7;Z=1.45+r*1.12;cyl((x-1.72,Y,Z+.06),(x+1.72,Y,Z+.06),.016,ST)
                for q in range(13):
                    X=x-1.56+q*.26;m=R.choice(CL);h=R.uniform(.6,.78);o=b(X,Y,Z-h/2-.05,.2,.05,h,m,.02);o.rotation_euler=(0,R.uniform(-.03,.03),R.uniform(-.5,.5));[setattr(b(X+u*.12,Y+.01,Z-.17,.09,.045,.24,m,.02),'rotation_euler',(0,u*.5,0)) for u in(-1,1)];R.random()<.4 and b(X,Y-.03,Z-.32,.13,.012,.11,R.choice(CL));cyl((X,Y,Z-.05),(X,Y,Z+.07),.006,ST)
            b(x-.7,-.02,.32,1.6,.5,.5,WOOD,.01);[setattr(b(x-1.4+R.random()*1.4,-.02+R.uniform(-.15,.15),.6+R.random()*.08,.3,.26,.08,R.choice(CL),.03),'rotation_euler',(R.uniform(-.4,.4),R.uniform(-.4,.4),R.random()*3)) for _ in range(26)];sheet(x-.7,-.285,.33,.9,.34,PAP,'P35 LAHAT',PK[0],.22)
            for q in range(5):inst(BUN,x+.55+q*.26,.2,.62,.11,.13,R.choice(CL));inst(CAN,x+.55+q*.26,.2,.61,.16,.015,CL[q])
            b(x+1.05,.2,.3,1.4,.4,.58,WOOD,.01);sheet(x+1.1,-.1,2.5,1.0,.3,PK[1],'BAGONG BALES',DK,.18)
        else:      # pisonet: coin-op PCs in plywood booths, kids on stools
            PLY=plain('ply',(.4,.27,.14),0,.7,grime=.2);b(x,.75,.78,3.4,.5,.04,PLY)
            for k in range(5):
                X=x-1.36+k*.68;b(X-.33,.75,1.2,.02,.6,1.6,PLY);b(X,.9,1.18,.5,.05,.34,DK,.01);b(X,.872,1.18,.46,.006,.3,SCR[k%3]);[b(X+R.uniform(-.14,.14),.866,1.18+R.uniform(-.1,.1),R.uniform(.04,.14),.004,R.uniform(.02,.06),R.choice((LAMP,PAP,PK[1],PK[0]))) for _ in range(5)];cyl((X,.9,.8),(X,.9,1.02),.03,DK);b(X,.7,.81,.34,.13,.02,DK);b(X,.98,1.72,.36,.25,.3,PK[0],.02);b(X,.85,1.72,.1,.01,.12,ST)
                b(X,.52,.35,.62,.02,.7,PLY)
                if k in(0,1,3):c=PK[(k*3+3)%10];inst(CAN,X,.3,.0,.14,.45,PK[3]);b(X,.32,.78,.34,.22,.52,c,.07);inst(BUN,X,.32,1.07,.1,.24,DK);inst(CAN,X,.32,1.0,.05,.1,SKN);[b(X+u*.2,.42,.86,.09,.3,.1,SKN,.03) for u in(-1,1)]
            sheet(x-.95,.0,2.55,1.4,.42,PAP,'P1 = 4 MINUTO',PK[0],.24);sheet(x+.9,.0,2.55,1.2,.42,PK[3],'PRINT P3',PAP,.26)
        aw=scan('aw%d'%i,('rusty_corrugated_iron','worn_corrugated_iron','corrugated_iron_03')[i%3],2.4,(1,1,1));o=b(x,-.52,2.93,3.74,.75,.03,aw);o.rotation_euler=(.35,0,0)
import time;print('built',len(sc.objects),time.process_time(),flush=True)
sc.render.engine='CYCLES';c=D.objects.new('c',D.cameras.new('c'));sc.collection.objects.link(c);sc.camera=c;c.data.type='ORTHO';c.data.ortho_scale=W;c.location=(W/2,-30,H/2);c.rotation_euler=(pi/2,0,0)
w=D.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.86,.92,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.85
l=D.objects.new('s',D.lights.new('s','SUN'));l.data.energy=2.1;l.data.angle=.12;l.data.color=(1,.95,.87);l.rotation_euler=(.72,.38,0);sc.collection.objects.link(l)
sc.cycles.samples=40;sc.cycles.use_denoising=True;sc.view_settings.view_transform='Standard';sc.view_settings.exposure=float(os.environ.get('EXP','0'));sc.render.resolution_x=PX;sc.render.resolution_y=round(PX*H/W);sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92;sc.render.filepath=f'{OUT}/{N}.jpg';bpy.ops.render.render(write_still=True)
from PIL import Image,ImageDraw
import json
g=Image.new('RGB',(PX//4,round(PX//4*H/W)));d=ImageDraw.Draw(g);k=PX/4/W
for x,z,ww,h in GL:
    if N=='shop' or R.random()<.5:d.rectangle([(x-ww/2)*k,(H-z-h/2)*k,(x+ww/2)*k-1,(H-z+h/2)*k-1],fill=R.choice([(255,196,120),(255,214,160),(226,232,236),(240,176,98)]))
g.save(f'{OUT}/{N}_g.png')
