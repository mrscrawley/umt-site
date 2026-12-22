# кадры сцены: фон → прозрачность, без рамок
import sys,glob,os
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from concurrent.futures import ProcessPoolExecutor
D='/private/tmp/claude-501/s/324993967664/scratchpad/fr/';O=os.path.expanduser('~/Claude/umt-site/media/seal/')
def one(j):
    src,dst=j
    im=Image.open(src).convert('RGB');W,H=im.size
    b=os.path.basename(src);n=int(b[1:4])
    if b[0]=='a' and n>50:im=Image.blend(im,Image.open(D+'b001.png').convert('RGB'),(n-50)/10)  # мягкий стык роликов
    a=np.asarray(im).astype(np.float32)
    # фон: плоскость по углам и краям кадра (верх может быть занят продуктом)
    ys,xs=np.mgrid[0:H,0:W];m=np.zeros((H,W),bool);m[:, :int(W*.1)]=m[:, int(W*.9):]=True;m[int(H*.94):]=True
    A=np.stack([xs[m]/W,ys[m]/H,np.ones(m.sum())],1);bg=np.empty_like(a)
    for c in range(3):
        k=np.linalg.lstsq(A[::17],a[...,c][m][::17],rcond=None)[0];bg[...,c]=k[0]*xs/W+k[1]*ys/H+k[2]
    d=np.abs(a-bg).max(2)
    solid=Image.fromarray(((d>16)*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    f=Image.new('L',(W+2,H+2),0);f.paste(solid,(1,1));ImageDraw.floodfill(f,(0,0),128)
    out=np.asarray(f)[1:-1,1:-1]==128
    inner=np.asarray(Image.fromarray(((~out)*255).astype(np.uint8)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)/255
    soft=np.clip((d-5)/26,0,1)
    if b[0]=='b' and n<60:  # плёнка вне лотка остаётся прозрачной
        inner=np.minimum(inner,np.asarray(Image.open(D+'tray.png')).astype(np.float32)/255)
    if b=='b060.png':Image.fromarray((inner*255).astype(np.uint8)).save(D+'tray.png')
    al=np.maximum(inner,soft)
    rgb=np.clip((a-bg*(1-al[...,None]))/np.maximum(al[...,None],.04),0,255)
    r=Image.fromarray(np.dstack([rgb,al*255]).astype(np.uint8),'RGBA').resize((1280,720),Image.LANCZOS)
    r.save(dst,quality=80,alpha_quality=90,method=5)
if __name__=='__main__':
    j=[(D+f'{c}{i+1:03d}.png',O+f'f{n*60+i+1:03d}.webp') for n,c in enumerate('ab') for i in range(60)]
    if len(sys.argv)>1:j=[j[int(x)-1] for x in sys.argv[1:]]
    one(j[-1])
    with ProcessPoolExecutor(6) as p:list(p.map(one,j))
