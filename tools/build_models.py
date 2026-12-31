"""Blender (bpy) source for every 3D model in the game. usage: python build_models.py <outdir> [preview.png]
Blender is Z-up; models face +Y in Blender => -Z in three.js after glTF export."""
import bpy,bmesh,sys,math,os,random
from mathutils import Vector,Matrix
OUT=sys.argv[1];random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
MATS={}
def mat(n,c=(.8,.8,.8),m=0,r=.6,e=0,a=1):
    if n in MATS:return MATS[n]
    x=bpy.data.materials.new(n)
    try:x.use_nodes=True
    except Exception:pass
    b=x.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=m;b.inputs['Roughness'].default_value=r
    if e:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
    if a<1:
        b.inputs['Alpha'].default_value=a
        try:x.surface_render_method='BLENDED'
        except Exception:pass
    x.diffuse_color=(*c,a);MATS[n]=x;return x
P=dict(chrome=((.82,.84,.88),.95,.18),paint=((.75,.05,.06),.25,.35),seat2=((.9,.85,.7),0,.6),paint2=((.95,.75,.05),.2,.4),glass=((.35,.5,.55),.1,.08,0,.35),rubber=((.03,.03,.035),0,.9),dark=((.06,.06,.07),.1,.7),seat=((.45,.05,.08),0,.7),wood=((.42,.24,.12),0,.8),lamp=((1,.95,.8),0,.3,1),red=((.9,.04,.03),0,.4,.6),amber=((1,.5,.05),0,.4,.6),white=((.92,.92,.9),0,.6),
 floor=((.3,.31,.33),.5,.5),gold=((.95,.68,.2),.9,.25),skin=((.62,.39,.25),0,.75),shirt=((.8,.8,.8),0,.85),pants=((.13,.17,.3),0,.85),hair=((.025,.02,.02),0,.6),shoe=((.12,.1,.1),0,.7),leaf=((.12,.33,.08),0,.85),leaf2=((.22,.45,.1),0,.85),bark=((.28,.2,.13),0,.9),conc=((.62,.6,.56),0,.9),tin=((.5,.33,.26),.3,.6),steel=((.45,.47,.5),.7,.4),green=((.05,.35,.18),.1,.5),blue=((.05,.2,.6),.1,.5),yellow=((.95,.75,.08),0,.5),cloth=((.9,.35,.1),0,.9),stone=((.72,.66,.54),0,.9),bronze=((.2,.3,.24),.6,.5))
def M(n):
    v=P[n];return mat(n,v[0],v[1],v[2],v[3] if len(v)>3 else 0,v[4] if len(v)>4 else 1)
class B:
    """collects primitives into one mesh object with several materials"""
    def __init__(s,name):s.name=name;s.bm=bmesh.new();s.m=[]
    def _f(s,geo,m,smooth=False):
        if m not in s.m:s.m.append(m)
        i=s.m.index(m)
        for f in geo:f.material_index=i;f.smooth=smooth
    def box(s,c,d,m,bev=0,rot=None,taper=None):
        n0=set(s.bm.faces);r=bmesh.ops.create_cube(s.bm,size=1);vs=r['verts']
        for v in vs:
            v.co=Vector((v.co.x*d[0],v.co.y*d[1],v.co.z*d[2]))
            if taper and v.co.z>0:v.co.x*=taper[0];v.co.y*=taper[1]
        if bev:
            es=list({e for v in vs for e in v.link_edges});bmesh.ops.bevel(s.bm,geom=es,offset=bev,segments=2,affect='EDGES',profile=.5)
        nf=[f for f in s.bm.faces if f not in n0];nv={v for f in nf for v in f.verts}
        for v in nv:
            if rot:v.co=rot@v.co
            v.co+=Vector(c)
        s._f(nf,m,False);return s
    def cyl(s,a,b,r,m,seg=10,r2=None,cap=True):
        a=Vector(a);b=Vector(b);d=b-a;n0=set(s.bm.faces)
        q=bmesh.ops.create_cone(s.bm,cap_ends=cap,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=d.length)
        R=d.to_track_quat('Z','Y').to_matrix()
        for v in q['verts']:v.co=R@v.co+(a+b)/2
        nf=[f for f in s.bm.faces if f not in n0];s._f(nf,m,False)
        for f in nf:
            if len(f.verts)==4:f.smooth=True
        return s
    def sph(s,c,r,m,sc=(1,1,1),u=12,v=8,noise=0):
        n0=set(s.bm.faces);q=bmesh.ops.create_uvsphere(s.bm,u_segments=u,v_segments=v,radius=r)
        for w in q['verts']:
            k=1+random.uniform(-noise,noise);w.co=Vector((w.co.x*sc[0]*k,w.co.y*sc[1]*k,w.co.z*sc[2]*k))+Vector(c)
        s._f([f for f in s.bm.faces if f not in n0],m,noise==0);return s
    def quad(s,pts,m):
        f=s.bm.faces.new([s.bm.verts.new(p) for p in pts]);s._f([f],m);return s
    def prism(s,prof,x0,x1,m):   # profile in YZ extruded along X
        a=[s.bm.verts.new((x0,y,z)) for y,z in prof];b=[s.bm.verts.new((x1,y,z)) for y,z in prof];n=len(prof);fs=[]
        fs.append(s.bm.faces.new(a));fs.append(s.bm.faces.new(b[::-1]))
        for i in range(n):fs.append(s.bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n])))
        s._f(fs,m);return s
    def tube(s,pts,r,m,seg=8,closed=False):
        pts=[Vector(p) for p in pts];n=len(pts);R=[]
        up=Vector((0,0,1))
        for i,p in enumerate(pts):
            a=pts[(i-1)%n] if closed or i else p;b=pts[(i+1)%n] if closed or i<n-1 else p;t=(b-a).normalized();u=up if abs(t.z)<.94 else Vector((0,1,0));x=t.cross(u).normalized();y=x.cross(t).normalized()
            R.append([s.bm.verts.new(p+x*math.cos(k/seg*2*math.pi)*r+y*math.sin(k/seg*2*math.pi)*r) for k in range(seg)])
        F=[]
        for i in range(n if closed else n-1):
            A=R[i];C=R[(i+1)%n]
            for k in range(seg):F.append(s.bm.faces.new((A[k],A[(k+1)%seg],C[(k+1)%seg],C[k])))
        if not closed:F.append(s.bm.faces.new(R[0]));F.append(s.bm.faces.new(R[-1][::-1]))
        s._f(F,m,True);return s
    def grid(s,rows,m,smooth=True):   # rows of points -> smooth sheet
        V=[[s.bm.verts.new(p) for p in r] for r in rows];F=[s.bm.faces.new((V[i][j],V[i][j+1],V[i+1][j+1],V[i+1][j])) for i in range(len(V)-1) for j in range(len(V[0])-1)];s._f(F,m,smooth);return V
    def lathe(s,c,prof,m,seg=28,ax=1):   # prof = (x along axle, radius); axle on X
        V=[[s.bm.verts.new((c[0]+x*ax,c[1]+math.cos(k/seg*2*math.pi)*r,c[2]+math.sin(k/seg*2*math.pi)*r)) for k in range(seg)] for x,r in prof];F=[]
        for i in range(len(V)-1):
            for k in range(seg):F.append(s.bm.faces.new((V[i][k],V[i][(k+1)%seg],V[i+1][(k+1)%seg],V[i+1][k])))
        if prof[-1][1]<.03:F.append(s.bm.faces.new(V[-1]))
        s._f(F,m,True);return s
    def done(s,parent=None,loc=(0,0,0)):
        bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces);me=bpy.data.meshes.new(s.name);s.bm.to_mesh(me);s.bm.free()
        for m in s.m:me.materials.append(M(m))
        o=bpy.data.objects.new(s.name,me);bpy.context.scene.collection.objects.link(o);o.location=loc
        if parent:o.parent=parent
        return o
def empty(n,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(n,None);bpy.context.scene.collection.objects.link(o);o.location=loc
    if parent:o.parent=parent
    return o
def wheel(name,par,loc,r=.42,w=.24,cap='chrome',seg=18):
    b=B(name);b.cyl((-w/2,0,0),(w/2,0,0),r,'rubber',seg);b.cyl((-w/2-.012,0,0),(w/2+.012,0,0),r*.62,cap,12);b.cyl((-w/2-.05,0,0),(w/2+.05,0,0),r*.2,'dark',8)
    for i in range(6):
        a=i*math.pi/3
        for sx in(-1,1):b.box((sx*(w/2+.016),math.cos(a)*r*.42,math.sin(a)*r*.42),(.02,r*.16,r*.16),'dark')
    return b.done(par,loc)
def hwheel(name,par,loc,out,r=.42,w=.25):
    b=B(name);h=w/2
    b.lathe((0,0,0),[(-h*.8,r*.6),(-h,r*.78),(-h*.92,r*.95),(-h*.6,r),(0,r*1.004),(h*.6,r),(h*.92,r*.95),(h,r*.78),(h*.8,r*.6)],'rubber',30)
    for k in range(30):   # tread blocks
        a=k/30*2*math.pi
        for x in(-h*.45,h*.45):b.box((x,math.cos(a)*r*1.0,math.sin(a)*r*1.0),(h*.62,.045,.02),'dark',0,Matrix.Rotation(a-math.pi/2,3,'X'))
    b.lathe((0,0,0),[(h*1.0,r*.80),(h*1.05,r*.74),(h*1.0,r*.67)],'white',30,out)
    b.lathe((0,0,0),[(h*.8,r*.66),(h*.86,r*.62),(h*.3,r*.56),(h*.2,r*.3)],'paint2',26,out);b.lathe((0,0,0),[(h*.82,r*.665),(h*1.0,r*.63),(h*.84,r*.59)],'chrome',26,out)
    b.lathe((0,0,0),[(h*.2,r*.44),(h*.75,r*.40),(h*1.05,r*.30),(h*1.25,r*.13),(h*1.42,.0251),(h*1.44,.001)],'chrome',22,out)
    for k in range(6):
        a=k*math.pi/3;b.cyl((out*h*.25,math.cos(a)*r*.5,math.sin(a)*r*.5),(out*h*.75,math.cos(a)*r*.5,math.sin(a)*r*.5),.02,'chrome',6)
    b.lathe((0,0,0),[(-h*.7,r*.62),(-h*.6,r*.1),(-h*.6,.001)],'dark',14,out)
    return b.done(par,loc)
# ------------------------------------------------------------------ hero jeepney (6.6 m x 2.0 m x 2.5 m)
def jeepney():
    R=empty('jeepney');b=B('jeep_body');pi=math.pi;A=lambda t,n:[t[0]+(t[1]-t[0])*i/(n-1) for i in range(n)]
    b.box((0,-.6,.62),(1.4,5.6,.14),'dark');b.box((0,-1.35,.74),(1.94,3.9,.05),'floor')
    for i in range(13):b.box((0,.3-i*.27,.772),(.86,.02,.012),'chrome')      # ribbed aisle
    # bonnet: crowned, tapering, with stainless centre and louvres
    def bon(y,o=0,k=1):
        f=max(0,(y-1.28)/1.56);w=(.58-.07*f**1.5)*k;zt=1.45-.05*f-.13*max(0,f-.72)**1.4*3+o;zs=.98;L=[]
        for i in range(17):
            a=pi*i/16;c,s=math.cos(a),math.sin(a);L.append((w*math.copysign(abs(c)**.5,c),y,zs+(zt-zs)*abs(s)**.62))
        return [(w,y,.72)]+L+[(-w,y,.72)]
    b.grid([bon(y) for y in(1.24,1.6,2.0,2.3,2.5,2.66,2.78,2.84)],'paint')
    b.grid([[(x,y,z+.012) for x,y_,z in bon(y,.0,1)[6:14]] for y in(1.3,1.7,2.1,2.4,2.6,2.74,2.8)],'chrome')
    b.tube([(0,y,bon(y)[9][2]+.022) for y in(1.3,1.7,2.1,2.4,2.6,2.74,2.82)],.014,'gold',6)
    for s in(-1,1):
        for i in range(7):b.box((s*.578,1.5+i*.12,1.12),(.02,.05,.2),'chrome',.008,Matrix.Rotation(s*.25,3,'Z'))
        b.tube([(s*.6,1.28,1.32),(s*.585,2.0,1.29),(s*.53,2.78,1.2)],.012,'chrome',6)
    # radiator shell + grille
    sh=lambda k,y:[(math.copysign(abs(math.cos(a))**.55,math.cos(a))*.56*k,y,.98+math.copysign(abs(math.sin(a))**.6,math.sin(a))*.40*k) for a in[2*pi*i/28 for i in range(28)]]
    b.tube(sh(1,2.88),.045,'chrome',10,True);b.tube(sh(.86,2.9),.016,'gold',6,True)
    b.box((0,2.84,.98),(1.0,.05,.7),'dark')
    for i in range(11):x=-.42+i*.084;h=.66*(1-abs(x)**3*2.2);b.cyl((x,2.895,.98-h/2),(x,2.895,.98+h/2),.017,'chrome',6)
    b.box((0,2.92,.98),(.98,.03,.05),'chrome',.01)
    b.cyl((0,2.9,.98),(0,2.955,.98),.13,'chrome',20);b.cyl((0,2.95,.98),(0,2.965,.98),.108,'paint2',20)
    for k in range(5):
        a=pi/2+k*2*pi/5;b.box((math.cos(a)*.045,2.972,.98+math.sin(a)*.045),(.03,.012,.085),'chrome',.003,Matrix.Rotation(-(a-pi/2),3,'Y'))
    for s in(-1,1):
        # sweeping front fender over the wheel, rolled lip, chrome bead
        cy,cz=2.08,.46;rows=[];lip=[]
        for i in range(19):
            a=math.radians(-6+i*(186)/18);e=max(0,-math.cos(a));ro=.62+.05*math.sin(a);y=cy-math.cos(a)*ro*-1 if 0 else cy+math.cos(a)*(ro+.16*max(0,math.cos(a))**2)-.0;z=cz+math.sin(a)*(ro+.02);
            rows.append([(s*.5,y,z+.03),(s*.62,y,z+.045),(s*.78,y,z+.045),(s*.92,y,z+.02),(s*1.0,y,z-.03),(s*1.025,y,z-.085)]);lip.append((s*1.025,y,z-.085))
        b.grid(rows if s>0 else [r[::-1] for r in rows],'paint');b.grid([[(x-s*.004,y,z-.03) for x,y,z in r] for r in rows],'dark');b.tube(lip,.017,'chrome',7)
        b.tube([(s*.8,cy+math.cos(math.radians(t))*.68,cz+math.sin(math.radians(t))*.70+.05) for t in range(40,150,15)],.012,'chrome',6)
        # headlamp pods
        hx,hy,hz=s*.77,2.80,1.17
        b.sph((hx,hy-.05,hz),.17,'chrome',(1,1.35,1),18,12)
        ring=[(hx+math.cos(a)*.158,hy+.135,hz+math.sin(a)*.158) for a in[2*pi*i/22 for i in range(22)]];b.tube(ring,.026,'chrome',8,True)
        b.sph((hx,hy+.1,hz),.142,'lamp',(1,.5,1),18,10)
        b.grid([[(hx+math.cos(a)*k,hy+y,hz+math.sin(a)*k+.01) for a in[pi*(.12+.76*i/9) for i in range(10)]] for y,k in((.06,.19),(.25,.2))],'chrome')
        b.cyl((s*.9,2.44,1.18),(s*.9,2.56,1.18),.034,'chrome',10,.022);b.sph((s*.9,2.57,1.18),.03,'amber',(1,1.3,1),8,6)
        b.cyl((s*.36,3.1,.82),(s*.36,3.16,.82),.085,'chrome',14);b.cyl((s*.36,3.16,.82),(s*.36,3.175,.82),.072,'amber',14)
        # body side: crowned panel, beltline and sill mouldings
        rows=[[(s*(.965+.035*math.sin(pi*t)),y,.70+t*.6) for t in A((0,1),7)] for y in(.62,.0,-.7,-1.4,-2.0,-2.6,-3.3)];b.grid(rows,'paint')
        for z,r in((1.31,.026),(.70,.026),(1.245,.009),(.765,.009)):b.tube([(s*.99,.62,z),(s*.99,-3.3,z)],r,'chrome',8)
        b.box((s*.965,-1.35,1.0),(.02,3.9,.58),'dark')
        # rear wheel arch
        ar=[(s*1.02,-2.0+math.cos(a)*.52,.44+math.sin(a)*.52) for a in[pi*(-.02+1.04*i/16) for i in range(17)]];b.tube(ar,.022,'chrome',7)
        f=b.bm.faces.new([b.bm.verts.new((s*1.012,y,z)) for x,y,z in ar]);b._f([f],'dark')
        b.grid([[(s*.99,y,z+.0),(s*1.1,-2.0+(y+2)*1.05,.44+(z-.44)*1.06)] for x,y,z in ar],'paint')
        # running board
        b.box((s*.96,.62,.5),(.24,1.45,.05),'chrome',.015);[b.box((s*.96,.05+i*.16,.53),(.2,.05,.014),'dark') for i in range(8)]
        b.cyl((s*1.0,1.3,.52),(s*1.0,1.34,.75),.02,'chrome',6)
        # pillars and window rails
        for y in(.6,-.25,-1.1,-1.95,-2.8,-3.27):b.tube([(s*.975,y,1.3),(s*.965,y,2.06)],.021,'chrome',8)
        b.tube([(s*.985,.6,1.5),(s*.985,-3.27,1.5)],.01,'chrome',6)
        rows=[[(s*(.985+.02*math.sin(pi*t)),y,2.02+t*.17) for t in A((0,1),5)] for y in(.64,-1.3,-3.36)];b.grid(rows,'paint2');b.tube([(s*1.0,.64,2.02),(s*1.0,-3.36,2.02)],.014,'chrome',6)
        # cowl/door
        b.prism([(1.28,.72),(1.28,1.42),(.62,1.3),(.62,.72)],s*.9,s*.98,'paint');b.tube([(s*.96,1.27,1.4),(s*.95,.98,2.18)],.032,'chrome',8);b.tube([(s*.985,1.26,1.43),(s*.985,.62,1.31)],.02,'chrome',7)
        # benches in tufted vinyl
        for i in range(14):
            y=.02-i*.235;m='seat' if i%2 else 'paint2';b.box((s*.7,y,1.09),(.46,.225,.13),m,.045);b.box((s*.925,y,1.36),(.09,.225,.36),m,.04)
        b.box((s*.72,-1.52,.9),(.36,3.3,.28),'dark');b.tube([(s*.47,.1,1.02),(s*.47,-3.12,1.02)],.014,'chrome',6)
        b.tube([(s*.38,.15,2.12),(s*.38,.08,1.99),(s*.38,-3.05,1.99),(s*.38,-3.12,2.12)],.018,'chrome',8)
        for y in(-.8,-1.6,-2.4):b.cyl((s*.38,y,1.99),(s*.38,y,2.2),.011,'chrome',6)
        # mirrors
        b.tube([(s*.97,1.2,1.5),(s*1.13,1.32,1.56),(s*1.2,1.32,1.78)],.014,'chrome',6);b.sph((s*1.22,1.33,1.76),.13,'chrome',(.62,.3,1.05),14,10);b.quad([(s*1.15,1.285,1.67),(s*1.29,1.285,1.67),(s*1.29,1.285,1.85),(s*1.15,1.285,1.85)],'glass')
        # rear corner panels with triple lamps and grab bars
        rows=[[(s*x,-3.33-.03*math.sin(pi*(x-.6)/.4),z) for x in A((.6,1.0),5)] for z in(.68,1.0,1.33)];b.grid(rows,'paint');b.tube([(s*.6,-3.345,.68),(s*.6,-3.345,2.05)],.024,'chrome',8);b.tube([(s*1.0,-3.34,.68),(s*.985,-3.34,2.1)],.024,'chrome',8);b.tube([(s*.6,-3.35,1.33),(s*1.0,-3.35,1.33)],.02,'chrome',8)
        for z,m,r in((1.19,'red',.075),(1.0,'amber',.06),(.83,'lamp',.052)):
            b.cyl((s*.8,-3.34,z),(s*.8,-3.40,z),r+.02,'chrome',18);b.sph((s*.8,-3.395,z),r,m,(1,.45,1),14,8)
        b.tube([(s*.55,-3.36,.95),(s*.53,-3.46,1.05),(s*.53,-3.46,1.75),(s*.55,-3.36,1.86)],.018,'gold',8)
        b.box((s*.82,-2.62,.44),(.36,.02,.36),'dark')                          # mud flap
        b.tube([(s*.62,-3.45,2.22),(s*.8,-3.47,2.2),(s*1.03,-3.4,2.12)],.014,'gold',6)
        for i in range(5):b.sph((s*(.2+i*.17),1.36,2.725),.026,'amber' if i%2 else 'lamp',u=8,v=6)
    b.box((0,1.27,1.2),(1.84,.05,.46),'paint');b.box((0,1.14,1.4),(1.78,.26,.08),'dark',.03);b.box((0,1.03,1.33),(1.78,.03,.12),'paint2',.01);b.tube([(-.88,1.01,1.39),(.88,1.01,1.39)],.012,'chrome',6)
    for x in(-.56,-.46,-.36):b.cyl((x,1.03,1.335),(x,1.005,1.335),.04,'chrome',14);b.cyl((x,1.006,1.335),(x,1.0,1.335),.033,'white',14)
    b.box((.1,1.0,1.335),(.24,.04,.075),'dark',.01);b.box((.1,.978,1.345),(.13,.01,.025),'amber')
    # coin tray with barya, shifter, garland, rosary
    b.box((.12,.92,1.42),(.42,.16,.04),'wood',.01)
    for i in range(16):b.cyl((-.05+(i%8)*.045,.88+(i//8)*.06,1.442),(-.05+(i%8)*.045,.88+(i//8)*.06,1.45+.006*(i%3)),.018,'gold' if i%2 else 'chrome',8)
    b.tube([(0,.72,.78),(.01,.7,1.0),(.0,.6,1.2)],.014,'chrome',7);b.sph((0,.6,1.23),.042,'red',u=12,v=8)
    b.box((0,1.02,2.02),(.34,.03,.1),'chrome',.02)
    for i in range(17):
        a=pi*i/16;b.sph((math.cos(a)*.1,.99,1.96-math.sin(a)*.17),.016,'white',u=6,v=5)
    b.sph((0,.99,1.76),.03,'gold',u=8,v=6)
    b.quad([(-.88,1.24,1.44),(.88,1.24,1.44),(.88,1.0,2.12),(-.88,1.0,2.12)],'glass');b.cyl((0,1.24,1.44),(0,1.0,2.12),.018,'chrome',6);b.tube([(-.9,1.25,1.44),(.9,1.25,1.44)],.024,'chrome',8)
    for s in(-1,1):b.tube([(s*.4,1.24,1.46),(s*.18,1.15,1.72)],.008,'dark',5)
    b.tube([(-.96,1.02,2.14),(.96,1.02,2.14)],.035,'chrome',8)
    # crowned roof with drooping visor nose, stainless gutter
    X=A((-1.05,1.05),15);cr=lambda x:2.41-.2*abs(x/1.05)**3.2
    Y=[(1.62,-.17),(1.52,-.09),(1.38,-.03),(1.2,0),(.3,.012),(-1,.02),(-2.4,.012),(-3.3,0),(-3.46,-.04),(-3.54,-.1)]
    b.grid([[(x,y,cr(x)+o) for x in X] for y,o in Y],'paint');b.grid([[(x*.985,y,cr(x)+o-.05) for x in X] for y,o in Y],'white')
    b.tube([(x,1.62,cr(x)-.195) for x in X],.022,'chrome',8);b.tube([(x,-3.54,cr(x)-.125) for x in X],.022,'chrome',8)
    for s in(-1,1):b.tube([(s*1.05,y,2.21+o-.02) for y,o in Y],.024,'chrome',8)
    # signboard light box + twin air horns
    b.box((0,1.27,2.5),(1.7,.16,.34),'paint2',.02);b.tube([(-.87,1.36,2.32),(-.87,1.36,2.68),(.87,1.36,2.68),(.87,1.36,2.32)],.02,'chrome',8,True)
    for s in(-1,1):b.tube([(s*.87,1.3,2.5),(s*.97,1.1,2.46),(s*.99,.7,2.36)],.03,'chrome',8)
    for x,l in((-.62,.5),(-.5,.38)):b.cyl((x,.5,2.5),(x,.5+l*.7,2.5),.018,'chrome',10);b.cyl((x,.5+l*.7,2.5),(x,.5+l,2.5),.018,'chrome',14,.07,False);b.box((x,.55,2.45),(.05,.05,.1),'dark')
    # rear header (runtime lettering), steps, bumpers
    b.grid([[(x,-3.42-.02*math.cos(x*1.4),z) for x in A((-.98,.98),9)] for z in(2.02,2.12,2.22)],'paint2');b.tube([(-.98,-3.43,2.02),(.98,-3.43,2.02)],.018,'chrome',7)
    b.tube([(-1.0,2.82,.62),(-.9,3.04,.62),(0,3.1,.62),(.9,3.04,.62),(1.0,2.82,.62)],.085,'chrome',12)
    b.tube([(-.58,3.12,.62),(-.58,3.14,.98),(-.5,3.14,1.05),(.5,3.14,1.05),(.58,3.14,.98),(.58,3.12,.62)],.03,'chrome',10);b.tube([(-.58,3.14,.84),(.58,3.14,.84)],.018,'chrome',8)
    b.tube([(-1.0,-3.2,.62),(-.92,-3.46,.62),(0,-3.48,.62),(.92,-3.46,.62),(1.0,-3.2,.62)],.07,'chrome',12)
    for y,z in((-3.62,.5),(-3.44,.74)):
        b.box((0,y,z),(1.0,.26,.035),'floor',.01);[b.box((-.42+i*.12,y,z+.022),(.05,.2,.012),'chrome') for i in range(8)]
    b.tube([(.72,-2.4,.44),(.72,-3.3,.42),(.72,-3.58,.40)],.04,'chrome',12)       # tailpipe
    # driver bench
    for x in(-.62,-.46,-.30,.22,.38,.54):b.box((x,.42,1.03),(.155,.5,.15),'seat',.05);b.box((x,.18,1.36),(.155,.12,.52),'seat',.05)
    b.cyl((-.46,1.1,1.25),(-.46,.86,1.42),.028,'dark',8)
    b.done(R)
    sw=B('steering');sw.tube([(math.cos(a)*.205,0,math.sin(a)*.205) for a in[2*pi*i/28 for i in range(28)]],.017,'dark',8,True)
    for a in(pi/2+pi,pi/6,5*pi/6):sw.cyl((0,0,0),(math.cos(a)*.2,0,math.sin(a)*.2),.011,'chrome',6)
    sw.sph((0,0,0),.045,'chrome',(1,.5,1),12,8)
    o=sw.done(R,(-.46,.85,1.43));o.rotation_euler=(math.radians(-35),0,0)
    for n,x,y in(('wheel_FL',-.88,2.08),('wheel_FR',.88,2.08),('wheel_RL',-.93,-2.0),('wheel_RR',.93,-2.0)):hwheel(n,R,(x,y,.42),-1 if x<0 else 1)
    # --- purchasable parts
    h=B('up_horses')
    for x in(-.27,0,.27):   # rearing horses on the bonnet
        z=1.45;y=2.3;h.sph((x,y,z+.16),.055,'chrome',(.7,1.8,1),12,8);h.tube([(x,y+.07,z+.18),(x,y+.13,z+.26),(x,y+.15,z+.33)],.03,'chrome',8);h.sph((x,y+.2,z+.33),.032,'chrome',(.7,1.7,.85),10,8);h.box((x,y+.11,z+.31),(.012,.05,.12),'gold',.004)
        for a,p in((.06,[(.13,.12),(.17,.05)]),(.05,[(.10,.07),(.08,0)]),(-.06,[(-.1,.08),(-.08,0)]),(-.07,[(-.15,.07),(-.17,0)])):h.tube([(x,y+a,z+.13)]+[(x,y+q,z+w) for q,w in p],.012,'chrome',6)
        h.tube([(x,y-.09,z+.19),(x,y-.17,z+.2),(x,y-.22,z+.12)],.014,'chrome',6);h.box((x,y,z),(.07,.4,.015),'gold',.005)
    h.done(R)
    h=B('up_rack')
    for s in(-1,1):
        h.tube([(s*.88,.4,2.3),(s*.88,.4,2.6),(s*.88,-3.2,2.6),(s*.88,-3.2,2.3)],.022,'chrome',8);h.tube([(s*.88,.4,2.5),(s*.88,-3.2,2.5)],.012,'chrome',6)
        for y in(-.5,-1.4,-2.3):h.cyl((s*.88,y,2.32),(s*.88,y,2.6),.014,'chrome',6)
    for y in(.4,-.5,-1.4,-2.3,-3.2):h.tube([(-.88,y,2.47),(.88,y,2.47)],.014,'chrome',6)
    h.box((-.35,-1.0,2.66),(.7,.8,.34),'wood',.03);h.box((.42,-1.9,2.62),(.55,.75,.28),'cloth',.09);h.box((-.35,-2.2,2.6),(.6,.6,.24),'yellow',.09);h.cyl((.4,-.6,2.52),(.4,-.6,2.78),.2,'blue',14)
    h.done(R)
    h=B('up_lights')
    for s in(-1,1):
        for i in range(15):h.sph((s*1.075,1.2-i*.32,2.215),.027,('amber','lamp','red')[i%3],u=8,v=6)
        for i in range(12):h.sph((s*1.03,.5-i*.32,1.345),.02,('red','amber','lamp')[i%3],u=6,v=5)
        h.cyl((s*.5,1.5,2.78),(s*.5,1.6,2.78),.085,'chrome',14);h.cyl((s*.5,1.6,2.78),(s*.5,1.612,2.78),.074,'lamp',14)
    for i in range(9):h.sph((-.8+i*.2,-3.56,2.33-.12*abs((i-4)/4)**3),.03,('amber','red')[i%2],u=8,v=6)
    h.done(R)
    h=B('up_visor');h.grid([[(x,y,2.23+z-.03*abs(x)**3) for x in A((-1.0,1.0),11)] for y,z in((1.55,0),(1.75,-.05),(1.9,-.13))],'chrome');h.grid([[(x,y,2.215+z-.03*abs(x)**3) for x in A((-1.0,1.0),11)] for y,z in((1.55,0),(1.75,-.05),(1.9,-.13))],'dark')
    for i in range(11):h.box((-.9+i*.18,1.9,2.06),(.12,.015,.07),'paint2',.004)
    h.done(R)
    h=B('up_curtain')
    for s in(-1,1):
        for i in range(24):h.box((s*(.955+.012*(i%2)),.52-i*.16,1.93),(.02,.15,.19-.03*(i%2)),'cloth' if i%2 else 'yellow',.006)
        h.tube([(s*.96,.56,2.03),(s*.96,-3.25,2.03)],.01,'gold',6)
    h.done(R)
    h=B('up_speakers')
    for s in(-1,1):
        for y,d in((-3.05,1),(.1,-1)):
            h.box((s*.66,y,2.0),(.4,.26,.3),'dark',.03);h.cyl((s*.66,y+d*.13,2.0),(s*.66,y+d*.145,2.0),.125,'chrome',20);h.cyl((s*.66,y+d*.145,2.0),(s*.66,y+d*.15,2.0),.105,'dark',20);h.sph((s*.66,y+d*.145,2.0),.045,'red',(1,.5,1),10,6)
    h.done(R)
    h=B('up_antenna')
    for s in(-1,1):
        h.tube([(s*.95,2.5,1.1),(s*.98,2.42,1.7),(s*1.05,2.2,2.3),(s*1.12,1.8,2.8)],.008,'chrome',5)
        for k,(m,y,z) in enumerate((('red',2.2,2.3),('yellow',2.03,2.52),('blue',1.85,2.74))):h.box((s*(1.06+.02*k),y-.12,z),(.008,.24,.13),m)
        for i in range(4):h.box((s*(.99+i*.008),2.38-.03*i,1.75+.1*i),(.012,.05,.07),('cloth','yellow')[i%2])
    h.done(R)
    h=B('up_wings')
    h.sph((0,3.05,1.42),.055,'gold',(1,1,1.5),12,8);h.sph((0,3.1,1.52),.035,'gold',(1,1.3,1),10,8);h.cyl((0,3.13,1.515),(0,3.18,1.5),.014,'amber',6,.003)
    for s in(-1,1):
        for i in range(7):h.box((s*(.09+i*.062),3.04-.012*i,1.45+.03*i-.004*i*i),(.05,.018,.24-.018*i),'gold',.006,Matrix.Rotation(s*(.25+.1*i),3,'Y'))
    h.done(R)
    return R
# light version of the jeepney for traffic
def jeeplo():
    R=empty('jeeplo');b=B('jeep_body');rx=lambda a:Matrix.Rotation(math.radians(a),3,'X')
    # chassis + floor
    b.box((0,-.6,.62),(1.5,5.6,.16),'dark');b.box((0,-1.35,.74),(1.96,3.9,.07),'floor')
    # hood (long willys nose)
    b.prism([(1.28,.72),(2.78,.72),(2.86,1.0),(2.8,1.27),(1.28,1.4)],-.56,.56,'paint')
    b.prism([(1.28,1.4),(2.8,1.27),(2.72,1.33),(1.28,1.47)],-.42,.42,'chrome')
    # grille
    b.box((0,2.88,.98),(1.16,.07,.6),'chrome',.02)
    for i in range(7):b.box((-.42+i*.14,2.925,.98),(.05,.03,.46),'dark')
    # fenders
    for s in(-1,1):
        b.prism([(1.4,.95),(1.62,1.12),(2.45,1.12),(2.86,.88),(2.9,.72),(2.78,.72),(2.4,1.0),(1.7,1.0),(1.5,.72),(1.4,.72)],s*.56,s*.99,'paint')
        b.prism([(1.62,1.12),(2.45,1.12),(2.45,1.15),(1.62,1.15)],s*.6,s*.97,'chrome')
        b.box((s*.93,.75,.62),(.16,1.3,.08),'chrome',.01)
        b.cyl((s*.77,2.72,1.16),(s*.77,2.95,1.16),.15,'chrome',14);b.cyl((s*.77,2.95,1.16),(s*.77,2.97,1.16),.125,'lamp',14)
        b.cyl((s*.77,2.86,.86),(s*.77,2.93,.86),.075,'amber',10)
        # lower body side
        b.box((s*.98,-1.35,.99),(.05,3.9,.56),'paint',.015);b.box((s*1.005,-1.35,1.29),(.03,3.9,.07),'chrome');b.box((s*1.005,-1.35,.735),(.03,3.9,.07),'chrome')
        b.box((s*1.01,-1.35,1.01),(.012,3.7,.12),'paint2')
        # windows pillars
        for y in(.6,-.25,-1.1,-1.95,-2.8,-3.27):b.box((s*.975,y,1.68),(.05,.06,.76),'chrome')
        # upper side band
        b.box((s*.985,-1.35,2.1),(.05,3.95,.16),'paint2',.01);b.box((s*1.01,-1.35,2.02),(.02,3.95,.03),'chrome')
        # cowl/door zone
        b.prism([(1.28,.72),(1.28,1.42),(.62,1.3),(.62,.72)],s*.9,s*.98,'paint')
        b.prism([(1.28,1.38),(1.28,1.44),(1.0,2.2),(.95,2.2),(1.2,1.44)],s*.9,s*.98,'chrome')
        # rear lamps
        b.cyl((s*.8,-3.32,1.05),(s*.8,-3.37,1.05),.085,'red',12);b.cyl((s*.8,-3.32,.84),(s*.8,-3.37,.84),.06,'amber',10)
        # interior benches
        b.box((s*.7,-1.55,1.08),(.44,3.3,.12),'seat',.03);b.box((s*.7,-1.55,.9),(.4,3.3,.28),'dark');b.box((s*.93,-1.55,1.36),(.06,3.3,.3),'seat',.02)
        b.cyl((s*.38,.1,1.98),(s*.38,-3.1,1.98),.018,'chrome',6)
        for y in(-.4,-1.2,-2.0,-2.8):b.cyl((s*.38,y,1.98),(s*.38,y,2.12),.012,'chrome',5)
        # side mirror
        b.cyl((s*.95,1.15,1.6),(s*1.2,1.25,1.68),.015,'chrome',5);b.box((s*1.24,1.24,1.7),(.16,.04,.24),'chrome',.015)
        # rear step & fender skirt
        b.box((s*.86,-3.29,1.68),(.2,.06,.76),'chrome')
    b.box((0,1.27,1.2),(1.84,.05,.46),'paint');b.box((0,1.16,1.38),(1.8,.28,.07),'dark',.02)          # firewall, dash
    b.quad([(-.88,1.24,1.44),(.88,1.24,1.44),(.88,1.0,2.12),(-.88,1.0,2.12)],'glass');b.cyl((0,1.24,1.44),(0,1.0,2.12),.022,'chrome',6)
    b.box((0,1.05,2.16),(1.98,.14,.1),'chrome',.02)
    # roof: gently arched slab
    prof=[]
    b2=[(-1.02,2.17),(-.98,2.29),(-.6,2.37),(0,2.4),(.6,2.37),(.98,2.29),(1.02,2.17)]
    bm=b.bm;ys=(1.22,-3.42);rows=[[bm.verts.new((x,y,z)) for x,z in b2] for y in ys];fs=[bm.faces.new((rows[0][i],rows[0][i+1],rows[1][i+1],rows[1][i])) for i in range(6)];fs+=[bm.faces.new(rows[0]),bm.faces.new(rows[1][::-1]),bm.faces.new((rows[0][0],rows[1][0],rows[1][6],rows[0][6]))];b._f(fs,'paint')
    for s in(-1,1):b.box((s*1.02,-1.1,2.19),(.03,4.64,.05),'chrome')
    # signboard box above windshield (canvas text added at runtime on 'sign')
    b.box((0,1.27,2.5),(1.7,.16,.34),'paint2',.02);b.box((0,1.27,2.69),(1.74,.18,.03),'chrome')
    # bumpers
    b.box((0,3.02,.66),(1.9,.12,.16),'chrome',.03);b.box((0,-3.42,.66),(1.9,.12,.14),'chrome',.03);b.box((0,-3.5,.5),(.9,.3,.05),'floor')
    for s in(-1,1):b.cyl((s*.5,3.06,.58),(s*.5,3.06,.95),.03,'chrome',8)
    b.cyl((-.55,3.06,.93),(.55,3.06,.93),.025,'chrome',8)
    # driver seat + wheel column
    b.box((-.46,.42,1.02),(.5,.5,.14),'seat',.04);b.box((-.46,.2,1.36),(.5,.1,.56),'seat',.04);b.box((.42,.42,1.02),(.62,.5,.14),'seat',.04);b.box((.42,.2,1.3),(.62,.1,.44),'seat',.04)
    b.cyl((-.46,1.1,1.25),(-.46,.86,1.42),.025,'dark',6);b.cyl((0,.75,.78),(0,.62,1.15),.015,'chrome',5);b.sph((0,.62,1.17),.035,'dark',u=8,v=6)
    # rear roof ladder, rosary / dash saint
    b.cyl((.05,1.12,1.42),(.05,1.12,1.52),.03,'gold',6);b.sph((.05,1.12,1.55),.025,'gold',u=6,v=5)
    b.done(R)
    sw=B('steering')
    for i in range(16):
        a=i*math.pi/8;c=(i+1)*math.pi/8;sw.cyl((math.cos(a)*.2,0,math.sin(a)*.2),(math.cos(c)*.2,0,math.sin(c)*.2),.016,'dark',5)
    for a in(0,2.09,4.19):sw.cyl((0,0,0),(math.sin(a)*.2,0,math.cos(a)*.2),.011,'chrome',5)
    o=sw.done(R,(-.46,.85,1.43));o.rotation_euler=(math.radians(-35),0,0)
    for n,x,y in(('wheel_FL',-.86,2.08),('wheel_FR',.86,2.08),('wheel_RL',-.84,-2.0),('wheel_RR',.84,-2.0)):wheel(n,R,(x,y,.42))
    return R
# ------------------------------------------------------------------ people: jointed, assembled + coloured at runtime
def person():
    R=empty('person');hip=empty('hip',R,(0,0,.86))
    b=B('torso');b.box((0,0,.29),(.36,.21,.5),'shirt',.07,None,(1.12,1));b.box((0,0,.02),(.33,.21,.16),'pants',.05);b.cyl((0,.0,.52),(0,.01,.63),.05,'skin',8);b.done(hip)
    hd=empty('head',hip,(0,.01,.62));b=B('head_mesh')
    b.sph((0,.01,.12),.115,'skin',(.88,.98,1.12),14,10);b.sph((0,.125,.105),.02,'skin',(.8,1,1),6,5)
    for s in(-1,1):b.sph((s*.042,.112,.135),.0125,'dark',u=6,v=5);b.sph((s*.103,.0,.12),.024,'skin',(.5,1,1.2),6,5);b.box((s*.042,.115,.165),(.035,.012,.008),'hair')
    b.box((0,.117,.063),(.045,.012,.01),'seat');b.done(hd)
    def hair(n,fn):
        q=B(n);fn(q);q.done(hd)
    hair('hair_short',lambda q:q.sph((0,-.015,.165),.122,'hair',(.92,1.0,.86),12,8))
    hair('hair_long',lambda q:(q.sph((0,-.018,.165),.125,'hair',(.95,1.0,.9),12,8),q.box((0,-.085,.0),(.2,.08,.34),'hair',.035)))
    hair('hair_bun',lambda q:(q.sph((0,-.015,.165),.122,'hair',(.93,1,.86),12,8),q.sph((0,-.11,.22),.055,'hair',u=8,v=6)))
    hair('hat_cap',lambda q:(q.sph((0,-.01,.185),.126,'cloth',(.93,1.0,.72),12,8),q.box((0,.14,.185),(.17,.13,.014),'cloth',.005)))
    hair('hat_straw',lambda q:(q.cyl((0,0,.2),(0,0,.215),.24,'yellow',16),q.cyl((0,0,.21),(0,0,.31),.12,'yellow',12,.09)))
    hair('hat_hard',lambda q:(q.sph((0,0,.185),.135,'yellow',(.95,1.05,.8),12,8),q.cyl((0,.01,.18),(0,.01,.19),.155,'yellow',14)))
    hair('hat_nurse',lambda q:(q.sph((0,-.015,.165),.122,'hair',(.93,1,.86),12,8),q.box((0,.0,.27),(.15,.09,.06),'white',.01)))
    hair('hat_crown',lambda q:(q.sph((0,-.018,.165),.125,'hair',(.95,1.0,.9),12,8),q.box((0,-.085,0),(.2,.08,.34),'hair',.035),q.cyl((0,.02,.25),(0,.03,.31),.085,'gold',10,.105,False)))
    hair('hat_veil',lambda q:(q.sph((0,-.02,.15),.135,'white',(.95,1,1),12,8),q.box((0,-.1,-.05),(.28,.07,.42),'white',.03)))
    hair('acc_shades',lambda q:(q.box((-.042,.125,.137),(.066,.016,.04),'dark',.006),q.box((.042,.125,.137),(.066,.016,.04),'dark',.006),q.box((0,.122,.145),(.2,.01,.008),'dark')))
    hair('acc_mask',lambda q:q.box((0,.1,.075),(.13,.05,.075),'blue',.02))
    for n,fn in dict(acc_towel=lambda q:(q.box((-.12,.0,.53),(.09,.26,.03),'white',.01),q.box((-.12,.125,.4),(.09,.025,.25),'white',.01)),
        acc_chain=lambda q:[q.sph((math.cos(a)*.1,.105+.012*math.sin(a),.44+math.sin(a)*.09),.011,'gold',u=5,v=4) for a in [math.pi+i*math.pi/8 for i in range(9)]],
        acc_bag=lambda q:(q.box((0,-.17,.33),(.3,.15,.38),'blue',.05),q.box((-.12,.0,.35),(.05,.24,.4),'blue'),q.box((.12,.0,.35),(.05,.24,.4),'blue')),
        acc_belly=lambda q:q.sph((0,.1,.2),.16,'shirt',(1,.9,1)),
        acc_skirt=lambda q:q.cyl((0,0,-.36),(0,0,.08),.25,'pants',12,.17),
        acc_basket=lambda q:(q.cyl((0,.3,.12),(0,.3,.3),.16,'wood',12,.21),*[q.sph((math.cos(a)*.1,.3+math.sin(a)*.1,.33),.07,('leaf2','yellow','red')[int(a)%3],u=7,v=5) for a in(0,1.3,2.6,3.9,5.2)])).items():
        q=B(n);fn(q);q.done(hip)
    for s,n in((-1,'L'),(1,'R')):
        a=empty('arm'+n,hip,(s*.215,0,.5));b=B('arm%s_u'%n);b.cyl((0,0,.02),(0,0,-.27),.052,'shirt',8,.042);b.done(a)
        e=empty('elbow'+n,a,(0,0,-.27));b=B('arm%s_l'%n);b.cyl((0,0,.01),(0,0,-.24),.038,'skin',8,.03);b.sph((0,0,-.28),.045,'skin',(.7,1,1.2),8,6);b.done(e)
        l=empty('leg'+n,hip,(s*.09,0,-.02));b=B('leg%s_u'%n);b.cyl((0,0,.02),(0,0,-.42),.078,'pants',8,.058);b.done(l)
        k=empty('knee'+n,l,(0,0,-.42));b=B('leg%s_l'%n);b.cyl((0,0,.01),(0,0,-.36),.056,'pants',8,.042);b.box((0,.04,-.385),(.09,.24,.075),'shoe',.02);b.done(k)
    return R
# ------------------------------------------------------------------ traffic
def carbody(n,L,W,prof,cab,win,wr=.32,wy=(1.25,-1.3),paint='paint',extra=None):
    R=empty(n);b=B(n+'_b');b.prism(prof,-W/2,W/2,paint);b.prism(cab,-W/2+.08,W/2-.08,'glass_d' if 0 else 'dark');
    ys=[p[0] for p in cab];zs=[p[1] for p in cab];top=max(zs);tp=[p[0] for p in cab if p[1]==top]
    b.box((0,(max(tp)+min(tp))/2,top+.02),(W-.2,max(tp)-min(tp)+.06,.05),paint,.015)
    fy=max(p[0] for p in prof);ry=min(p[0] for p in prof)
    for s in(-1,1):b.box((s*(W/2-.25),fy+.005,.72),(.34,.03,.13),'lamp');b.box((s*(W/2-.22),ry-.005,.8),(.28,.03,.13),'red')
    b.box((0,fy+.01,.5),(W*.6,.03,.14),'dark')
    for y in wy:
        for s in(-1,1):b.cyl((s*(W/2-.2),y,wr),(s*(W/2+.02),y,wr),wr,'rubber',12);b.cyl((s*(W/2),y,wr),(s*(W/2+.03),y,wr),wr*.55,'steel',8)
    if extra:extra(b)
    b.done(R);return R
def loft(n,st,wy,wr=.33,paint='paint',extra=None):
    # st: stations rear->front of (y, halfwidth, zbottom, zbelt, zroof, roofhalfwidth); cabin where roof>belt
    R=empty(n);b=B(n+'_b');bm=b.bm;rings=[]
    def sec(y,w,z0,zb,zr,rw):
        c=zr>zb+.03;m=(z0+zb)/2
        L=[(w*.86,z0),(w*.98,z0+.1),(w,m),(w*.985,zb-.05),(w*.93,zb)]+([(rw*1.03,zr-.1),(rw*.93,zr-.02),(rw*.45,zr+.015)] if c else [(w*.8,zb+.012),(w*.6,zb+.025),(w*.3,zb+.035)])
        return [bm.verts.new((x,y,z)) for x,z in L]+[bm.verts.new((-x,y,z)) for x,z in L[::-1]]
    fine=[]
    for a,c in zip(st,st[1:]):
        for k in range(2):fine.append([p+(q-p)*k/2 for p,q in zip(a,c)])
    fine.append(st[-1]);rings=[sec(*q) for q in fine];G=[];Pn=[]
    for i in range(len(rings)-1):
        cab=(fine[i][4]>fine[i][3]+.03) or (fine[i+1][4]>fine[i+1][3]+.03);slope=abs(fine[i][4]-fine[i+1][4])>.1 and cab
        for j in range(15):
            f=bm.faces.new((rings[i][j],rings[i][j+1],rings[i+1][j+1],rings[i+1][j]))
            side=j in(4,10)
            (G if cab and (side or (slope and 4<j<10)) else Pn).append(f)
        f=bm.faces.new((rings[i][15],rings[i][0],rings[i+1][0],rings[i+1][15]));Pn.append(f)
    Pn.append(bm.faces.new(rings[0]));Pn.append(bm.faces.new(rings[-1][::-1]));b._f(Pn,paint,True);b._f(G,'glassd',True)
    for f in Pn[-2:]:f.smooth=False
    y0,y1=st[0][0],st[-1][0];w=st[len(st)//2][1];zb=st[-2][3]
    for s in(-1,1):
        b.box((s*(st[-1][1]-.2),y1-.015,st[-1][3]-.12),(.36,.06,.13),'lamp',.02);b.box((s*(st[0][1]-.16),y0+.01,st[0][3]-.14),(.26,.05,.2),'red',.02)
        b.box((s*(w+.09),.28*(y1-y0)/2+.0,st[len(st)//2][3]+.04),(.16,.1,.12),paint,.03)
        for y in(.1,-.75):b.box((s*(w+.002),y,st[len(st)//2][3]-.1),(.02,.15,.03),'chrome')
        for y in wy:
            b.cyl((s*(w-.3),y,wr+.02),(s*(w+.006),y,wr+.02),wr+.07,'dark',18);b.cyl((s*(w-.2),y,wr),(s*(w+.012),y,wr),wr,'rubber',18);b.cyl((s*w,y,wr),(s*(w+.022),y,wr),wr*.66,'steel',14);b.cyl((s*w,y,wr),(s*(w+.03),y,wr),wr*.16,'dark',8)
    b.box((0,y1+.01,st[-1][2]+.16),(w*1.3,.05,.16),'dark',.01);b.box((0,y1+.015,st[-1][3]-.12),(w*.9,.04,.1),'dark',.01);b.box((0,y1+.03,st[-1][2]+.14),(.42,.02,.13),'white');b.box((0,y0-.015,st[0][3]-.16),(.42,.02,.13),'white')
    if extra:extra(b)
    b.done(R);return R
P['glassd']=((.03,.045,.055),.4,.08)
def traffic():
    o=[]
    SED=[(-2.15,.74,.36,.8,.8,.5),(-2.05,.83,.26,.98,.98,.5),(-1.55,.86,.22,1.0,1.0,.58),(-.95,.87,.22,.98,1.42,.62),(-.1,.87,.22,.96,1.47,.64),(.45,.87,.22,.94,1.4,.62),(1.15,.86,.22,.93,.94,.58),(1.75,.83,.24,.84,.84,.5),(2.08,.76,.28,.72,.72,.45),(2.18,.68,.34,.62,.62,.4)]
    SUV=[(-2.25,.8,.42,1.05,1.05,.6),(-2.2,.86,.36,1.08,1.6,.66),(-1.8,.9,.32,1.08,1.78,.7),(-.3,.91,.32,1.06,1.82,.72),(.5,.91,.32,1.05,1.74,.7),(1.2,.9,.32,1.05,1.07,.66),(1.95,.88,.34,.98,.98,.6),(2.22,.82,.38,.86,.86,.5),(2.3,.75,.44,.72,.72,.5)]
    VAN=[(-2.4,.8,.38,1.0,1.0,.66),(-2.36,.86,.32,1.05,1.85,.7),(-1.9,.87,.3,1.05,1.95,.74),(.6,.87,.3,1.02,1.96,.74),(1.15,.87,.3,1.0,1.84,.72),(1.85,.85,.3,.98,1.0,.66),(2.25,.8,.34,.86,.86,.55),(2.35,.72,.4,.7,.7,.5)]
    def tx(b):b.box((0,-.1,1.56),(.44,.18,.14),'yellow',.02)
    o.append(loft('sedan',SED,(1.32,-1.3)));o.append(loft('taxi',SED,(1.32,-1.3),paint='white',extra=tx));o.append(loft('suv',SUV,(1.42,-1.35),.38));o.append(loft('van',VAN,(1.5,-1.5)))
    # city bus
    def bx(b):
        for s in(-1,1):
            b.box((s*1.24,-.3,2.15),(.03,9.6,.8),'dark');
            for i in range(8):b.box((s*1.255,-4.6+i*1.28,2.15),(.02,.08,.8),'paint')
        b.box((0,5.42,1.95),(2.2,.03,1.3),'dark');b.box((0,5.44,2.75),(1.6,.03,.24),'amber')
    o.append(carbody('bus',10.8,2.5,[(-5.4,.4),(5.4,.4),(5.4,2.95),(5.2,3.05),(-5.3,3.05),(-5.4,2.9)],[(5.0,3.05),(4.6,3.15),(-4.6,3.15),(-5.0,3.05)],0,.48,(3.5,-3.3),extra=bx))
    def tk(b):b.box((0,-1.1,1.75),(2.2,4.2,1.9),'white',.03);b.box((0,-1.1,1.4),(2.23,4.1,.25),'blue')
    o.append(carbody('truck',6.4,2.1,[(-3.2,.5),(3.2,.5),(3.2,1.4),(3.0,1.5),(1.3,1.5),(1.3,.85),(-3.2,.85)],[(3.05,1.45),(2.7,2.2),(1.35,2.2),(1.3,1.45)],0,.42,(2.2,-2.0),paint='blue',extra=tk))
    # modern (PUVMP) jeep
    def mj(b):
        for s in(-1,1):b.box((s*1.09,-.4,1.75),(.03,5.2,.75),'dark')
        b.box((0,3.27,1.75),(1.9,.03,.95),'dark');b.box((0,3.29,2.4),(1.5,.03,.24),'amber')
    o.append(carbody('modernjeep',6.5,2.2,[(-3.25,.4),(3.25,.4),(3.25,2.4),(3.0,2.6),(-3.25,2.6)],[(2.6,2.6),(2.3,2.8),(-1.0,2.8),(-1.4,2.6)],0,.4,(2.2,-2.1),extra=mj))
    # motorcycle rider
    def moto(par=None,n='moto'):
        R=empty(n);b=B(n+'_b');
        for y in(.62,-.62):b.cyl((-.05,y,.29),(.05,y,.29),.29,'rubber',14);b.cyl((-.06,y,.29),(.06,y,.29),.14,'steel',8)
        b.box((0,0,.55),(.2,.8,.24),'paint',.05);b.box((0,-.3,.75),(.22,.7,.1),'dark',.03);b.cyl((0,.62,.3),(0,.45,1.0),.03,'steel',6);b.cyl((-.32,.42,1.0),(.32,.42,1.0),.02,'dark',6);b.box((0,.56,.85),(.16,.1,.16),'lamp',.02);b.box((0,-.68,.75),(.1,.04,.06),'red')
        b.box((0,-.12,1.12),(.36,.22,.55),'shirt',.06);b.sph((0,-.08,1.56),.14,'blue',(1,1.1,1),10,8);b.box((0,.05,1.57),(.18,.05,.08),'dark',.01)
        for s in(-1,1):b.cyl((s*.2,-.1,1.3),(s*.28,.38,1.04),.045,'shirt',6);b.cyl((s*.1,-.1,.85),(s*.17,.25,.72),.07,'pants',6);b.cyl((s*.17,.25,.72),(s*.15,.08,.32),.055,'pants',6)
        return R,b
    R,b=moto();b.done(R);o.append(R)
    R,b=moto(n='tricycle')   # Philippine tricycle: sidecar on the right
    b.prism([(-.75,.3),(.8,.3),(.95,.7),(.75,.95),(-.75,.95)],.42,1.4,'paint2');b.box((.91,-.05,1.72),(1.1,1.8,.06),'paint',.02);b.box((.0,-.3,1.95),(1.0,1.3,.04),'paint',.01)
    for x,y in((.46,.78),(1.36,.78),(.46,-.78),(1.36,-.78)):b.cyl((x,y,.9),(x,y,1.7),.022,'chrome',5)
    b.box((.91,-.35,.85),(.8,.4,.1),'seat',.03);b.box((.91,-.6,1.1),(.8,.08,.45),'seat',.02);b.cyl((1.42,-.1,.27),(1.5,-.1,.27),.27,'rubber',12);b.box((.91,.93,.62),(.3,.03,.12),'lamp')
    b.quad([(.46,.8,.95),(1.36,.8,.95),(1.36,.75,1.65),(.46,.75,1.65)],'glass');b.done(R);o.append(R)
    return o
# ------------------------------------------------------------------ street props
def props():
    o=[]
    def one(n,fn):
        R=empty(n);b=B(n+'_m');fn(b);b.done(R);o.append(R)
    def palm(b):
        p=Vector((0,0,0))
        for i in range(6):q=p+Vector((.08+.03*i,0,1.15));b.cyl(p,q,.17-.013*i,'bark',7,.155-.013*i);p=q
        for k in range(9):
            a=k*math.tau/9+.2;d=Vector((math.cos(a),math.sin(a),0));u=Vector((-d.y,d.x,0));prev=p;pw=.1
            for j in range(1,5):
                c=p+d*(j*.62)+Vector((0,0,.55*math.sin(j*.75)-.11*j*j*.55));w=(.34,.36,.24,.03)[j-1]
                b.quad([prev-u*pw+Vector((0,0,-.08)),prev,c,c-u*w+Vector((0,0,-.12))],'leaf2');b.quad([prev,prev+u*pw+Vector((0,0,-.08)),c+u*w+Vector((0,0,-.12)),c],'leaf');prev=c;pw=w
        for k in range(4):b.sph(p+Vector((math.cos(k*1.6)*.2,math.sin(k*1.6)*.2,-.15)),.12,'leaf2',u=6,v=5)
    one('palm',palm)
    def tree(b):
        b.cyl((0,0,0),(.1,0,2.2),.2,'bark',7,.14);b.cyl((.1,0,2.0),(.9,.3,3.4),.1,'bark',5,.05);b.cyl((.1,0,2.0),(-.8,-.3,3.5),.1,'bark',5,.05)
        for c,r in(((0,0,4.2),1.6),((1.1,.4,3.7),1.15),((-1.1,-.3,3.8),1.2),((.2,-1.0,3.6),1.1),((-.1,1.0,3.7),1.1)):b.sph(c,r,'leaf' if r>1.15 else 'leaf2',(1,1,.8),8,6,.09)
    one('tree',tree)
    def pine(b):
        b.cyl((0,0,0),(0,0,9),.24,'bark',7,.06)
        for i in range(7):
            z=3+i*1.05;r=2.1-i*.25;b.cyl((0,0,z),(0,0,z+1.3),r,'leaf',9,r*.15,False)
    one('pine',pine)
    def pole(b):
        b.cyl((0,0,0),(0,0,8.5),.15,'conc',8,.1)
        b.box((0,0,8.0),(1.9,.1,.12),'wood');b.box((0,0,7.3),(1.5,.1,.12),'wood')
        for x in(-.85,-.4,.4,.85):b.cyl((x,0,8.05),(x,0,8.25),.045,'white',6)
        b.cyl((.38,0,6.2),(.38,0,7.0),.23,'steel',10);b.box((0,.12,1.9),(.26,.12,.36),'steel',.01)
        b.cyl((0,0,7.7),(0,1.9,8.0),.04,'steel',6);b.box((0,2.0,7.97),(.2,.5,.08),'lamp')
        for i in range(5):b.cyl((0,.0,5.4+i*.05),(.5+.1*i,.1*i,5.3-i*.1),.02,'rubber',4)
    one('pole',pole)
    def stop(b):   # waiting shed
        for x in(-1.6,1.6):
            for y in(-.6,):b.cyl((x,y,0),(x,y,2.5),.07,'steel',6)
        b.box((0,-.2,2.55),(3.8,1.7,.1),'blue',.02);b.box((0,-.62,.5),(3.0,.4,.08),'wood',.02);b.box((0,-.75,1.5),(3.2,.04,.9),'paint2')
        for x in(-1.2,1.2):b.box((x,-.62,.24),(.08,.36,.46),'conc')
    one('waitingshed',stop)
    def cart(b):    # fishball / taho cart
        b.box((0,0,.85),(1.3,.75,.5),'paint',.02);b.box((0,0,1.12),(1.36,.8,.04),'steel');b.cyl((-.3,0,1.14),(-.3,0,1.2),.22,'dark',12);b.cyl((.3,0,1.14),(.3,0,1.3),.12,'steel',10)
        for x in(-.55,.55):b.cyl((x,-.45,.3),(x,-.38,.3),.3,'rubber',12);b.cyl((x,.38,.3),(x,.45,.3),.3,'rubber',12)
        b.cyl((0,0,1.1),(0,0,2.4),.03,'steel',6);b.cyl((0,0,2.1),(0,0,2.55),1.15,'red',10,.05,False)
    one('cart',cart)
    def sari(b):    # sari-sari store
        b.box((0,-.2,1.3),(3.4,2.4,2.6),'conc');b.box((0,1.02,1.6),(2.6,.04,1.3),'dark');b.box((0,1.12,.95),(2.8,.3,.08),'wood');b.box((0,1.35,2.5),(3.8,1.3,.05),'tin',0,Matrix.Rotation(-.18,3,'X'));b.box((0,1.05,2.75),(3.2,.08,.5),'red')
        for i in range(13):
            for j in range(3):b.box((-1.2+i*.2,1.06,1.2+j*.42),(.13,.03,.26),('red','yellow','green','blue','white','cloth')[(i*5+j*3)%6])
        for i in range(8):b.cyl((-1.05+i*.3,1.12,1.0),(-1.05+i*.3,1.12,1.22),.07,('green','red','yellow')[i%3],8)
    one('sarisari',sari)
    def light(b):
        b.cyl((0,0,0),(0,0,5.4),.09,'steel',8);b.cyl((0,0,5.2),(-3.2,0,5.5),.06,'steel',6);b.box((-3.1,.02,5.2),(.36,.24,1.0),'dark',.03);b.box((0,.02,3.2),(.32,.24,.9),'dark',.03)
    one('trafficlight',light)
    def cone(b):b.box((0,0,.03),(.4,.4,.05),'dark');b.cyl((0,0,.05),(0,0,.7),.15,'cloth',10,.03);b.cyl((0,0,.32),(0,0,.45),.105,'white',10,.08)
    one('cone',cone)
    def barrier(b):
        b.box((0,0,.85),(2.2,.06,.3),'yellow');
        for i in range(5):b.box((-.9+i*.45,.035,.85),(.2,.02,.3),'dark')
        for x in(-.9,.9):b.box((x,0,.45),(.08,.5,.08),'steel');b.cyl((x,0,0),(x,0,1),.04,'steel',6)
    one('barrier',barrier)
    def gas(b):
        for x in(-3.2,3.2):b.cyl((x,0,0),(x,0,4.6),.2,'white',10)
        b.box((0,0,4.8),(10,6,.55),'red',.04);b.box((0,0,4.62),(10.1,6.1,.12),'white')
        for x in(-3.2,3.2):b.box((x,1.0,.95),(.7,.5,1.7),'yellow',.04);b.box((x,1.27,1.35),(.5,.03,.4),'dark');b.box((x,.5,.1),(1.4,2.6,.2),'conc')
    one('gasstation',gas)
    # ---- landmarks (stylised)
    def church(b):   # Quiapo Church-like: cream baroque facade, twin belfries, dome
        b.box((0,-16,7),(22,36,14),'stone');b.box((0,2.6,8),(16,1.4,16),'stone',.1);b.prism([(2,16),(3.2,16),(3.2,16.1),(2,16.1)],-8,8,'white')
        b.cyl((0,2.0,16),(0,3.2,16),4.2,'stone',20);b.cyl((0,3.1,11.5),(0,3.4,11.5),1.7,'dark',18)
        for s in(-1,1):
            b.box((s*10.4,1.5,9),(5,5,18),'stone',.08);b.box((s*10.4,1.5,18.2),(5.6,5.6,.6),'white');b.box((s*10.4,1.5,20.5),(3.8,3.8,4),'stone');b.cyl((s*10.4,1.5,22.5),(s*10.4,1.5,25.5),2.4,'tin',12,.1);b.box((s*10.4,1.5,26.2),(.14,.14,1.6),'gold');b.box((s*10.4,1.5,26.4),(.8,.14,.14),'gold')
            for z in(5,11):b.box((s*10.4,4.05,z),(1.5,.1,3),'dark')
            b.box((s*10.4,3.45,20.4),(1.2,.1,2.4),'dark')
            for x in(2.6,5.2,7.6):b.cyl((s*x,3.6,0),(s*x,3.6,7.4),.35,'white',10)
        b.box((0,3.5,7.6),(16.4,.8,.5),'white');b.box((0,3.4,2.6),(3.4,.2,5.2),'wood')
        for s in(-1,1):b.box((s*5.4,3.4,2.2),(2.2,.2,4.2),'wood')
        b.cyl((0,-22,13),(0,-22,18),6,'stone',18);b.sph((0,-22,18),6.1,'tin',(1,1,.85),18,10);b.box((0,-22,24.4),(.16,.16,2),'gold')
    one('church',church)
    def bagcath(b):  # Baguio Cathedral: pink twin spires + rose window
        b.box((0,-15,6),(15,32,12),'cath');b.prism([(-31,12),(1,12),(1,12.1),(-31,12.1)],-7.5,7.5,'white')
        for s in(-1,1):
            b.quad([(0,1.02,17),(s*7.7,1.02,12),(s*7.7,-31,12),(0,-31,17)],'tin');b.box((s*8.6,1.5,9),(4,4,18),'cath',.05);b.cyl((s*8.6,1.5,18),(s*8.6,1.5,26),2.7,'white',4,.05);b.box((s*8.6,1.5,26.8),(.12,.12,1.8),'white')
            for z in(5,10,15):b.box((s*8.6,3.55,z),(1,.1,2.6),'dark')
        b.prism([(.9,12),(1.4,12),(1.4,12.01),(.9,12.01)],-7,7,'cath');b.quad([(-7.6,1.2,12),(7.6,1.2,12),(0,1.2,17.2),(0,1.2,17.2001)],'cath')
        b.cyl((0,1.0,9.5),(0,1.35,9.5),2.2,'blue',20)
        for x in(-3,0,3):b.box((x,1.1,2),(1.9,.2,4),'wood')
        for i in range(8):b.box((0,3+i*.6,-.2-i*.25),(12,1,.5),'conc')
    P['cath']=((.88,.62,.6),0,.85)
    one('cathedral',bagcath)
    def obl(b):    # UP Oblation-inspired monument (figure with open arms)
        b.cyl((0,0,0),(0,0,.4),5,'conc',28);b.cyl((0,0,.4),(0,0,.45),4.6,'blue',28);b.sph((0,0,.4),1.9,'stone',(1,1,1.1),10,7,.12);b.box((0,0,2.0),(1.2,1.2,1.2),'stone',.1)
        b.cyl((-.16,0,2.5),(-.14,0,4.2),.17,'bronze',8,.22);b.cyl((.16,0,2.5),(.14,0,4.2),.17,'bronze',8,.22);b.box((0,.02,4.95),(.78,.42,1.5),'bronze',.16);b.sph((0,.02,6.05),.26,'bronze',(.9,1,1.15),10,8)
        for s in(-1,1):b.cyl((s*.38,0,5.5),(s*1.75,.15,5.75),.13,'bronze',8,.08)
    one('oblation',obl)
    def arch(b):   # fiesta welcome arch
        for s in(-1,1):b.box((s*8.5,0,3),(1,1,6),'white',.05);b.box((s*8.5,0,6.3),(1.3,1.3,.5),'red')
        b.box((0,0,6.6),(17.5,.6,1.5),'paint2',.05);b.box((0,0,7.45),(17.8,.8,.18),'red');b.box((0,0,5.8),(17.8,.8,.14),'red')
        for i in range(11):b.sph((-8+i*1.6,0,7.7),.2,('red','yellow','blue')[i%3],u=8,v=6)
    one('arch',arch)
    def lrt(b):
        b.box((0,0,.75),(2.6,14,.35),'steel',.05);b.box((0,0,2.1),(2.6,14.4,2.4),'white',.15);b.box((0,0,2.4),(2.64,13.6,.9),'dark');b.box((0,0,1.35),(2.65,14.3,.22),'yellow')
        b.box((0,7.22,2.4),(2.0,.05,.9),'dark')
    one('train',lrt)
    return o
def export(objs,fn):
    bpy.ops.object.select_all(action='DESELECT')
    def sel(o):
        o.select_set(True)
        for c in o.children:sel(c)
    for o in objs:sel(o)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,fn),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_texcoords=False,export_animations=False,export_skins=False,export_morph=False)
    print(fn,os.path.getsize(os.path.join(OUT,fn))//1024,'KB')
JL=jeeplo();J=jeepney();H=person();TR=traffic();PR=props()
export([J],'jeepney.glb');export([JL],'jeeplo.glb');export([H],'person.glb');export(TR,'traffic.glb');export(PR,'props.glb')
if len(sys.argv)>2:
    x=0
    sc=bpy.context.scene
    H.location=(30,2,0);JL.location=(-14,3,0)
    for c in H.children_recursive:
        if c.name.startswith(('hair','hat','acc')) and c.name not in('hair_short','acc_towel'):c.hide_render=True
    for i,t in enumerate(TR):t.location=(6+i*3.4,(-1)**i*2,0)
    big={'church','cathedral'}
    for i,t in enumerate(PR):t.location=((-40+i*8,-30,0) if t.name not in big else ((-60,-60,0) if t.name=='church' else (10,-70,0)))
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.75,.95,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
    l=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN'));l.data.energy=3.5;l.rotation_euler=(.8,.2,.6);sc.collection.objects.link(l)
    f=B('gr');f.box((0,-20,-.05),(400,400,.1),'conc');f.done()
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam
    sc.render.engine='CYCLES';sc.cycles.samples=10;sc.cycles.use_denoising=False;sc.render.resolution_x=1000;sc.render.resolution_y=560
    for i,(p,t,ln) in enumerate([((-5.5,8.5,3.2),(0,0,1.2),38),((-6,-8,3.6),(0,0,1.2),38),((13,11,3.2),(13,0,.9),26),((-10,10,14),(5,-34,3),30)][:int(os.environ.get('VIEWS','2'))]):
        cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();cam.data.lens=ln
        sc.render.filepath=sys.argv[2]+f'_{i}.png';bpy.ops.render.render(write_still=True)
