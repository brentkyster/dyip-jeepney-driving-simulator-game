import json,sys,os
D=sys.argv[1];o={}
for r in('up','cubao','baclaran','cebu','baguio','davao'):
    d=json.load(open(f'{D}/{r}.json'));q=d['route']['out'];p=q['p'];n=len(p)//2;st=max(1,n//140)
    o[r]=dict(len=q['len'],loop=d['loop'],line=[p[2*i+k]//10 for i in list(range(0,n,st))+[n-1] for k in(0,1)],streets=[x for i,x in q['n']],bld=len(d['bld']),roads=len(d['roads']))
json.dump(o,open(f'{D}/index.json','w'),separators=(',',':'),ensure_ascii=False)
