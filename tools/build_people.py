"""Realistic low-poly crowd from the MakeHuman base mesh (CC0). usage: build_people.py <makehuman/data dir> <out.json> [preview prefix]
Applies age/sex targets, dresses the body, decimates in Blender, then bakes poses with linear blend skinning."""
import sys,json,base64,math,numpy as np,bpy,bmesh
D,OUT=sys.argv[1:3]
V=[];F={};g=None
for l in open(D+'/3dobjs/base.obj'):
    if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('g '):g=l.split()[1]
    elif l.startswith('f '):F.setdefault(g,[]).append([int(x.split('/')[0])-1 for x in l.split()[1:]])
V=np.array(V)
W=json.load(open(D+'/rigs/default_weights.mhw'))['weights'];SK=json.load(open(D+'/rigs/default.mhskel'))
def target(n):
    d=np.zeros_like(V)
    for l in open(f'{D}/targets/macrodetails/{n}.target'):
        if l[0]!='#' and l.strip():a=l.split();d[int(a[0])]=[float(x) for x in a[1:4]]
    return d
BN=['hips','chest','head','uaL','laL','haL','uaR','laR','haR','ulL','llL','ftL','ulR','llR','ftR']
def grp(b):
    s=b[-1] if b[-2:] in('.L','.R') else ''
    n=b[:-2] if s else b
    if n.startswith(('upperarm',)):return 'ua'+s
    if n.startswith('lowerarm'):return 'la'+s
    if n.startswith(('wrist','finger','metacarpal','hand')):return 'ha'+s
    if n.startswith('upperleg'):return 'ul'+s
    if n.startswith('lowerleg'):return 'll'+s
    if n.startswith(('foot','toe')):return 'ft'+s
    if n.startswith(('root','pelvis','spine05','spine04')):return 'hips'
    if n.startswith(('spine','breast','clavicle','shoulder')):return 'chest'
    if n.startswith('neck01'):return 'chest'
    return 'head'
WT=np.zeros((len(V),len(BN)));LIP=np.zeros(len(V))
for b,l in W.items():
    k=BN.index(grp(b));a=np.array(l);WT[a[:,0].astype(int),k]+=a[:,1]
    if b.startswith('oris'):LIP[a[:,0].astype(int)]+=a[:,1]
WT/=np.maximum(WT.sum(1,keepdims=True),1e-6)
UA2=np.zeros(len(V))
for b in('upperarm02.L','upperarm02.R'):a=np.array(W[b]);UA2[a[:,0].astype(int)]+=a[:,1]
TY={'man':['asian-male-young','universal-male-young-averagemuscle-averageweight'],'woman':['asian-female-young','universal-female-young-averagemuscle-averageweight'],
'oldman':['asian-male-old','universal-male-old-averagemuscle-averageweight'],'oldwoman':['asian-female-old','universal-female-old-averagemuscle-averageweight'],'big':['asian-male-young','universal-male-young-averagemuscle-maxweight']}
MT=['skin','shirt','pants','shoe','hairS','hairL','skirt','eye','pupil','lip','brow']
def normals(v,f):
    n=np.zeros_like(v)
    for q in f:
        for i in range(1,len(q)-1):
            c=np.cross(v[q[i]]-v[q[0]],v[q[i+1]]-v[q[0]])
            for k in(q[0],q[i],q[i+1]):n[k]+=c
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def smooth(v,faces,it,mask):
    nb={}
    for q in faces:
        for i in range(len(q)):
            a,b=q[i],q[(i+1)%len(q)];nb.setdefault(a,set()).add(b);nb.setdefault(b,set()).add(a)
    v=v.copy()
    for _ in range(it):
        w=v.copy()
        for a,s in nb.items():
            if mask[a]:w[a]=v[a]*.4+.6*np.mean([v[x] for x in s],axis=0)
        v=w
    return v
def rot(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);d=a@b
    K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]);return np.eye(3)+K+K@K/(1+d) if d>-.999 else np.diag([-1,-1,1.])
def eul(x,y,z):
    cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
S1,C1=math.sin,math.cos
def clip(pos,wt,tris,fld):
    """split triangles along fld=0 so every garment edge and hairline is a clean curve; returns (pos,wt,inside,outside)"""
    pos=list(pos);wt=list(wt);f=list(fld);mid={};I=[];O=[]
    def cutv(a,b):
        k=(min(a,b),max(a,b))
        if k not in mid:
            t=f[a]/(f[a]-f[b]);t=min(.97,max(.03,t));mid[k]=len(pos);pos.append(pos[a]+(pos[b]-pos[a])*t);wt.append(wt[a]+(wt[b]-wt[a])*t);f.append(0.)
        return mid[k]
    for t in tris:
        g=[f[i]>0 for i in t]
        if all(g):I.append(t);continue
        if not any(g):O.append(t);continue
        k=next(i for i in range(3) if g[i]!=g[(i+1)%3] and g[i]!=g[(i+2)%3]);a,b,c=t[k],t[(k+1)%3],t[(k+2)%3];p,q=cutv(a,b),cutv(a,c)
        X,Y=(I,O) if g[k] else (O,I);X.append((a,p,q));Y.append((p,b,c));Y.append((p,c,q))
    return np.array(pos),np.array(wt),I,O
def limb(ua,la,ul,ll,body=(0,0,0),head=(0,0,0),chest=(0,0,0),flat=1):
    return dict(ua=ua,la=la,ul=ul,ll=ll,body=body,head=head,chest=chest)
def legp(a,k):return [0.03,-C1(a),S1(a)],[0.0,-C1(a-k),S1(a-k)]
def walk(t):
    a=.46*S1(t);kL=.12+.75*max(0,S1(t-1.9))**2;kR=.12+.75*max(0,S1(t+math.pi-1.9))**2
    uL,lL=legp(a,kL);uR,lR=legp(-a,kR)
    return limb([[.13,-1,-.6*a],[-.13,-1,.6*a]],[[.03,-1,-.6*a+.3],[-.03,-1,.6*a+.3]],[uL,[-uR[0],*uR[1:]]],[lL,lR],(.04,0,0),(0,0,0),(0,.06*S1(t),0))
SIT=dict(ul=[[.16,-.06,1],[-.16,-.06,1]],ll=[[.02,-1,.06],[-.02,-1,.06]])
POSE={'stand':limb([[.13,-1,-.02],[-.13,-1,-.02]],[[.02,-1,.16],[-.02,-1,.16]],[[.05,-1,0],[-.05,-1,0]],[[.02,-1,-.03],[-.02,-1,-.03]]),
'hail':limb([[.13,-1,-.02],[-.75,-.25,.6]],[[.02,-1,.16],[-.55,.35,.75]],[[.06,-1,0],[-.07,-1,.05]],[[.02,-1,-.03],[-.02,-1,-.05]],(0,0,0),(0,-.25,0)),
'phone':limb([[.16,-1,.15],[-.13,-1,.25]],[[-.35,.25,1],[.25,.3,1]],[[.06,-1,0],[-.05,-1,.03]],[[.02,-1,-.03],[-.02,-1,-.04]],(0,0,0),(.42,0,0)),
'sit':limb([[.17,-1,.2],[-.17,-1,.2]],[[-.15,-.32,1],[.15,-.32,1]],SIT['ul'],SIT['ll'],(-.05,0,0),(.05,0,0)),
'pay':limb([[.17,-1,.2],[-.5,-.35,.7]],[[-.15,-.32,1],[-.35,.1,1]],SIT['ul'],SIT['ll'],(.06,0,0),(0,-.35,0)),
'sleep':limb([[.12,-1,.12],[-.12,-1,.12]],[[-.4,-.35,1],[.4,-.35,1]],SIT['ul'],SIT['ll'],(-.12,0,.06),(.5,0,.22)),
'drive':limb([[.22,-.8,.62],[-.22,-.8,.62]],[[-.12,.22,1],[.12,.22,1]],[[.13,-.02,1],[-.13,-.02,1]],[[.04,-.82,.55],[-.04,-.82,.55]],(-.1,0,0),(.08,0,0))}
for i in range(6):POSE['walk%d'%i]=walk(i*math.pi/3)
# story scenes: names that start with 'sit' are seated (origin on the seat)
ST=[[.05,-1,0],[-.05,-1,0]],[[.02,-1,-.03],[-.02,-1,-.03]]
LG=[[.34,-.42,1],[-.34,-.42,1]],[[-.02,-1,-.28],[.02,-1,-.28]]
POSE.update({
'siteat0':limb([[.2,-.9,.4],[-.2,-.9,.4]],[[-.25,-.08,1],[.2,-.08,1]],SIT['ul'],SIT['ll'],(.08,0,0),(.22,0,0)),
'siteat1':limb([[.2,-.9,.4],[-.34,-.72,.62]],[[-.25,-.08,1],[.52,1,.12]],SIT['ul'],SIT['ll'],(.12,0,0),(.1,0,0)),
'sitsad':limb([[.18,-.6,.75],[-.18,-.6,.75]],[[-.3,1,.12],[.3,1,.12]],SIT['ul'],SIT['ll'],(.42,0,0),(.5,0,0)),
'sitride':limb([[.3,-.62,.8],[-.3,-.62,.8]],[[.06,-.12,1],[-.06,-.12,1]],*LG,(.12,0,0),(-.06,0,0)),
'sitpill':limb([[.2,-.5,.85],[-.2,-.5,.85]],[[-.12,.12,1],[.12,.12,1]],*LG,(.03,0,0),(0,0,0)),
'eatup':limb([[.16,-1,.2],[-.3,-.8,.45]],[[-.3,.0,1],[.5,1,.16]],*ST,(0,0,0),(.08,0,0)),
'cheer':limb([[.55,.75,.12],[-.55,.75,.12]],[[.12,1,.1],[-.12,1,.1]],*ST,(-.05,0,0),(-.18,0,0)),
'slump':limb([[.1,-1,.22],[-.1,-1,.22]],[[.0,-1,.2],[.0,-1,.2]],[[.06,-1,.1],[-.06,-1,.1]],[[.02,-1,-.14],[-.02,-1,-.14]],(.16,0,0),(.5,0,0),(.12,0,0)),
'carry':limb([[.14,-1,.3],[-.14,-1,.3]],[[-.12,.06,1],[.12,.06,1]],*ST),
'give':limb([[.13,-1,-.02],[-.12,-.6,.8]],[[.02,-1,.16],[.05,.12,1]],*ST,(.05,0,0)),
'hug':limb([[.42,-.18,.9],[-.42,-.3,.9]],[[-.75,.1,.6],[.75,-.1,.6]],*ST,(.1,0,0),(.12,0,.16)),
'lie':limb([[.2,-1,.05],[-.2,-1,.05]],[[-.55,-.62,.4],[.1,-1,.12]],[[.07,-1,0],[-.07,-1,0]],[[.02,-1,.02],[-.02,-1,.02]]),
})
bpy.ops.wm.read_factory_settings(use_empty=True)
out={};prev=[]
for ty,ts in TY.items():
    v=V+sum(target(t) for t in ts)
    J={k:v[ix].mean(0) for k,ix in SK['joints'].items()}
    jt=lambda b,e='head':J[SK['bones'][b][e]]
    N0=normals(v,F['body'])
    body=F['body'];dom=WT.argmax(1);yy=v[:,1]
    hd=jt('head');neck=jt('neck01');ey=(jt('eye.L')+jt('eye.R'))/2;crown=v[[i for q in body for i in q]][:,1].max()
    ank=(jt('foot.L')+jt('foot.R'))/2;hip=jt('spine05')
    TRI=[(q[0],q[i],q[i+1]) for q in body for i in range(1,len(q)-1)];big=9.
    fem='woman' in ty;arm=[WT[:,[BN.index(k+sd) for k in('ua','la','ha')]].sum(1) for sd in 'LR'];wh=WT[:,2];leg=1-arm[0]-arm[1]-wh
    U=(yy-ey[1])/(crown-ey[1]);w_=ey[2]-v[:,2];sleeve=np.full(len(v),big);X=v[:,0]
    for sd,wa in zip('LR',arm):
        A=jt('upperarm01.'+sd);B=jt('lowerarm01.'+sd);t=((v-A)@(B-A))/((B-A)@(B-A));sleeve=np.where(wa>.3,(.74-t)*3,sleeve)
    collar=(neck[1]+.16-.42*(v[:,2]-neck[2])-yy)+np.maximum(0,np.abs(X-neck[0])-.62)*4
    fld=dict(shirt=np.minimum(np.minimum(collar,sleeve),yy-(hip[1]-1.0)),
      pants=np.where(arm[0]+arm[1]>.2,-1,np.minimum((hip[1]-.7)-yy,yy-(ank[1]+.05))),
      shoe=np.where(leg>.5,(ank[1]+.13)-yy,-1),
      hairS=np.where(wh>.5,U-np.interp(w_,[.15,.45,.8,1.15,1.5,1.8],[.60,.50,.34,-.10,-.62,-.95] if not fem else [.54,.42,.22,-.25,-.8,-1.05]),-1))
    parts=[]    # (tris with material, verts, weights)
    # skin: everything clothes do not fully cover, with a margin underneath
    under=np.minimum(np.minimum(collar-.35,(sleeve-.35)),yy-(hip[1]-.6));cover=np.maximum(np.maximum(under,fld['pants']-.3),fld['shoe']-.1)
    P0,W0,_,sk=clip(v,WT,TRI,cover);n0=len(v)
    P2,W2,lp,sk=clip(P0,W0,sk,np.concatenate([LIP-.76,np.full(len(P0)-len(v),-1.)]))
    parts.append(([(t,'skin') for t in sk]+[(t,'lip') for t in lp],P2,W2))
    # brows: thin ribbons laid on the skin
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector as Vc
    bv=BVHTree.FromPolygons([Vc(x) for x in v],body);bp=[];bt=[]
    for sd,sg in(('L',1),('R',-1)):
        e=jt('eye.'+sd);b0=len(bp);NS=8
        for i in range(NS+1):
            u=i/NS;dx=-.15+.40*u;y=e[1]+.175+.065*math.sin(min(1,u*1.25)*math.pi*.62)-.05*max(0,u-.7);th=(.028 if fem else .040)*(1-.75*u**2)*(.75+.25*min(1,u*5))
            for q in(-1,1):
                h=bv.ray_cast(Vc((e[0]+dx*sg,y+q*th,e[2]+3)),Vc((0,0,-1)))[0];bp.append(np.array([e[0]+dx*sg,y+q*th,(h.z if h else e[2])+.014]))
        for i in range(NS):
            A,B,C_,D_=b0+2*i,b0+2*i+1,b0+2*i+2,b0+2*i+3;T=[(A,C_,B),(B,C_,D_)];bt+=T if sg>0 else [t[::-1] for t in T]
    bw=np.zeros((len(bp),len(BN)));bw[:,2]=1;parts.append(([(t,'brow') for t in bt],np.array(bp),bw))
    for m,off,it in(('shirt',.15,9 if fem else 4),('pants',.12,2),('shoe',.13,1),('hairS',.0,3)):
        ps,ws,f,_=clip(v,WT,TRI,fld[m]);mk=np.zeros(len(ps),bool);mk[[x for q in f for x in q]]=1
        vv=smooth(ps,f,it,mk);n=normals(vv,f)
        if m=='hairS':   # volume grows away from the hairline
            d=np.concatenate([fld[m],np.zeros(len(ps)-len(v))]);vv=vv+n*(.012+(.25 if fem else .19)*np.clip(d/.45,0,1)**.6)[:,None]
        else:vv=vv+n*off
        if m=='shirt':
            lo=np.clip((hip[1]+.6-vv[:,1])/1.4,0,1)[:,None];vv+=n*np.array([1,0,1])*lo*.14*mk[:,None]
        if m=='pants':
            lo=np.clip((hip[1]-2.2-vv[:,1])/3,0,1)[:,None];vv+=n*np.array([1,0,1])*lo*.16*mk[:,None]
        parts.append(([(q,m) for q in f],vv,ws))
    parts.append(([(q,'hairL') for q in F['helper-hair'] if (lambda c:c[2]<ey[2]-.75 and c[1]<ey[1]+.5 and (c[1]>neck[1]-1.0))(v[q].mean(0))],v,WT));parts.append(([(q,'skirt') for q in F['helper-skirt']],v,WT))
    for s in('l','r'):
        f=F['helper-%s-eye'%s];ix=sorted({i for q in f for i in q});c=v[ix].mean(0);zf=v[ix][:,2].max()
        ve=v.copy();ve[ix]=c+(v[ix]-c)*1.05+np.array([0,0,.02])
        parts.append(([(q,'pupil' if np.hypot(*(v[q].mean(0)-c)[:2])<.052 and v[q].mean(0)[2]>c[2] else 'eye') for q in f],ve,WT))
    # to blender, decimate each part, keep weights as vertex groups
    RV=[];RW=[];RF=[]
    for faces,vv,WW in parts:
        ix=sorted({i for q,_ in faces for i in q});mp={a:b for b,a in enumerate(ix)}
        me=bpy.data.meshes.new('m');me.from_pydata([tuple(x) for x in vv[ix]],[],[[mp[i] for i in q] for q,_ in faces]);ms=[m for _,m in faces]
        for k in MT:me.materials.append(bpy.data.materials.get(k) or bpy.data.materials.new(k))
        for p,m in zip(me.polygons,ms):p.material_index=MT.index(m)
        o=bpy.data.objects.new('o',me);bpy.context.scene.collection.objects.link(o)
        wt=WW[ix].copy();sharp=set()
        if ms[0]=='hairL':wt[:]=0;wt[:,2]=1
        if ms[0] in('eye','pupil'):wt[:]=0;wt[:,2]=1
        if ms[0]=='skirt':
            y=vv[ix][:,1];kn=jt('lowerleg01.L')[1];wt[:]=0;t=np.clip((hip[1]-.5-y)/1.0,0,1);u=np.clip((kn+.45-y)/.7,0,1);xx=np.clip(.5+vv[ix][:,0]/1.6,0,1);wt[:,0]=1-t
            for sd,fx in(('L',xx),('R',1-xx)):wt[:,BN.index('ul'+sd)]=t*(1-u)*fx;wt[:,BN.index('ll'+sd)]=t*u*fx
        for k,b in enumerate(BN):
            vg=o.vertex_groups.new(name=b)
            for i in np.nonzero(wt[:,k]>.01)[0]:vg.add([int(i)],float(wt[i,k]),'REPLACE')
        den=o.vertex_groups.new(name='den')
        for i,a in enumerate(ix):
            d=1.0
            if ms[0] in('skin','lip') and WW[a][2]>.5:d=.06 if vv[a][2]>ey[2]-.6 else .6
            den.add([i],d,'REPLACE')
        n=sum(len(p.vertices)-2 for p in me.polygons);tgt={'skin':2300,'lip':2300,'brow':2300,'shirt':520,'pants':420,'shoe':170,'hairS':340,'hairL':300,'skirt':170,'eye':90,'pupil':90}[ms[0]]
        md=o.modifiers.new('d','DECIMATE');md.ratio=min(1,tgt/n)
        if ms[0] in('skin','lip'):md.vertex_group='den';md.vertex_group_factor=60;md.invert_vertex_group=False
        ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m2=bpy.data.meshes.new_from_object(ev);m2.calc_loop_triangles()
        b0=len(RV);bw=np.zeros((len(m2.vertices),len(BN)))
        for i,x in enumerate(m2.vertices):
            RV.append(list(x.co))
            for gg in x.groups:
                if gg.group<len(BN):bw[i,gg.group]=gg.weight
        bw/=np.maximum(bw.sum(1,keepdims=True),1e-6);RW+=list(bw)
        for t in m2.loop_triangles:RF.append((m2.polygons[t.polygon_index].material_index,[b0+i for i in t.vertices]))
        bpy.data.objects.remove(o)
    RV=np.array(RV);RW=np.array(RW)
    # split vertices between materials so colours stay crisp
    key={};nv=[];nf=[[] for _ in MT]
    for m,t in RF:
        for i in t:
            k=(i,m if MT[m] not in('skin',) else 0)
            if k not in key:key[k]=len(nv);nv.append(i)
            nf[m].append(key[k])
    RV=RV[nv];RW=RW[nv]
    rest=dict(hips=jt('spine05'),chest=jt('spine03'),head=jt('neck02'))
    for s in'LR':rest.update({'ua'+s:jt('upperarm01.'+s),'la'+s:jt('lowerarm01.'+s),'ha'+s:jt('wrist.'+s),'ul'+s:jt('upperleg01.'+s),'ll'+s:jt('lowerleg01.'+s),'ft'+s:jt('foot.'+s)})
    foot=RV[:,1].min();P={};HM={};CM={}
    for pn,p in POSE.items():
        R={};T={}
        Rb=eul(*p['body']);R['hips']=Rb if not pn in('sit','pay','sleep','drive') else Rb;T['hips']=rest['hips']
        R['chest']=Rb@eul(*p['chest']);T['chest']=T['hips']+R['hips']@(rest['chest']-rest['hips'])
        R['head']=R['chest']@eul(*p['head']);T['head']=T['chest']+R['chest']@(rest['head']-rest['chest'])
        for i,s in enumerate('LR'):
            T['ua'+s]=T['chest']+R['chest']@(rest['ua'+s]-rest['chest']);R['ua'+s]=rot(rest['la'+s]-rest['ua'+s],np.array(p['ua'][i],float))
            T['la'+s]=T['ua'+s]+R['ua'+s]@(rest['la'+s]-rest['ua'+s]);R['la'+s]=rot(rest['ha'+s]-rest['la'+s],np.array(p['la'][i],float));T['ha'+s]=T['la'+s]+R['la'+s]@(rest['ha'+s]-rest['la'+s]);R['ha'+s]=R['la'+s]
            T['ul'+s]=T['hips']+(rest['ul'+s]-rest['hips']);R['ul'+s]=rot(rest['ll'+s]-rest['ul'+s],np.array(p['ul'][i],float))
            T['ll'+s]=T['ul'+s]+R['ul'+s]@(rest['ll'+s]-rest['ul'+s]);R['ll'+s]=rot(rest['ft'+s]-rest['ll'+s],np.array(p['ll'][i],float));T['ft'+s]=T['ll'+s]+R['ll'+s]@(rest['ft'+s]-rest['ll'+s]);R['ft'+s]=np.eye(3) if pn!='drive' else eul(-.35,0,0)
        q=sum(RW[:,k:k+1]*((RV-rest[b])@R[b].T+T[b]) for k,b in enumerate(BN))
        g0=q[:,1].min() if not pn.startswith(('sit','pay','sleep','drive')) else T['hips'][1]-1.35  # seated: origin = seat surface
        c=np.array([T['hips'][0],g0,T['hips'][2]]);q=(q-c)*.1
        q=q*np.array([-1,1,-1])   # face -Z like the other models, metres
        P[pn]=q
        fl=np.diag([-1,1,-1.])
        def mt(b,off):
            RR=fl@R[b]@fl;o=fl@((T[b]-c)*.1);return [round(float(x),4) for x in np.concatenate([RR.ravel(),o])]
        HM[pn]=mt('head',0);CM[pn]=mt('chest',0)
    hy=float((crown-rest['head'][1])*.1);er=float((ey[2]-rest['head'][2])*.1)
    out[ty]=dict(n=len(nv),idx={MT[m]:base64.b64encode(np.array(t,np.uint16).tobytes()).decode() for m,t in enumerate(nf)},pos={k:base64.b64encode(np.round(q*8000).astype(np.int16).tobytes()).decode() for k,q in P.items()},head=HM,chest=CM,crown=round(hy,4),eye=[round(float((ey[1]-rest['head'][1])*.1),4),round(er,4)],h=round(float((crown-foot)*.1),3))
    print(ty,'verts',len(nv),'tris',sum(map(len,nf))//3,'height',out[ty]['h'],{MT[m]:len(t)//3 for m,t in enumerate(nf)})
    prev.append((ty,P,nf))
json.dump(out,open(OUT,'w'),indent=0)
if len(sys.argv)>3:
    from mathutils import Vector
    C=dict(skin=(.45,.24,.14),shirt=(.75,.12,.1),pants=(.05,.08,.2),shoe=(.03,.03,.03),hairS=(.012,.01,.01),hairL=(.012,.01,.01),skirt=(.1,.2,.4),eye=(.8,.8,.78),pupil=(.02,.01,.01),lip=(.42,.14,.11),brow=(.03,.02,.015))
    sc=bpy.context.scene
    for k,c in C.items():
        m=bpy.data.materials[k];m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.55
    x=0
    for i,(ty,P,nf) in enumerate(prev):
        for j,pn in enumerate(('hail','sit','walk1','drive','phone')[i%5:i%5+2] if i<4 else ('sleep','walk4')):
            fem='woman' in ty;tris=[];mi=[]
            for m,t in enumerate(nf):
                if MT[m]=='hairL' and not fem:continue
                if MT[m]=='skirt' and not (ty=='oldwoman'):continue
                for a in range(0,len(t),3):tris.append(t[a:a+3]);mi.append(m)
            me=bpy.data.meshes.new('p');me.from_pydata([(q[0]*-1+x,q[2]*1,q[1]) for q in P[pn]],[],tris)
            for k in MT:me.materials.append(bpy.data.materials[k])
            for p,m in zip(me.polygons,mi):p.material_index=m;p.use_smooth=True
            sc.collection.objects.link(bpy.data.objects.new('p',me));x+=.95
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,.85,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
    l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));l.data.energy=3;l.rotation_euler=(.8,.3,.5);sc.collection.objects.link(l)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=False
    sc.render.resolution_x=1500;sc.render.resolution_y=420
    for n,(p,t,ln) in enumerate((((4.3,-9,1.4),(4.3,0,.8),32),((2.9,-2.6,1.6),(2.9,0,1.35),40))):
        cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();cam.data.lens=ln;sc.render.filepath=sys.argv[3]+f'_{n}.png';bpy.ops.render.render(write_still=True)
