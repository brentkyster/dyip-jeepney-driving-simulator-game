"""Rewrites the file list inside sw.js. Run from the repo root after changing anything in audio, data, img, lib, models or tex."""
import hashlib,json,os,re
H={}
for d in('audio','data','img','lib','models','tex'):
    for r,_,fs in os.walk(d):
        for f in fs:
            p=os.path.join(r,f).replace(os.sep,'/')
            if not f.endswith(('.txt','.md')):H[p]=hashlib.sha1(open(p,'rb').read()).hexdigest()[:8]
C=['./','manifest.webmanifest','css/style.css']+sorted('js/'+f for f in os.listdir('js') if f.endswith('.js'))
s=open('sw.js').read()
s=re.sub(r'const BIG=.*;',lambda m:'const BIG='+json.dumps(dict(sorted(H.items())),separators=(',',':'))+';',s)
s=re.sub(r'const CODE=.*;',lambda m:'const CODE='+json.dumps(C,separators=(',',':'))+';',s)
open('sw.js','w').write(s);print(len(H),'assets,',len(C),'code files')
