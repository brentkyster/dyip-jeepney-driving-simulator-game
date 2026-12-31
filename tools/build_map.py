"""Builds game map data from real sources: OSM vector tiles (OpenFreeMap), OSRM road routing, AWS terrain tiles.
usage: build_map.py <workdir with tiles/> <outdir> [route ids]"""
import warnings;warnings.filterwarnings('ignore')
import sys,os,json,math,urllib.request,collections
import numpy as np, mapbox_vector_tile as mvt
from PIL import Image
from shapely.geometry import shape,LineString,Point,Polygon,box,MultiPolygon,MultiLineString
from shapely.ops import linemerge,unary_union,transform
from shapely.strtree import STRtree
from shapely import affinity,make_valid
W,OUT=sys.argv[1],sys.argv[2]
R={
'up':dict(loop=1,out=[(14.6539,121.0728),(14.6562,121.0728),(14.6588,121.0729),(14.6594,121.0700),(14.6575,121.0690),(14.6575,121.0650),(14.6548,121.0622),(14.6528,121.0621),(14.6474,121.0621),(14.6475,121.0668),(14.6524,121.0692),(14.6539,121.0726)]),
'cubao':dict(out=[(14.62275,121.0528),(14.6218,121.0480),(14.6247,121.0420),(14.6241,121.0350),(14.6222,121.0250),(14.6188,121.0150),(14.6180,121.0050),(14.5994,120.9839)],
  back=[(14.5994,120.9841),(14.6031,120.9848),(14.6056,120.9880),(14.6097,120.9930),(14.6150,120.9990),(14.6180,121.0050),(14.6188,121.0150),(14.6222,121.0250),(14.6241,121.0350),(14.6247,121.0420),(14.6218,121.0480),(14.6229,121.0530)]),
'baclaran':dict(out=[(14.5346,120.9935),(14.5418,120.9950),(14.5567,120.9910),(14.57402,120.98300),(14.5882,120.9812),(14.5953,120.9777),(14.5985,120.9758)],
  back=[(14.6008,120.9733),(14.5953,120.9777),(14.5853,120.9793),(14.5747,120.9818),(14.5683,120.9849),(14.5567,120.9910),(14.5418,120.9950),(14.5346,120.9935)]),
'cebu':dict(loop=1,out=[(10.3303,123.8984),(10.32253,123.8993),(10.3168,123.9035),(10.3140,123.9125),(10.3106,123.9181),(10.3140,123.9125),(10.3285,123.9060),(10.3303,123.8984)]),
'baguio':dict(out=[(16.4130,120.5942),(16.41431,120.60827),(16.4196,120.6270)],
  back=[(16.4196,120.6270),(16.4185,120.6228),(16.41588,120.61829),(16.41431,120.60827),(16.4075,120.5985),(16.4130,120.5942)]),
'davao':dict(out=[(7.0449,125.5694),(7.06436,125.60715),(7.06403,125.60984),(7.0725,125.6125),(7.0815,125.6235)],
  back=[(7.0815,125.6235),(7.06518,125.60834),(7.06436,125.60715),(7.05615,125.57749),(7.0449,125.5694)]),
}
WID={'motorway':15,'trunk':15,'primary':13,'secondary':11,'tertiary':9,'minor':6.5,'service':4,'busway':7,'raceway':6}
def osrm(pts):
    u='https://routing.openstreetmap.de/routed-car/route/v1/driving/'+';'.join(f'{b},{a}' for a,b in pts)+'?overview=full&geometries=geojson&steps=true&continue_straight=true'
    key=os.path.join(W,'osrm_%x.json'%(hash(u)&0xffffffffff) if 0 else 'osrm_'+__import__('hashlib').md5(u.encode()).hexdigest()+'.json')
    if not os.path.exists(key):
        import time;time.sleep(1.5) # community server: stay under 1 request/s, never parallel
        b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'curl/8'}),timeout=40).read();open(key,'wb').write(b)
    r=json.load(open(key))['routes'][0]
    names=[]
    for l in r['legs']:
        for s in l['steps']:
            if s['name'] and (not names or names[-1]!=s['name']): names.append(s['name'])
    return r['geometry']['coordinates'],names
def plen(c): return sum(math.hypot((a[0]-b[0])*107700,(a[1]-b[1])*110574) for a,b in zip(c,c[1:]))
def pdist(c,q):
    l=LineString([((x-q[1])*107700,(y-q[0])*110574) for x,y in c]);return l.distance(Point(0,0))
def clean(pts):
    """drop waypoints the router already honours, and nudge those that snapped to the wrong carriageway"""
    pts=list(pts);best=osrm(pts);orig=list(pts)
    ok=lambda c:all(pdist(c,q)<75 for q in orig)
    for rnd in range(1):
        i=1
        while i<len(pts)-1:
            t=pts[:i]+pts[i+1:];r=osrm(t)
            if ok(r[0]) and plen(r[0])<=plen(best[0])+30: pts,best=t,r
            else: i+=1
    return best
def tiles(la0,lo0,la1,lo1):
    n=2**14;f=lambda la,lo:(int((lo+180)/360*n),int((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n))
    a,b=f(la0,lo0);c,d=f(la1,lo1)
    return [(x,y) for x in range(a,c+1) for y in range(d,b+1)]
def polys(g):
    if g.is_empty:return []
    if g.geom_type=='Polygon':return [g]
    if hasattr(g,'geoms'):return [q for p in g.geoms for q in polys(p)]
    return []
def lines(g):
    if g.is_empty:return []
    if g.geom_type=='LineString':return [g]
    if hasattr(g,'geoms'):return [q for p in g.geoms for q in lines(p)]
    return []
dm=lambda c:[int(round(v*10)) for p in c for v in p[:2]]
def build(rid):
    cfg=R[rid];paths={};street={}
    for k in('out','back'):
        if k in cfg: paths[k],street[k]=clean(cfg[k])
    allp=[p for v in paths.values() for p in v]
    lo=[p[0] for p in allp];la=[p[1] for p in allp];LA=(min(la)+max(la))/2;LO=(min(lo)+max(lo))/2
    mx=111320*math.cos(math.radians(LA));my=110574
    P=lambda lon,lat:((lon-LO)*mx,-(lat-LA)*my)
    RL={}
    for k,v in paths.items():
        pts=[]
        for p in v:
            q=P(*p)
            if not pts or math.dist(pts[-1],q)>.5: pts.append(q)
        RL[k]=LineString(pts)
    rt=unary_union(list(RL.values()));cor=rt.buffer(300);near=rt.buffer(150)
    m=.0032;TS=tiles(min(la)-m,min(lo)-m,max(la)+m,max(lo)+m)
    G=collections.defaultdict(list)
    for x,y in TS:
        fn=f'{W}/tiles/v_{x}_{y}.pbf'
        if not os.path.exists(fn): print('missing tile',x,y);continue
        d=mvt.decode(open(fn,'rb').read(),default_options={'y_coord_down':True});n=2**14
        for L in('transportation','transportation_name','building','water','landcover','landuse','park','poi'):
            if L not in d:continue
            e=d[L]['extent']
            def tr(a,b,z=None):
                a=np.asarray(a);b=np.asarray(b);X=(x+a/e)/n;Y=(y+b/e)/n
                lat=np.degrees(np.arctan(np.sinh(math.pi*(1-2*Y))));return ((X*360-180)-LO)*mx,-(lat-LA)*my
            bx=box(0,0,e,e)
            for f in d[L]['features']:
                try:
                    g=shape(f['geometry'])
                    if not g.is_valid:g=make_valid(g)
                    g=g.intersection(bx)
                    if g.is_empty:continue
                    g=transform(tr,g)
                except Exception as er: continue
                G[L].append((g,f['properties']))
    # roads
    names=[(l,p.get('name')) for g,p in G['transportation_name'] for l in lines(g) if p.get('name')]
    nt=STRtree([a for a,_ in names])
    grp=collections.defaultdict(list);rails=collections.defaultdict(list)
    for g,p in G['transportation']:
        c=p.get('class')
        for l in lines(g):
            if not l.intersects(cor):continue
            if c in('transit','rail'):
                if p.get('subclass') in('light_rail','subway','rail','monorail') and p.get('brunnel')!='tunnel': rails[p.get('brunnel')=='bridge' or p.get('subclass') in('light_rail',)].append(l)
                continue
            if c not in WID or (c=='service' and p.get('service') in('parking_aisle','driveway')):continue
            if p.get('brunnel')=='tunnel':continue
            grp[(c,1 if p.get('oneway') else 0,1 if p.get('brunnel')=='bridge' else 0,p.get('layer',0) or 0,1 if p.get('ramp') else 0)].append(l)
    roads=[]
    for (c,ow,br,ly,rp),ls in grp.items():
        mg=linemerge(MultiLineString(ls)) if len(ls)>1 else ls[0]
        w=WID[c]*(0.72 if ow and c not in('minor','service') else 1)*(0.6 if rp else 1)
        for l in lines(mg):
            for q in lines(l.intersection(cor)):
                q=q.simplify(.35)
                if q.length<4:continue
                mid=q.interpolate(.5,normalized=True);nm=None
                for i in nt.query(mid.buffer(6)):
                    if names[i][0].distance(mid)<4: nm=names[i][1];break
                onroute=q.buffer(5).intersection(rt).length>min(q.length*.5,40)
                roads.append(dict(l=q,c=c,o=ow,b=br if not onroute else 0,B=br,w=w,n=nm,r=1 if onroute else 0))
    # widen/annotate route; NPC lane info by nearest road
    tree=STRtree([r['l'] for r in roads])
    def nr(pt,head=None):
        best=None
        for i in tree.query(pt.buffer(9)):
            d=roads[i]['l'].distance(pt)
            if roads[i]['b']:d+=5
            if roads[i]['c']=='service':d+=2
            if best is None or d<best[0]:best=(d,roads[i])
        return best and best[1]
    route={}
    for k,l in RL.items():
        l=l.simplify(.25);n=int(l.length/5);pts=[l.interpolate(i*l.length/n) for i in range(n+1)]
        inf=[]
        for p in pts:
            r=nr(p);inf.append((r['w'],r['o'],r['n'],r['B']) if r else (inf[-1] if inf else (8,0,None,0)))
        br=sum(1 for i in inf if i[3])*5
        print(rid,k,round(l.length),'m bridges',br,'m',street[k][:40])
        route[k]=dict(p=dm([(p.x,p.y) for p in pts]),w=[int(i[0]*10) for i in inf],o=[i[1] for i in inf],n=[],len=round(l.length))
        last=None
        for i,f in enumerate(inf):
            if f[2] and f[2]!=last: route[k]['n'].append([i,f[2]]);last=f[2]
        # crossings with bigger roads -> traffic lights / stops
        X=[]
        for r in roads:
            if r['b'] or not r['n'] or r['c'] in('service',):continue
            I=r['l'].intersection(l.buffer(6))
            if I.is_empty:continue
            for q in lines(I):
                a=l.project(q.interpolate(.5,normalized=True))
                if q.length<34 : X.append((a,r['n'],r['c']))
        X.sort();route[k]['x']=[[round(a),b,c] for a,b,c in X]
    # POIs near route
    pois=[];seen=set()
    KC={'school','college','hospital','place_of_worship','town_hall','railway','park','fuel','stadium','library','police','fire_station','shop','grocery','attraction','museum','bank','fast_food','restaurant','lodging','bus','theatre','monument','art_gallery','castle','information','cinema','office'}
    for g,p in G['poi']:
        n=p.get('name:en') or p.get('name')
        if not n or p.get('class') not in KC or g.geom_type!='Point':continue
        d=rt.distance(g)
        if d<85 and (n not in seen):
            seen.add(n);pois.append(dict(n=n,c=p['class'],s=p.get('subclass'),x=int(g.x*10),y=int(g.y*10),r=p.get('rank',99)))
    # buildings
    clear=unary_union([r['l'].buffer(r['w']/2+(1.8 if r['r'] else .6),cap_style=2) for r in roads if not r['b'] and (r['r'] or r['c'] not in('service',))]+[rt.buffer(6)])
    ct=clear
    bl=[]
    from shapely.prepared import prep
    pc=prep(ct);pn=prep(near)
    for g,p in G['building']:
        for q in polys(g):
            if q.area<14 or not pn.intersects(q):continue
            q=q.simplify(.7)
            if pc.intersects(q):
                q=q.difference(ct)
            for z in polys(q):
                if z.area<14:continue
                z=Polygon(z.exterior).simplify(.6)
                if not z.is_valid or z.area<14:continue
                h=p.get('render_height') or 0
                bl.append((z,h))
    # water & green
    def area(L,flt,tol,mn):
        gs=[q for g,p in G[L] if flt(p) for q in polys(g.buffer(.2)) if q.intersects(cor)]
        if not gs:return []
        return [q for z in polys(unary_union(gs).intersection(cor)) for q in polys(z.simplify(tol)) if q.area>mn]
    water=area('water',lambda p:p.get('brunnel')!='tunnel',1,30)
    green=area('landcover',lambda p:p.get('class') in('grass','wood'),2,120)+area('park',lambda p:1,2,200)+area('landuse',lambda p:p.get('class') in('cemetery','pitch','playground'),2,120)
    # elevation, smoothed (DEM includes roofs)
    b=cor.bounds;C=20;x0=math.floor(b[0]/C)*C;y0=math.floor(b[1]/C)*C;nx=int((b[2]-x0)/C)+2;ny=int((b[3]-y0)/C)+2
    imgs={}
    def el(lat,lon):
        n=2**14;X=(lon+180)/360*n;Y=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
        k=(int(X),int(Y))
        if k not in imgs:
            f=f'{W}/tiles/e_{k[0]}_{k[1]}.png'
            if not os.path.exists(f): imgs[k]=None
            else:
                a=np.asarray(Image.open(f).convert('RGB')).astype(float);imgs[k]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
        a=imgs[k]
        return np.nan if a is None else a[min(255,int((Y%1)*256)),min(255,int((X%1)*256))]
    E=np.array([[el(LA-(y0+j*C)/my,LO+(x0+i*C)/mx) for i in range(nx)] for j in range(ny)])
    E=np.where(np.isnan(E),np.nanmean(E),E)
    def blur(a,s):
        r=int(s*3);k=np.exp(-np.arange(-r,r+1)**2/(2*s*s));k/=k.sum()
        for ax in(0,1):a=np.apply_along_axis(lambda v:np.convolve(np.pad(v,r,mode='edge'),k,'valid'),ax,a)
        return a
    E=blur(E,2.4 if rid=='baguio' else 6);E-=E.min()
    if rid in('baclaran','cubao','davao'):E*=.7
    print('  elev range',E.max().round(1),'roads',len(roads),'bld',len(bl),'pois',len(pois),'grid',nx,ny,'rails',sum(map(len,rails.values())),'water',len(water),'green',len(green))
    tan=lambda q:dm(q.exterior.coords[:-1])
    D=dict(id=rid,loop=cfg.get('loop',0),lat=LA,lon=LO,route=route,
      grid=dict(x=x0,y=y0,c=C,nx=nx,ny=ny,h=[int(v*20) for v in E.ravel()]),
      roads=[[r['c'],r['o'],r['b'],int(r['w']*10),r['n'] or '',r['r'],dm(r['l'].coords)] for r in roads],
      rails=[[int(k),dm(l.simplify(.5).coords)] for k,v in rails.items() for l in lines(linemerge(MultiLineString(v)) if len(v)>1 else v[0]) if l.intersects(near)],
      bld=[[int(h),tan(z)] for z,h in bl],water=[tan(q) for q in water],green=[tan(q) for q in green],pois=pois)
    s='{\n'+',\n'.join(json.dumps(k)+':'+json.dumps(v,separators=(',',':'),ensure_ascii=False) for k,v in D.items())+'\n}'
    open(f'{OUT}/{rid}.json','w').write(s);print('  size',len(s)//1024,'KB')
if __name__=='__main__' and sys.argv[3:4]==['routes']:
    for r in sys.argv[4:] or R:
        for k in('out','back'):
            if k in R[r]: c,n=clean(R[r][k]);print(r,k,round(plen(c)),n,flush=True)
elif __name__=='__main__':
    for r in (sys.argv[3:] or R): build(r)
