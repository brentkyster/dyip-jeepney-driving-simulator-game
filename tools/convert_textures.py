from PIL import Image,ImageEnhance,ImageFilter
import numpy as np,json
O='/home/user/jeepney/tex/';T='hdr/t/'
def g(n,k='diff'):return Image.open(f'{T}{n}__{n}_{k}_1k.jpg').convert('RGB')
def norm(im,mean,con=1,sat=1):  # set mean level so vertex tints behave, flatten large-scale blotches a little
    a=np.asarray(im).astype(float);a=a+(a.mean((0,1))-np.asarray(im.filter(ImageFilter.GaussianBlur(160))).astype(float))*.6;m=a.mean();l=a.mean(2,keepdims=True);a=l+(a-l)*sat;a=(a-m)*con+mean;return Image.fromarray(a.clip(0,255).astype('uint8'))
norm(g('asphalt_02'),92,1.05,.7).save(O+'asphalt.jpg',quality=84);g('asphalt_02','nor_gl').resize((512,512)).save(O+'asphalt_n.jpg',quality=88)
norm(g('concrete_pavement'),150,1,.7).resize((512,512),1).save(O+'concrete.jpg',quality=86)
norm(g('worn_corrugated_iron'),168,.8,.5).resize((512,512),1).save(O+'roof.jpg',quality=86)
for k in('res','off0','off1','off2','shop','shut'):
    im=Image.open(f'fr/{k}.jpg');a=np.asarray(im).astype(float);print(k,a.mean((0,1)).astype(int),im.size)
    if k=='off2':a=a*1.5+8
    Image.fromarray(a.clip(0,255).astype('uint8')).save(O+k+'.jpg',quality=86)
    if k!='shut':Image.open(f'fr/{k}_g.png').resize((512,64) if k=='shop' else (256,192),0).save(O+k+'_g.jpg',quality=90)
P={}
for n,k in [('dawn','qwantani_dawn_puresky'),('day','kloofendal_48d_partly_cloudy_puresky'),('late','table_mountain_2_puresky'),('sunset','qwantani_sunset_puresky'),('dusk','qwantani_dusk_2_puresky'),('cloud','kloofendal_overcast_puresky')]:
    im=Image.open(f'sk/{k}.jpg');im=ImageEnhance.Color(im).enhance(.82 if n in('dusk','day','late') else .95);im.save(O+f'sky_{n}.jpg',quality=84)
    a=(np.asarray(im.resize((256,66),4))/255.)**2.2;P[n]=dict(hor=a[56:63].reshape(-1,3).mean(0).round(3).tolist(),top=a[5:35].reshape(-1,3).mean(0).round(3).tolist())
print(json.dumps(P))
