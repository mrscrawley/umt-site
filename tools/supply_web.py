"""python3 tools/supply_web.py ПАПКА_С_PNG - обрезать по предмету и сохранить в media/sup"""
import sys,os
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/media/sup';os.makedirs(R,exist_ok=True)
for n in 'pp film dye pack pads labels lam svcpad svclab'.split():
  f=f'{sys.argv[1]}/{n}.png'
  if not os.path.exists(f):print('нет',n);continue
  m=Image.open(f).convert('RGBA');m=m.crop(m.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox());k=min(1160/m.width,860/m.height);m=m.resize((round(m.width*k),round(m.height*k)),Image.LANCZOS)
  o=Image.new('RGBA',(1200,900));o.paste(m,((1200-m.width)//2,(900-m.height)//2));o.save(f'{R}/{n}.webp',quality=84,alpha_quality=90,method=6);print(n,os.path.getsize(f'{R}/{n}.webp'))
