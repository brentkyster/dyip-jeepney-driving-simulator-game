"""Facade, asphalt and prop textures: modelled + rendered in Blender Cycles. usage: build_textures.py <outdir>"""
import sys,bpy,bmesh,math,random,os
from mathutils import Vector,Matrix
import importlib.util,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
OUT=sys.argv[1];FONT=sys.argv[2];random.seed(11);rng=np.random.default_rng(5)
MATS={}
def mat(n,c,r=.7,m=0,noise=0,e=0,img=None):
    if n in MATS:return MATS[n]
    x=bpy.data.materials.new(n);x.use_nodes=True;nt=x.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    if img:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(img);nt.links.new(t.outputs[0],b.inputs['Base Color'])
    elif noise:   # grime: streaky noise darkening
        tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.6,1,.35);nz=nt.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.2;nz.inputs['Detail'].default_value=9;nz.inputs['Roughness'].default_value=.68
        rp=nt.nodes.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].position=.32;rp.color_ramp.elements[1].position=.62;rp.color_ramp.elements[0].color=tuple(v*(1-noise) for v in c)+(1,);rp.color_ramp.elements[1].color=(*c,1)
        for a,q in((tc.outputs['Object'],mp.inputs[0]),(mp.outputs[0],nz.inputs[0]),(nz.outputs[0],rp.inputs[0]),(rp.outputs[0],b.inputs['Base Color'])):nt.links.new(a,q)
    else:b.inputs['Base Color'].default_value=(*c,1)
    if e:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
    MATS[n]=x;return x
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);MATS.clear()
def box(c,d,m,rot=0):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=Matrix.Rotation(rot,3,'X')@Vector((v.co.x*d[0],v.co.y*d[1],v.co.z*d[2]))+Vector(c)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new('b');bm.to_mesh(me);bm.free();me.materials.append(m);o=bpy.data.objects.new('b',me);bpy.context.scene.collection.objects.link(o);return o
def panel(c,w,h,img):
    me=bpy.data.meshes.new('q');me.from_pydata([(c[0]-w/2,c[1],c[2]-h/2),(c[0]+w/2,c[1],c[2]-h/2),(c[0]+w/2,c[1],c[2]+h/2),(c[0]-w/2,c[1],c[2]+h/2)],[],[(0,1,2,3)]);uv=me.uv_layers.new()
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))):uv.data[i].uv=q
    me.materials.append(mat(img,(1,1,1),.5,img=img));o=bpy.data.objects.new('q',me);bpy.context.scene.collection.objects.link(o)
def cyl(a,b,r,m):
    a=Vector(a);b=Vector(b);bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=10,radius1=r,radius2=r,depth=(b-a).length);R=(b-a).to_track_quat('Z','Y').to_matrix()
    for v in bm.verts:v.co=R@v.co+(a+b)/2
    me=bpy.data.meshes.new('c');bm.to_mesh(me);bm.free();me.materials.append(m);bpy.context.scene.collection.objects.link(bpy.data.objects.new('c',me))
def sign(name,txt,bg,fg,w=900,h=170,sub=None):
    im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im);s=h
    while True:
        f=ImageFont.truetype(FONT,s);bb=d.textbbox((0,0),txt,font=f)
        if bb[2]-bb[0]<w*.9 and bb[3]-bb[1]<h*(.5 if sub else .68):break
        s-=4
    y=h*(.4 if sub else .5);d.rectangle((6,6,w-7,h-7),outline=fg,width=5);d.text((w/2+4,y+4),txt,font=f,fill=(0,0,0),anchor='mm');d.text((w/2,y),txt,font=f,fill=fg,anchor='mm')
    if sub:d.text((w/2,h*.8),sub,font=ImageFont.truetype(FONT,int(h*.2)),fill=fg,anchor='mm')
    p=f'/tmp/jp_sign_{name}.png';im.save(p);return p
def window(x,z,w,h,kind,lit):
    g=mat('glass%d'%lit,(.05,.08,.1),.08,.3);fr=mat('frame',(.75,.75,.72),.5);fd=mat('fdark',(.12,.1,.09),.6)
    box((x,.10,z),(w,.02,h),g);
    if kind=='jal':
        for i in range(int(h/.11)):box((x,.04,z-h/2+.06+i*.11),(w-.06,.07,.012),mat('jal',(.5,.62,.62),.15,.1),.6)
        for q in(-w/2,0,w/2):box((x+q,.02,z),(.05,.08,h),fr)
    else:
        for q in(-w/2,0,w/2):box((x+q,.05,z),(.045,.08,h),fr)
        for q in(-h/2,h/2):box((x,.05,z+q),(w+.05,.08,.045),fr)
        if random.random()<.7:
            cu=mat('cur%d'%random.randrange(4),random.choice(((.65,.2,.2),(.75,.7,.5),(.2,.4,.55),(.6,.55,.6))),.9)
            for i in range(5):box((x-w/2+.08+i*w*.09,.085,z),(w*.07,.01,h*.95),cu)
    box((x,-.02,z-h/2-.06),(w+.25,.22,.07),mat('sill',(.55,.53,.5),.8,noise=.4))
def grille(x,z,w,h,c):
    m=mat('gr%s'%(c,),c,.5,.4)
    for i in range(int(w/.14)+1):box((x-w/2+i*.14,-.14,z),(.016,.016,h),m)
    for q in(-h/2,-h/6,h/6,h/2):box((x,-.14,z+q),(w,.018,.02),m)
def ac(x,z):
    box((x,-.2,z),(.75,.5,.48),mat('ac',(.75,.74,.7),.6,noise=.35))
    for i in range(6):box((x,-.455,z-.17+i*.066),(.62,.01,.02),mat('acd',(.15,.15,.15)))
    box((x-.2,-.0,z-.7),(.03,.02,.9),mat('drip',(.2,.19,.17)))
def render(name,W,H,px,emis=None):
    sc=bpy.context.scene;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.95,.97,1,1);bg.inputs[1].default_value=.72
    l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));l.data.energy=1.5;l.data.angle=.5;l.rotation_euler=(math.radians(48),0,math.radians(20));sc.collection.objects.link(l)
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=max(W,H);cam=bpy.data.objects.new('c',c);cam.location=(W/2,-20,H/2);cam.rotation_euler=(math.pi/2,0,0);sc.collection.objects.link(cam);sc.camera=cam
    sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.use_denoising=False;sc.view_settings.view_transform='Standard';sc.render.resolution_x=px;sc.render.resolution_y=int(px*H/W);sc.render.filepath='/tmp/jp_%s.png'%name;bpy.ops.render.render(write_still=True)
    im=Image.open('/tmp/jp_%s.png'%name).convert('RGB').filter(ImageFilter.MedianFilter(3));im.save(f'{OUT}/{name}.jpg',quality=84);print(name,im.size,os.path.getsize(f'{OUT}/{name}.jpg')//1024,'KB')
def res():    # 16 x 12 m : concrete-hollow-block houses / apartments. Walls near white => tinted per building in game
    reset();W,H=16,12;wall=mat('wall',(.86,.85,.82),.9,noise=.38);box((W/2,.3,H/2),(W,.3,H),wall)
    for f in range(4):
        z=f*3;box((W/2,.1,z+.05),(W,.3,.18),mat('beam',(.7,.69,.66),.9,noise=.5))
        for b in range(4):
            x=b*4+2;k=(f*3+b*5)%7
            if k in(0,4):    # balcony with laundry
                box((x,.13,z+1.35),(1.0,.06,2.2),mat('door%d'%(b%3),((.3,.16,.08),(.12,.25,.3),(.35,.33,.3))[b%3],.6));window(x+1.1,z+1.6,.9,1.2,'jal',0);box((x+.2,-.42,z+.2),(3.2,1.0,.12),mat('slab',(.6,.58,.55),.9,noise=.4))
                for i in range(17):box((x-1.35+i*.19,-.9,z+.68),(.022,.022,.9),mat('rail%d'%(f%2),((.08,.2,.14),(.5,.5,.5))[f%2],.5,.3))
                box((x+.2,-.9,z+1.13),(3.2,.05,.05),mat('rail%d'%(f%2),(.1,.2,.14)))
                for i in range(6):
                    if random.random()<.8:box((x-1.1+i*.48,-.72,z+1.95-random.random()*.1),(.34,.02,.6+random.random()*.25),mat('cl%d'%random.randrange(7),random.choice(((.8,.12,.12),(.1,.3,.7),(.95,.8,.2),(.9,.9,.9),(.2,.55,.35),(.85,.4,.6),(.15,.15,.2))),.95))
                cyl((x-1.4,-.72,z+2.28),(x+1.8,-.72,z+2.28),.01,mat('rope',(.2,.2,.2)))
            else:
                window(x,z+1.65,1.9 if k%2 else 1.4,1.35,'jal' if k in(1,5) else 'sl',0)
                if k in(1,2,5):grille(x,z+1.65,2.0 if k%2 else 1.5,1.45,((.75,.75,.72),(.1,.1,.1),(.1,.3,.22))[b%3])
                if k in(3,6):ac(x+1.35,z+1.2)
                if k==2:box((x,-.3,z+2.5),(2.1,.75,.04),mat('awn',(.25,.42,.38),.5,.2,noise=.4),.35)
    cyl((3.9,-.02,0),(3.9,-.02,12),.055,mat('pipe',(.55,.5,.42),.7,noise=.4));cyl((12.1,-.02,0),(12.1,-.02,12),.045,mat('pipe',(.55,.5,.42)))
    render('res',W,H,1024)
def shop():   # 32 x 4 m street-level strip, 8 shops
    reset();W,H=32,4;box((W/2,.5,H/2),(W,.3,H),mat('wall',(.72,.7,.66),.9,noise=.45))
    S=[('SARI-SARI STORE','#c81d25','#ffe14d','Aling Bebang'),('BARBERO','#0d3b8c','#ffffff','Gupit P80'),('CARINDERIA','#f2b705','#7a0c12','Lutong Bahay'),('VULCANIZING','#1b1b1b','#ffd21f','24 Oras'),('BOTIKA','#0a7d46','#ffffff','Murang Gamot'),('PANADERYA','#8a4b14','#fff1c9','Mainit na Pandesal'),('UKAY-UKAY','#d6247a','#ffffff','Bagong Bukas!'),('PISONET','#17233f','#54e0ff','Load · Print · Xerox')]
    P=[((.75,.1,.08)),((.08,.2,.6)),((.9,.65,.05)),((.2,.2,.22)),((.05,.45,.25)),((.6,.35,.15)),((.8,.2,.5)),((.1,.15,.35))]
    for i,(t,bg,fg,sub) in enumerate(S):
        x=i*4+2;box((x-2,.2,2),(.34,.5,4),mat('col',(.62,.6,.56),.9,noise=.5));panel((x,-.24,3.45),3.7,.8,sign(str(i),t,bg,fg,950,205,sub));box((x,-.05,3.45),(3.76,.34,.88),mat('sb',(.2,.2,.2)))
        if i in(3,7) or 0:pass
        if i in(1,4,7):   # glass front
            box((x,.3,1.5),(3.4,.02,2.9),mat('gl',(.04,.07,.09),.05,.4));[box((x+q,.24,1.5),(.06,.08,2.9),mat('al',(.7,.7,.72),.3,.7)) for q in(-1.7,-.55,.55,1.7)];box((x,.24,2.3),(3.4,.06,.05),mat('al',(.7,.7,.72)));box((x-1.1,.2,.5),(1.0,.05,.9),mat('pn%d'%i,P[i],.6))
        elif i==6:
            for r in range(2):
                cyl((x-1.6,-.05,1.2+r*1.2),(x+1.6,-.05,1.2+r*1.2),.02,mat('al',(.7,.7,.72)))
                for q in range(15):box((x-1.5+q*.21,-.05,.85+r*1.2),(.17,.05,.62),mat('uk%d'%random.randrange(9),random.choice(((.8,.1,.2),(.1,.3,.7),(.95,.7,.1),(.9,.9,.9),(.2,.6,.4),(.7,.3,.7),(.1,.1,.12),(.95,.45,.2),(.3,.7,.85))),.95))
        elif i==3:        # tires
            box((x,.34,1.4),(3.4,.05,2.8),mat('dk',(.03,.03,.03)))
            for q in range(4):
                for r in range(3):
                    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=False,segments=22,radius1=.36,radius2=.36,depth=.2);me=bpy.data.meshes.new('t')
                    for v in bm.verts:v.co=Matrix.Rotation(math.pi/2,3,'X')@v.co+Vector((x-1.2+q*.8,.1,.4+r*.75))
                    bm.to_mesh(me);bm.free();me.materials.append(mat('rb',(.05,.05,.055),.9));o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o);md=o.modifiers.new('s','SOLIDIFY');md.thickness=.14
        elif i in(0,2,5):  # counter with goods
            box((x,.34,1.7),(3.4,.05,2.4),mat('dk',(.03,.03,.03)));box((x,-.05,.5),(3.5,.5,1.0),mat('pn%d'%i,P[i],.7,noise=.3))
            for r in range(4):
                box((x,.2,1.05+r*.45),(3.3,.2,.03),mat('sh',(.4,.28,.16)))
                for q in range(16):
                    if random.random()<.93:box((x-1.55+q*.205,.14,1.2+r*.45),(.15,.1,.2+random.random()*.12),mat('gd%d'%random.randrange(10),random.choice(((.85,.1,.1),(.95,.75,.1),(.1,.5,.25),(.1,.3,.75),(.9,.9,.88),(.95,.45,.1),(.6,.15,.5),(.3,.7,.8),(.55,.3,.12),(.95,.6,.7))),.35))
            for q in range(5):box((x-1.3+q*.65,-.1,2.72),(.2,.03,.5),mat('sachet%d'%(q%3),((.1,.6,.3),(.9,.2,.2),(.95,.8,.1))[q%3],.3))
        box((x,-.75,3.02),(3.7,1.5,.05),mat('aw%d'%(i%4),((.1,.35,.55),(.6,.12,.1),(.08,.4,.25),(.75,.55,.1))[i%4],.6,.1,noise=.35),.22)
        if i%3==1:box((x+1.2,-.35,2.3),(.6,.4,.4),mat('ac',(.75,.74,.7),.6,noise=.3))
    render('shop',W,H,2048)
def shut():   # closed roll-up shutters, 16 x 4 (industrial / night)
    reset();W,H=16,4;box((W/2,.5,H/2),(W,.3,H),mat('wall',(.68,.66,.62),.9,noise=.5))
    C=[(.35,.45,.5),(.55,.2,.15),(.2,.38,.3),(.6,.58,.52)]
    for i in range(4):
        x=i*4+2;box((x-2,.2,2),(.34,.5,4),mat('col',(.6,.58,.54),.9,noise=.5))
        for r in range(24):box((x,.28,.06+r*.125),(3.4,.06,.1),mat('ru%d'%i,C[i],.45,.4,noise=.4),.3)
        box((x,.1,3.3),(3.6,.5,.45),mat('hd',(.5,.48,.45),.8,noise=.4));box((x,.2,.05),(3.4,.1,.1),mat('bot',(.2,.2,.2)))
    render('shut',W,H,1024)
def office():  # 16 x 12 curtain-wall / condo
    reset();W,H=16,12;box((W/2,.4,H/2),(W,.3,H),mat('wall',(.8,.8,.79),.7,noise=.2))
    for f in range(4):
        z=f*3;box((W/2,.0,z+.35),(W,.5,.75),mat('sp',(.82,.82,.8),.6,noise=.22))
        for b in range(8):
            x=b*2+1;box((x,.2,z+1.85),(1.75,.03,2.1),mat('og%d'%((b*3+f)%4),((.05,.12,.17),(.04,.09,.13),(.08,.16,.2),(.1,.14,.15))[(b*3+f)%4],.06,.6));box((x-1,.08,z+1.85),(.14,.3,2.25),mat('mu',(.6,.62,.64),.35,.6));box((x,.14,z+1.2),(1.75,.06,.05),mat('mu',(.6,.62,.64)))
            if (b*7+f*3)%5==0:box((x,.17,z+2.4),(1.7,.02,.9),mat('bl',(.75,.73,.68),.8))
    render('office',W,H,1024)
def asphalt():
    n=1024;rs=np.random.RandomState(3)
    def oct(sc):
        a=np.zeros((n,n));amp=1
        for s in sc:
            g=rs.rand(s,s);im=Image.fromarray((np.tile(g,(3,3))*255).astype(np.uint8)).resize((n*3,n*3),Image.BICUBIC);a+=np.asarray(im)[n:2*n,n:2*n]/255*amp;amp*=.55
        a-=a.min();return a/a.max()
    base=oct((4,9,20,60));grain=rs.rand(n,n);g2=np.asarray(Image.fromarray((rs.rand(n//2,n//2)*255).astype(np.uint8)).resize((n,n),Image.BILINEAR))/255
    h=.5*grain+.5*g2;a=72+26*(base-.5)+34*(h-.5)
    crack=Image.new('L',(n,n),0);d=ImageDraw.Draw(crack)
    for _ in range(10):
        x,y=rs.rand(2)*n;an=rs.rand()*6.28
        for _ in range(60):
            an+=rs.randn()*.35;x2,y2=x+math.cos(an)*12,y+math.sin(an)*12
            for ox in(-n,0,n):
                for oy in(-n,0,n):d.line((x+ox,y+oy,x2+ox,y2+oy),fill=170,width=2)
            x,y=x2,y2
    c=np.asarray(crack.filter(ImageFilter.GaussianBlur(.8)))/255
    a=a*(1-.6*c);rgb=np.stack([a*1.0,a*.99,a*.97],2)
    Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).save(OUT+'/asphalt.jpg',quality=82)
    H=h*.35+base*.6-c*1.2;gx=np.roll(H,-1,1)-np.roll(H,1,1);gy=np.roll(H,-1,0)-np.roll(H,1,0);N=np.stack([-gx*2.2,gy*2.2,np.ones_like(H)],2);N/=np.linalg.norm(N,axis=2,keepdims=True)
    Image.fromarray(((N*.5+.5)*255).astype(np.uint8)).resize((512,512),Image.LANCZOS).save(OUT+'/asphalt_n.jpg',quality=85)
    b=oct((5,12,30,90));q=150+50*(b-.5)+26*(rs.rand(n,n)-.5);y=np.stack([q*1.0,q*.96,q*.88],2)
    for i in range(0,n,256):y[i:i+3]*=.62;y[:,i:i+3]*=.62
    Image.fromarray(np.clip(y,0,255).astype(np.uint8)).resize((512,512),Image.LANCZOS).save(OUT+'/concrete.jpg',quality=82)
    g=oct((6,20,80,200));g3=rs.rand(n,n);t=.6*g+.4*g3;im=np.stack([62+70*t,84+72*t,34+40*t],2);Image.fromarray(np.clip(im,0,255).astype(np.uint8)).resize((512,512),Image.LANCZOS).save(OUT+'/grass.jpg',quality=80)
    r=np.zeros((512,512,3));xs=np.arange(512);w=(np.sin(xs/512*2*np.pi*20)*.5+.5);bs=np.asarray(Image.fromarray((oct((3,8,24,70))*255).astype(np.uint8)).resize((512,512)))/255
    v=(120+75*w[None,:])*(.72+.5*bs);ru=np.clip((bs-.55)*3,0,1)
    r[...,0]=v*(1-ru)+ru*v*1.0;r[...,1]=v*(1-ru)+ru*v*.62;r[...,2]=v*(1-ru)+ru*v*.42;Image.fromarray(np.clip(r,0,255).astype(np.uint8)).save(OUT+'/roof.jpg',quality=82)
    # leaf card
    print('ground ok')
for k in(sys.argv[3:] or ['res','shop','shut','office','asphalt']):globals()[k]()
