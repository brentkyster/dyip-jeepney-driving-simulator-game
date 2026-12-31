"""Tagalog voice lines with Meta MMS-TTS (tgl, CC BY-NC 4.0) via onnxruntime. usage: build_voices.py <model dir> <outdir>"""
import sys,os,subprocess,numpy as np,onnxruntime as ort
from scipy.io import wavfile
M,O=sys.argv[1:3]
tok={}
for l in open(M+'/tokens.txt',encoding='utf8'):
    a=l.rstrip('\n').rsplit(' ',1)
    if len(a)==2: tok[a[0] if a[0] else ' ']=int(a[1])
S=ort.InferenceSession(M+'/model.onnx')
def say(t,ls=1.0,seed=0):
    ids=[tok[c] for c in t.lower() if c in tok];x=[0]
    for i in ids:x+=[i,0]
    y=S.run(None,{'x':np.array([x],np.int64),'x_length':np.array([len(x)],np.int64),'noise_scale':np.array([.667],np.float32),'length_scale':np.array([ls],np.float32),'noise_scale_w':np.array([.8],np.float32)})[0]
    return y.reshape(-1)
L={'para1':'para po','para2':'sa tabi lang po','para3':'para po, diyan lang po','para4':'mama, para','bayad1':'bayad po','bayad2':'bayad daw po','bayad3':'manong, bayad po, isa lang',
'sukli1':'manong, sukli ko po','sukli2':'kulang po yung sukli','salamat1':'salamat po','salamat2':'salamat manong, ingat po','slow':'manong, dahan dahan naman po','lampas':'lampas na po, para nga eh','galit':'ano ba yan, ang bagal','sakay':'sakay na, sakay na, maluwag pa','kasya':'kasya pa, isa pa, usog usog lang po','horn':'hoy, magdahan dahan ka naman','barker':'oh, aalis na, aalis na, isa na lang','huli':'boss, itabi mo muna, lisensya','baha':'baha po, manong','swerte':'swerte mo ngayon manong','gising':'ay, lampas na ako','takot':'dios ko po, manong'}
if len(sys.argv)>3:   # intro narration → one JSON
    import json,base64
    L={'n1':'alas sais ng umaga. gising na ang kalsada','n2':'isang lumang jeep. isang pamilyang umaasa','n3':'bawat barya, may kwento','n4':'may malas. may swerte. at laging may trapik','n5':'handa ka na ba. tara, pasada na'};J={}
    for k,t in L.items():
        y=say(t,1.12);y=y/np.abs(y).max()*.9;wavfile.write('/tmp/_n.wav',16000,(y*32767).astype(np.int16));p=.82
        J[k+'_o']=base64.b64encode(subprocess.run(['ffmpeg','-v','error','-i','/tmp/_n.wav','-af',f'asetrate={int(16000*p)},atempo={1/p*.98:.4f},highpass=f=70,silenceremove=1:0:-45dB,loudnorm=I=-15,aresample=24000','-b:a','56k','-ac','1','-f','mp3','-'],check=True,stdout=subprocess.PIPE).stdout).decode();print(k,round(len(y)/16000/.98,2))
    json.dump(J,open(O+'/'+sys.argv[3],'w'));sys.exit()
V={'m':1.0,'f':1.32,'o':0.86}   # pitch factors: man / woman / elder
for k,t in L.items():
    y=say(t,1.05);y=y/np.abs(y).max()*.9;wavfile.write('/tmp/_v.wav',16000,(y*32767).astype(np.int16))
    for v,p in V.items():
        f=f"asetrate={int(16000*p)},atempo={1/p*(1.0 if v!='o' else .95):.4f},highpass=f=90,silenceremove=1:0:-45dB,loudnorm=I=-17,aresample=22050"
        subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/_v.wav','-af',f,'-b:a','40k','-ac','1',f'{O}/{k}_{v}.mp3'],check=True)
