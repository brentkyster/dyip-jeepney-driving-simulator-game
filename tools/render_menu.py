"""Main menu: the driver's seat of a jeepney at first light, path-traced in Blender Cycles.
LAYER=in renders the cabin with alpha, LAYER=out the street, ON=1 the ignition-on state; hotspot positions go to <out>.json
usage: python render_menu.py <texdir> <skydir> <out.jpg> <wide|tall> [samples] [scale%]
Textures and sky: Poly Haven, CC0."""
import bpy,sys,math,os,random,glob
from mathutils import Vector
TX,SKY,OUT,SHAPE=sys.argv[1:5];SMP=int(sys.argv[5]) if len(sys.argv)>5 else 96;SC=int(sys.argv[6]) if len(sys.argv)>6 else 100
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));random.seed(7);pi=math.pi
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import cyc;from cyc import *;sc=cyc.init(TX)
# --- jeep
def jeep(loc,rz,paint,trim):
    bpy.ops.object.select_all(action='DESELECT');n0=set(D.objects);bpy.ops.import_scene.gltf(filepath=R+'/models/jeepney.glb');new=[o for o in D.objects if o not in n0]
    mm=dict(paint=paint,paint2=trim,chrome=CH,glass=GL,rubber=RB,dark=DK,seat=SE,seat2=SE2,lamp=LP,gold=CH,floor=FLR,steel=ST,red=RD,amber=AM,white=WH)
    for o in new:
        if o.type=='MESH':
            for s in o.material_slots:
                k=s.material.name.split('.')[0]
                if k in mm:s.material=mm[k]
            if len(o.data.polygons)>40:
                k=o.modifiers.new('b','BEVEL');k.width=.006;k.segments=2;k.limit_method='ANGLE';k.angle_limit=.7;k.harden_normals=False
        if o.parent is None:o.location=loc;o.rotation_mode='XYZ';o.rotation_euler=(0,0,rz)
    return new
CH=plain('chrome_',(.78,.79,.8),1,.1,grime=.22);GL=glass('g');RB=plain('rub',(.018,.018,.019),0,.72,grime=.2);DK=plain('dk',(.02,.02,.022),.2,.6);SE=plain('se',(.16,.035,.03),0,.45);SE2=plain('se2',(.35,.31,.25),0,.5)
LP=plain('lp',(1,.86,.66),0,.1,e=5);FLR=plain('fl',(.35,.36,.37),1,.35,grime=.3);ST=plain('st',(.4,.41,.42),1,.35,grime=.3);RD=plain('rd',(.5,.02,.015),0,.15,e=.6);AM=plain('am',(.75,.28,.03),0,.15,e=.5);WH=plain('wh',(.72,.7,.65),0,.5)
MAR=plain('mar',(.13,.012,.014),.2,.32,coat=1,grime=.18);CRM=plain('crm',(.62,.55,.42),0,.4,coat=.6,grime=.2);GRN=plain('grn',(.02,.07,.055),.2,.35,coat=1,grime=.2)
LAYER=os.environ.get('LAYER','all');ON=os.environ.get('ON')=='1'
FT=os.environ.get('SIGNFONT');K=plain('k',(.02,.02,.02),0,.5)
import bmesh
from bpy_extras.object_utils import world_to_camera_view as proj
JX,JY=1.2,7.2
cab=jeep((0,0,0),0,MAR,CRM)
for o in list(cab):
    if o.name.startswith('up_') or o.name.startswith('steering'):D.objects.remove(o,do_unlink=True);cab.remove(o)
for o in cab: # clear the simple game dashboard out of the way
    if o.type=='MESH' and 'body' in o.name:
        bm=bmesh.new();bm.from_mesh(o.data);T=o.matrix_world;k=[]
        for f in bm.faces:
            c=T@f.calc_center_median()
            if abs(c.x)<.935 and .5<c.y<1.262 and 1.13<c.z<2.075 or c.y>1.0 and c.z>1.6 and not(.9<abs(c.x)<1.0 and c.y<1.26):k.append(f)
        bmesh.ops.delete(bm,geom=k,context='FACES');bm.to_mesh(o.data);bm.free()
n0=set(D.objects);HOT={}
def P3(c,m):c.data.materials.clear();c.data.materials.append(m);return c
LE=scan('le','leather_red_02',.35,(.34,.3,.3));PM=scan('pm','rusty_painted_metal',.9,(.42,.16,.15),val=.75);WD=plain('wd_',(.16,.075,.03),0,.38,coat=.35,grime=.25);BL=plain('bl',(.012,.012,.013),0,.3,coat=.3);CRB=plain('crb',(.66,.6,.47),0,.5,grime=.2)
INK=plain('ink',(.05,.012,.012),0,.6);BRS=plain('brs',(.62,.42,.16),1,.28,grime=.3);NIK=plain('nik',(.62,.61,.58),1,.27,grime=.3)
MIR=plain('mir',(.86,.88,.88),1,.012);DF=plain('df',(.5,.47,.4) if not ON else (.9,.72,.42),0,.5,e=.02 if not ON else .9);NED=plain('ned',(.75,.05,.02),0,.4,e=.2 if not ON else 1.2);DSP=plain('dsp',(.05,.03,.012) if not ON else (1,.42,.08),0,.3,e=0 if not ON else 3);SCR=plain('scr',(.01,.01,.01),0,.08,coat=1)
def rbox(c,d,m,bev=.006,rx=0,rz=0):
    o=box(c,d,m,bev=bev);o.modifiers[-1].segments=4;o.rotation_euler=(rx,0,rz);bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.shade_smooth_by_angle(angle=.6);return o
def torus(c,R,r,m,rot=(0,0,0),n=64):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=n,minor_segments=14,location=c,rotation=rot);o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def ball(c,r,m,sc_=(1,1,1),u=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=c,segments=u,ring_count=u//2);o=bpy.context.object;o.scale=sc_;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def tube(pts,r,m,cyc=False):
    c=D.curves.new('tb','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=5;c.resolution_u=10;s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1);s.use_cyclic_u=cyc
    for p,q in zip(s.bezier_points,pts):p.co=q;p.handle_left_type=p.handle_right_type='AUTO'
    o=D.objects.new('tb',c);sc.collection.objects.link(o);c.materials.append(m);return o
# dash: padded ledge, painted steel fascia leaning back, chrome strip
rbox((0,1.135,1.425),(1.84,.27,.05),LE,.02);tl=-.2;FY=lambda z:.985+(z-1.2)*.16
rbox((0,1.03,1.285),(1.84,.05,.25),PM,.012,tl*.8);rbox((0,1.006,1.395),(1.84,.014,.012),CH,.004);rbox((0,.972,1.165),(1.84,.02,.014),CH,.004)
# gauges
def dial(x,z,r,txt,ang,n):
    y=FY(z)-.004;q=(pi/2+tl*.8,0,0);N=Vector((0,-1,-.17)).normalized()
    cyl(Vector((x,y,z))-N*.01,Vector((x,y,z))+N*.012,r*1.12,BL);torus(Vector((x,y,z))+N*.013,r*1.05,r*.075,CH,q);cyl(Vector((x,y,z)),Vector((x,y,z))+N*.0135,r*.98,DF)
    U=Vector((0,-.17,1)).normalized();X=Vector((1,0,0));C=Vector((x,y,z))+N*.0145
    for i in range(n+1):
        a=pi*1.25-pi*1.5*i/n;d=X*math.cos(a)+U*math.sin(a);cyl(C+d*r*.8,C+d*r*(.93),r*.014,K)
        if r>.05 and i%2==0:text(str(i*10),C+d*r*.62,q,r*.2,K,FT)
    text(txt,C-U*r*.42,q,r*.17,K,FT);d=X*math.cos(ang)+U*math.sin(ang);cyl(C+N*.003-d*r*.15,C+N*.003+d*r*.78,r*.022,NED);cyl(C,C+N*.008,r*.09,BL)
dial(-.46,1.30,.066,'km/h',pi*1.25,10);dial(-.615,1.285,.042,'E      F',1.9 if ON else pi*1.2,4);dial(-.305,1.285,.042,'C      H',2.3 if ON else pi*1.2,4)
# thin-rim bakelite wheel, horn ring
Wc=Vector((-.46,.80,1.36));ax=Vector((0,-.80,.6)).normalized();q=ax.to_track_quat('Z','Y').to_euler();torus(Wc,.205,.0125,BL,q,96);torus(Wc+ax*.012,.118,.0045,CH,q)
u=Vector((1,0,0));v=ax.cross(u)
for a in(pi*.5+pi,pi*.02,pi*.98):d=u*math.cos(a)+v*math.sin(a);cyl(Wc-ax*.012,Wc+d*.2,.007,CH)
ball(Wc-ax*.002,.038,BL,(1,1,.55)).rotation_euler=q;torus(Wc+ax*.012,.03,.003,CH,q);cyl(Wc-ax*.02,Wc-ax*.3,.02,BL)
# ignition: barrel, key, ring, leather tag
kx,kz=-.155,1.315;ky=FY(kz)-.006;cyl((kx,ky+.01,kz),(kx,ky-.014,kz),.021,CH);cyl((kx,ky-.014,kz),(kx,ky-.017,kz),.015,NIK)
kr=0 if not ON else -.75;R_=lambda x,z:(kx+x*math.cos(kr)+z*math.sin(kr),kz-x*math.sin(kr)+z*math.cos(kr))
def kb(w,h,y0,y1,x=0,z=0,m=BRS,b=.0015):
    c=R_(x,z);o=rbox((c[0],ky-(y0+y1)/2,c[1]),(w,y1-y0,h),m,b);o.rotation_euler=(0,kr,0);return o
kb(.0035,.011,.012,.03);o=ball((kx,ky-.05,kz),.019,BRS,(.13,1.05,1));o.rotation_euler=(0,kr,0)
torus((kx,ky-.066,kz-.016),.017,.0014,NIK,(.3,pi/2,0));rbox((kx+.004,ky-.066,kz-.072),(.03,.005,.078),LE,.003,.05);text('PSD 1953',(kx+.004,ky-.0695,kz-.072),(pi/2+.05,-pi/2,0),.0135,CRB,FT)
HOT['key']=(kx,ky-.05,kz)
# radio
rx,rz=.12,1.315;y=FY(rz);rbox((rx,y+.0,rz),(.225,.05,.074),BL,.005,tl*.8);rbox((rx,y-.0255,rz+.006),(.108,.003,.032),SCR,.001,tl*.8);text('FM 98.0',(rx,y-.0278,rz+.006),(pi/2+tl*.8,0,0),.024,DSP,FT)
for s in(-1,1):cyl((rx+s*.086,y-.02,rz+.002),(rx+s*.086,y-.047,rz-.002),.0155,CH);torus((rx+s*.086,y-.03,rz),.018,.0016,BL,(pi/2+tl*.8,0,0))
for i in range(6):rbox((rx-.043+i*.0172,y-.028,rz-.023),(.0135,.007,.0085),NIK,.0015,tl*.8)
HOT['radio']=(rx,y-.03,rz)
for i in range(4):rbox((.33+i*.05,FY(1.32)-.012,1.32),(.012,.03,.022),NIK,.003,.3*(1 if i%2 else -1));cyl((.33+i*.05,FY(1.32)+.01,1.32),(.33+i*.05,FY(1.32)-.007,1.32),.013,BL)
rbox((.66,1.0,1.29),(.34,.03,.14),PM,.008,tl*.8);rbox((.66,.98,1.335),(.05,.018,.012),CH,.004)
# coin tray on the ledge
tx,ty,tz=(.10 if SHAPE=='wide' else -.03),1.075,1.452
rbox((tx,ty,tz+.004),(.36,.13,.008),WD,.002)
for a,b,c,d in((0,.063,.36,.007),(0,-.063,.36,.007),(.178,0,.007,.13),(-.178,0,.007,.13),(-.06,0,.005,.126),(.06,0,.005,.126)):rbox((tx+a,ty+b,tz+.017),(c,d,.03),WD,.002)
for i in range(120):
    k=i%3;x=tx-.118+k*.118+random.uniform(-.042,.042);yy=ty+random.uniform(-.045,.045);z=tz+.0105+.0024*(i//14)+random.uniform(0,.003);r=(.0118,.0135,.0125)[k];o=cyl((x,yy,z),(x,yy,z+.0018),r,(NIK,BRS,NIK)[k] if i%7 else BRS);o.rotation_euler=(random.uniform(-.3,.3),random.uniform(-.3,.3),0)
for i,(x,yy) in enumerate([(tx+.10,ty+.03),(tx+.135,ty+.028),(tx-.02,ty+.034)]):
    for j in range(9+i*3):o=cyl((x+random.uniform(-.0012,.0012),yy+random.uniform(-.0012,.0012),tz+.02+j*.0021),(x,yy,tz+.0218+j*.0021),.0128,NIK if i!=1 else BRS)
HOT['coins']=(tx,ty-.05,tz+.02)
# painted route boards leaning on the glass, faces turned in
def board(x,y,z,t,s,rz,m,ink,w=.46,h=.155):
    e=D.objects.new('bd',None);sc.collection.objects.link(e);o=rbox((0,0,0),(w,.012,h),m,.003);a=text(t,(0,-.0085,.016 if s else 0),(pi/2,0,0),h*.7,ink,FT);L=[o,a]
    if s:L.append(text(s,(0,-.0085,-h*.33),(pi/2,0,0),h*.19,ink,FT))
    for k in L:k.parent=e
    e.location=(x,y,z);e.rotation_euler=(-.3,0,rz);return e
if SHAPE=='wide':board(.63,1.17,1.545,'DIVISORIA','',-.12,WD,CRB,.5,.17);board(.54,1.115,1.527,'QUIAPO','CUBAO  -  ESPAÑA',-.2,CRB,INK);HOT['routes']=(.54,1.10,1.53)
else:board(.36,1.17,1.535,'DIVISORIA','',-.02,WD,CRB,.34,.15);board(.335,1.115,1.517,'QUIAPO','CUBAO  -  ESPAÑA',-.12,CRB,INK,.29,.125);HOT['routes']=(.335,1.10,1.52)
# mirror, rosary, sampaguita
mp_=Vector((.03,.94,1.975));eye=Vector((-.36,.16,1.76));look=((eye-mp_).normalized()*.62+Vector((0,-1,-.12)).normalized()*.38).normalized();mq=look.to_track_quat('Y','Z').to_euler()
o=rbox(mp_,(.40,.026,.105),CH,.012);o.rotation_euler=mq;o=rbox(mp_+look*.0136,(.378,.002,.086),MIR,.0008);o.rotation_euler=mq;cyl(mp_-look*.01,(.03,1.02,2.1),.008,CH)
HOT['mirror']=tuple(mp_)
WB=plain('wb_',(.13,.05,.025),0,.35);SMP_=plain('smp',(.78,.77,.68),0,.7)
def loop(x0,x1,dz,n,r,m,y=.925):
    L=[]
    for i in range(n+1):
        a=pi*i/n;p=(x0+(x1-x0)*(.5-.5*math.cos(a)),y+random.uniform(-.003,.003),1.93-dz*math.sin(a)**.8);ball(p,r,m,u=10);L.append(p)
    tube(L,.0009,K)
    return min(L,key=lambda p:p[2])
b=loop(-.025,.03,.15,34,.0048,WB);cyl(b,(b[0],b[1],b[2]-.055),.0022,NIK);cyl((b[0]-.013,b[1],b[2]-.02),(b[0]+.013,b[1],b[2]-.02),.0022,NIK);b=loop(.055,.11,.17,30,.0085,SMP_)
for i in range(5):ball((b[0]+random.uniform(-.01,.01),b[1],b[2]-.014-i*.012),.0095,SMP_ if i<4 else plain('lf',(.05,.12,.03)),(.8,.8,1.3),10)
# header board over the windshield
rbox((-.02,.985,2.115),(1.05,.014,.07),CRB,.003,-.15);text('BARYA LANG PO SA UMAGA',(-.02,.9755,2.114),(pi/2-.15,0,0),.046,INK,FT)
rbox((0,1.0,2.29),(1.96,.02,.32),plain('lin',(.42,.39,.33),0,.7,grime=.2),.004)
# split glass, wipers and rain on it
for s in(-1,1):tube([(s*.42,1.262,1.45),(s*.30,1.23,1.6),(s*.17,1.19,1.75)],.0045,BL)
cyl((0,1.245,1.44),(0,1.005,2.1),.014,CH);cyl((-.93,1.25,1.445),(.93,1.25,1.445),.016,CH);cyl((-.93,1.01,2.09),(.93,1.01,2.09),.02,CH)
DR=D.materials.new('drop');DR.use_nodes=True;dp=DR.node_tree.nodes['Principled BSDF'];dp.inputs['Transmission Weight'].default_value=1;dp.inputs['IOR'].default_value=1.33;dp.inputs['Roughness'].default_value=0
gn=Vector((0,-.72,-.254)).normalized();bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=16,ring_count=10);dm=bpy.context.object;dm.data.materials.append(DR);bpy.ops.object.shade_smooth();rs=random.Random(3)
for i in range(520):
    f=rs.random();x=rs.uniform(-.9,.9);r=.0016+.0042*rs.random()**3.2
    if abs(x)<.02:continue
    o=D.objects.new('dr',dm.data);sc.collection.objects.link(o);o.location=Vector((x,1.24-.24*f,1.46+.64*f))+gn*.001;o.rotation_euler=gn.to_track_quat('Z','Y').to_euler();o.scale=(r*rs.uniform(.8,1.1),r*rs.uniform(1,1.5),r*.42)
D.objects.remove(dm)
# shifter
cyl((-.06,.62,.8),(-.05,.60,1.16),.008,CH);ball((-.05,.60,1.18),.026,BL)
Cn=[o for o in D.objects if o not in n0]
E0=D.objects.new('cabin',None);sc.collection.objects.link(E0)
IN=[o for o in D.objects if (o in cab or o in Cn) and o.parent is None and o is not E0]
for o in IN:o.parent=E0
E0.location=(JX,JY,0);E0.rotation_euler=(0,0,pi);INALL=[o for o in D.objects if o is not E0]
bpy.context.view_layer.update();TOW=E0.matrix_world.copy()
for o in jeep((-3.9,-4.6,0),.12,GRN,CRM)+jeep((7.6,-5.2,0),-.2,CRM,MAR):
    if o.name.startswith('up_'):D.objects.remove(o,do_unlink=True)
# --- place: canopy on posts, plaster wall with shutters, wet yard
gr=box((0,0,-.05),(90,90,.1),scan('road','asphalt_02',3.2,val=.62,wet=1))
W=lambda n,s,sz,t=(1,1,1),v=1,**k:scan(n,s,sz,t,val=v,**k)
wallA=W('wa','worn_plaster_wall',3.2,(.95,.93,.88),.8);wallB=W('wb','blue_plaster_weathered',3,(1,1,1),.65);shut=W('sh','worn_corrugated_iron',2.2,(.95,.98,1),.8);roof=W('rf','rusty_corrugated_iron',2.6,(1,1,1),.85);conc=W('cc','concrete_wall_008',2.4,(1,1,1),.8);curb=W('cb','cracked_concrete',2.6,(1,1,1),.75);chb=W('ch','concrete_block_wall',2.4,(1,1,1),.75);tin=W('tn','corrugated_iron_03',2.4,(1,1,1),.8)
Y=-12.5
for i,(x,w,h,m,s) in enumerate([(-19,7,5.6,wallB,1),(-11.4,8,6.6,wallA,1),(-3.6,7.4,4.9,chb,1),(4.2,8,7.2,wallA,1),(12.4,8.2,5.4,wallB,1),(20.6,8,6.4,chb,1)]):
    box((x,Y-3,h/2),(w,6,h),m)
    for sx in(-1,1):
        box((x+sx*w*.24,Y+.02,1.35),(w*.4,.12,2.6),shut if (i+sx)%2 else tin,bev=.01);box((x+sx*w*.24,Y+.1,2.76),(w*.43,.34,.26),conc,bev=.01)
    if h>5.2:
        for sx in(-1,1):
            box((x+sx*w*.23,Y+.02,h-1.45),(1.5,.1,1.15),DK);lit=(i*2+sx)%5==0
            box((x+sx*w*.23,Y+.05,h-1.45),(1.4,.06,1.05),plain('wn%d%d'%(i,sx),(1,.72,.42),0,.4,e=1.4) if lit else plain('wd%d%d'%(i,sx),(.03,.04,.05),0,.08));
            for j in range(6):box((x+sx*w*.23-.62+j*.25,Y+.16,h-1.45),(.018,.018,1.2),ST)
    box((x,Y+.55,3.3),(w*.96,1.5,.04),roof).rotation_euler=(-.2,0,0)
    if i%2:box((x+w*.3,Y+.3,h-2.6),(.8,.5,.55),WH,bev=.03)
for i,(x,y,h,m) in enumerate([(-19,-1,6,wallA),(-20,8,4.6,chb),(-19,17,7,wallB),(19.5,-1,5.4,chb),(20,8,6.8,wallA),(19,17,5,wallB),(-10,24,6.2,wallA),(0,25,4.8,wallB),(10,24,7,chb)]):
    r=pi/2 if abs(x)>15 else 0;box((x,y,h/2),(8.6,6,h),m,r);sx=-1 if x>15 else 1 if x<-15 else 0;f=lambda a,b:(x+sx*(3+b),y+a) if sx else (x+a,y-3-b)
    for a in(-2.1,2.1):box((*f(a,0),1.35),(3.6,.14,2.6),tin if (i+(a>0))%2 else shut,r);box((*f(a,.02),h-1.4),(1.5,.1,1.1),DK,r)
    box((*f(0,.7),3.15),(8.3,1.5,.04),roof,r);cyl((*f(3.8,2.2),0),(*f(3.8,2.2),8.5),.13,ST)
box((0,Y+1.6,.08),(60,3,.16),curb,bev=.02)
# canopy over the queue
for x in(-9,-3.4,2.2,7.8):cyl((x,-9.2,0),(x,-9.2,3.6),.06,ST);cyl((x,-5.6,0),(x,-5.6,3.25),.06,ST)
c=box((-.6,-7.4,3.5),(18.6,5,.03),roof);c.rotation_euler=(.09,0,0)
for x in(-9,-3.4,2.2,7.8):box((x,-7.4,3.4),(.07,4.8,.1),ST).rotation_euler=(.09,0,0)
TU=plain('tube',(.86,.95,1),0,.5,e=16)
for x in(-6.2,-.6,5):cyl((x-.6,-7,3.28),(x+.6,-7,3.28),.022,TU);area((x,-7,3.2),(x,-7,0),1.2,.25,70,(.84,.94,1))
for x in(-7,1.2):
    box((x,-9.6,.46),(3.2,.36,.05),scan('wd','rusty_painted_metal',1.6,val=.6),bev=.008)
    for s in(-1.4,1.4):box((x+s,-9.6,.23),(.06,.3,.44),ST)
# poles, wires, clutter
P=scan('pole','concrete_wall_008',1.8,val=.6)
for x,y in((9.4,-4.2),(-14.5,-9.6),(24,-9)):
    cyl((x,y,0),(x,y,9),.15,P);box((x,y,8.1),(2,.1,.1),ST);box((x,y,7.3),(1.6,.1,.1),ST)
    cyl((x+.36,y,6.3),(x+.36,y,7.1),.22,ST)
for i in range(15):
    z=8.15-.09*i+random.uniform(-.1,.1);wire((9.4,-4.2,z),(-14.5,-9.6,z+random.uniform(-.4,.3)),random.uniform(.5,1.5),K,random.choice([.007,.011,.016]));wire((9.4,-4.2,z),(24,-9,z),random.uniform(.4,1.1),K,.01)
for i in range(4):bpy.ops.mesh.primitive_torus_add(major_radius=.3,minor_radius=.1,location=(7.2,-6.4,.1+i*.2),rotation=(0,0,i));bpy.context.object.data.materials.append(RB)
for x,y,m in((5.7,-6.9,wallB),(6.3,-6.3,tin)):cyl((x,y,0),(x,y,.86),.28,m)
# --- light: dawn sky, one low warm lamp, headlight pools
w=D.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];e=nt.nodes.new('ShaderNodeTexEnvironment');e.image=D.images.load(SKY);mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,math.radians(float(os.environ.get('ROT','150'))));tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=float(os.environ.get('SKYE','.55'))
area((9,-3.4,6.6),(3,1,0),.5,.5,900,(1,.62,.3));area((JX-3.5,JY-3.2,3.4),(JX,JY-.6,1.4),2.2,1.4,60,(.8,.89,1))
l=area(TOW@Vector((.0,-.7,2.1)),TOW@Vector((0,1.1,1.35)),.5,.25,9,(1,.74,.46));l.visible_glossy=False
area(TOW@Vector((-.2,.35,2.12)),TOW@Vector((-.1,1.05,1.3)),.3,.05,2.6 if ON else 1.5,(1,.8,.55)).visible_glossy=False
if ON:
    for s in(-1,1):
        l=D.lights.new('h','SPOT');l.energy=2600;l.color=(1,.83,.6);l.spot_size=1.15;l.spot_blend=.8;l.shadow_soft_size=.06;o=D.objects.new('h',l);sc.collection.objects.link(o);o.location=TOW@Vector((s*.78,3.2,1.17));o.rotation_euler=(pi/2-.1,0,pi+s*.04)
# --- camera
cam=D.objects.new('c',D.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam
p,t,ln,res=((-.22,.06,1.79),(.05,1.15,1.635),19.2,(1920,1080)) if SHAPE=='wide' else ((-.10,-.36,1.80),(.035,1.15,1.665),25.5,(1080,1920))
if os.environ.get('CAM'):v=[float(q) for q in os.environ['CAM'].split(',')];p,t,ln=v[:3],v[3:6],v[6]
fp=TOW@Vector((0,1.03,1.4));p=TOW@Vector(p);t=TOW@Vector(t)
cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();cam.data.lens=ln/(1.08 if LAYER=='out' else 1);cam.data.clip_start=.01;cam.data.sensor_fit='HORIZONTAL' if SHAPE=='wide' else 'VERTICAL';cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=7 if LAYER!='out' else 1.6;cam.data.dof.focus_distance=(fp-p).length
sc.render.engine='CYCLES';sc.cycles.samples=SMP;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.03;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.max_bounces=7;sc.cycles.sample_clamp_indirect=6
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=float(os.environ.get('EXP','.75'))
bpy.context.view_layer.update()
import json
if LAYER!='out':json.dump({k:[round(q,4) for q in(lambda c:(c.x,1-c.y))(proj(sc,cam,TOW@Vector(v)))] for k,v in HOT.items()},open(os.path.splitext(OUT)[0]+'.json','w'))
if LAYER=='in':
    sc.render.film_transparent=True;ins=set(INALL)
    for o in D.objects:
        if o.type in('MESH','CURVE','FONT') and o not in ins:o.visible_camera=False
if LAYER=='out':
    for o in INALL:o.visible_camera=False
sc.render.resolution_x,sc.render.resolution_y=res;sc.render.resolution_percentage=SC;sc.render.image_settings.file_format='PNG' if OUT.endswith('png') else 'JPEG';sc.render.image_settings.color_mode='RGBA' if OUT.endswith('png') else 'RGB';sc.render.image_settings.quality=93;sc.render.filepath=OUT;bpy.ops.render.render(write_still=True)
