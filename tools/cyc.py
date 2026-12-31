"""Shared Cycles helpers: photo-scanned Poly Haven materials (CC0) and simple solids."""
import bpy,math,os,random,glob
from mathutils import Vector
pi=math.pi;D=bpy.data;TX=os.environ.get("TEXDIR","");sc=None
def init(tx):
    global TX,sc
    TX=tx;bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;return sc
def tex(nt,f,cs,scale,co):
    i=nt.nodes.new('ShaderNodeTexImage');i.image=D.images.load(f,check_existing=True);i.image.colorspace_settings.name=cs;i.projection='BOX';i.projection_blend=.15
    m=nt.nodes.new('ShaderNodeMapping');m.inputs['Scale'].default_value=(1/scale,)*3;nt.links.new(co,m.inputs[0]);nt.links.new(m.outputs[0],i.inputs[0]);return i
def scan(name,src,scale,tint=(1,1,1),rough=None,metal=0,bump=1,wet=0,val=1):
    x=D.materials.new(name);x.use_nodes=True;nt=x.node_tree;b=nt.nodes['Principled BSDF'];co=nt.nodes.new('ShaderNodeTexCoord').outputs['Object'];L=nt.links.new
    g=lambda k:(glob.glob(f'{TX}/{src}__*{k}*') or [None])[0]
    d=tex(nt,g('diff') or g('coll1'),'sRGB',scale,co);mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;L(d.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*[c*val for c in tint],1);col=mx.outputs[2]
    f=g('rough');r=None
    if f:r=tex(nt,f,'Non-Color',scale,co).outputs[0]
    elif g('arm'):
        s=nt.nodes.new('ShaderNodeSeparateColor');L(tex(nt,g('arm'),'Non-Color',scale,co).outputs[0],s.inputs[0]);r=s.outputs[1]
    f=g('nor_gl');n=None
    if f:n=nt.nodes.new('ShaderNodeNormalMap');n.inputs[0].default_value=bump;L(tex(nt,f,'Non-Color',scale,co).outputs[0],n.inputs[1])
    if wet: # puddles: broad noise, dark and mirror smooth
        z=nt.nodes.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=.55;z.inputs['Detail'].default_value=7;z.inputs['Roughness'].default_value=.62;L(co,z.inputs['Vector'])
        p=nt.nodes.new('ShaderNodeMapRange');p.inputs[1].default_value=.5-.12*wet;p.inputs[2].default_value=.6;L(z.outputs[0],p.inputs[0]);p=p.outputs[0]
        dk=nt.nodes.new('ShaderNodeMix');dk.data_type='RGBA';dk.blend_type='MULTIPLY';L(p,dk.inputs[0]);L(col,dk.inputs[6]);dk.inputs[7].default_value=(.42,.42,.44,1);col=dk.outputs[2]
        q=nt.nodes.new('ShaderNodeMix');L(p,q.inputs[0]);k=nt.nodes.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=.62;L(r,k.inputs[0]);L(k.outputs[0],q.inputs[2]);q.inputs[3].default_value=.035;r=q.outputs[0]
        if n:
            i=nt.nodes.new('ShaderNodeMath');i.operation='SUBTRACT';i.inputs[0].default_value=1;L(p,i.inputs[1]);L(i.outputs[0],n.inputs[0])
    L(col,b.inputs['Base Color']);b.inputs['Metallic'].default_value=metal
    if rough is not None:b.inputs['Roughness'].default_value=rough
    elif r:L(r,b.inputs['Roughness'])
    if n:L(n.outputs[0],b.inputs['Normal'])
    return x
def plain(n,c,m=0,r=.5,e=0,coat=0,grime=0):
    x=D.materials.new(n);x.use_nodes=True;nt=x.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=m;b.inputs['Roughness'].default_value=r;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.04
    if e:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
    if grime:
        co=nt.nodes.new('ShaderNodeTexCoord').outputs['Object'];z=nt.nodes.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=5;z.inputs['Detail'].default_value=9;nt.links.new(co,z.inputs['Vector']);p=nt.nodes.new('ShaderNodeMapRange');p.inputs[1].default_value=.35;p.inputs[2].default_value=.75;p.inputs[3].default_value=r;p.inputs[4].default_value=min(1,r+grime);nt.links.new(z.outputs[0],p.inputs[0]);nt.links.new(p.outputs[0],b.inputs['Roughness'])
        u=nt.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.05;u.inputs['Distance'].default_value=.02;nt.links.new(z.outputs[0],u.inputs['Height']);nt.links.new(u.outputs[0],b.inputs['Normal'])
    return x
def glass(n):
    x=D.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.85,.92,.92,1);b.inputs['Roughness'].default_value=.02;b.inputs['Alpha'].default_value=.22;return x
def box(c,d,m,rz=0,bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=(0,0,rz));o=bpy.context.object;o.scale=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
    if bev:k=o.modifiers.new('b','BEVEL');k.width=bev;k.segments=2
    return o
def cyl(a,b,r,m):
    a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,location=(a+b)/2,vertices=20);o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def wire(a,b,sag,m,r=.011):
    c=D.curves.new('w','CURVE');c.dimensions='3D';c.bevel_depth=r;s=c.splines.new('POLY');s.points.add(24)
    for i in range(25):
        f=i/24;p=Vector(a).lerp(Vector(b),f);p.z-=sag*4*f*(1-f);s.points[i].co=(*p,1)
    o=D.objects.new('w',c);sc.collection.objects.link(o);c.materials.append(m)
def text(t,loc,rot,size,m,font=None):
    c=D.curves.new('t','FONT');c.body=t;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.002
    if font:c.font=D.fonts.load(font)
    o=D.objects.new('t',c);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;c.materials.append(m);return o
def area(loc,target,w,h,e,c):
    l=D.lights.new('a','AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=e;l.color=c;o=D.objects.new('a',l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
