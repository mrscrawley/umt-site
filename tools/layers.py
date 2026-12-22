# слои лотка, белый контейнер с крышкой и чёрные версии серий для ряда размеров
import json,re
import numpy as np
from PIL import Image,ImageFilter
M='media/'
def op(f):return Image.open(M+f).convert('RGBA')
def bb(im):return im.split()[3].point(lambda v:255*(v>40)).getbbox()
# --- слои: средний - прозрачный лоток с зелёным оттенком, в той же рамке, что и кадры сцены
f1=op('seal/f001.webp');B=bb(f1);c=op('hero-clear-pp.webp');cb=bb(c);c=c.crop(cb).resize((B[2]-B[0],B[3]-B[1]),Image.LANCZOS)
a=np.asarray(c).astype(float);L=a[...,:3].mean(2)/255
lo,hi=np.percentile(L[a[...,3]>120],[3,97]);t=np.clip((L-lo)/(hi-lo),0,1)[...,None]
rgb=np.array([70,132,52])*(1-t)+np.array([226,250,214])*t
al=np.clip(a[...,3]*(.6+.4*t[...,0]),0,255)
mid=Image.new('RGBA',(1280,720));mid.paste(Image.fromarray(np.dstack([rgb,al]).astype('uint8')),(B[0],B[1]));mid.save(M+'seal/layer-mid.webp',quality=88)
# --- картинка слоёв для телефона
W=Image.new('RGBA',(1280,720));s=.68;w,h=int(1280*s),int(720*s)
for im,dy in((f1,122),(mid,0),(f1,-122)):
    r=im.resize((w,h),Image.LANCZOS);l=Image.new('RGBA',W.size);l.paste(r,(int(640-640*s),int(405+dy-430*s)));W=Image.alpha_composite(W,l)
W.resize((960,540),Image.LANCZOS).save(M+'seal/s-layers.webp',quality=86)
# --- белый контейнер с прозрачной крышкой
lid=op('cat-lid.webp').resize((1280,1280),Image.LANCZOS);lb=bb(lid);wt=op('hero-white.webp');wt=wt.crop(bb(wt))
nw=int((lb[2]-lb[0])*.955);nh=int(nw*wt.height/wt.width);wt=wt.resize((nw,nh),Image.LANCZOS)
o=Image.new('RGBA',lid.size);o.paste(wt,((lb[0]+lb[2]-nw)//2,lb[3]-nh-2))
k=np.asarray(lid).astype(float).copy();yy=np.arange(1280)[:,None];cut=lb[1]+(lb[3]-lb[1])*.72
k[...,3]*=.62*np.clip((cut-yy)/60,0,1)
o=Image.alpha_composite(o,Image.fromarray(k.astype('uint8')));o.resize((900,900),Image.LANCZOS).save(M+'cat-lid-white.webp',quality=88)
# --- чёрный лоток в рамке плитки
b=op('hero-black.webp');b=b.crop(bb(b));q=Image.new('RGBA',(900,900));nw=int(900*.81);nh=int(nw*b.height/b.width);q.paste(b.resize((nw,nh),Image.LANCZOS),((900-nw)//2,int(900*.89)-nh));q.save(M+'cat-tray-black.webp',quality=88)
# --- ряд размеров: каждая серия чёрным, обрезано ровно по лотку
SER=['p136','p140','p142','p142h','p150','p185','tray','p187f','p190','p205','p227','p238','p260','p325']
for n in SER:
    if n=='tray':im=b.copy();im.thumbnail((700,700),Image.LANCZOS);im.save(M+'row/tray.webp',quality=88);continue
    im=op(f'cat-{n}.webp');im=im.crop(bb(im))
    if n not in('p150','p185','p187f'):
        a=np.asarray(im).astype(float);L=a[...,:3].mean(2)/255;m=a[...,3]>150
        lo,hi=np.percentile(L[m],[30,99.3]);t=np.clip((L-lo)/(hi-lo),0,1)**1.9
        g=np.dstack([15+t*175,16+t*177,18+t*180]);al=np.clip(a[...,3]*1.6,0,255)
        im=Image.fromarray(np.dstack([g,al]).astype('uint8'))
    im.save(M+f'row/{n}.webp',quality=88);print(n,im.size)
