# кадры стенки из Blender → webp для сцены и неподвижный кадр для телефона: wall_web.py DIR
import sys,os
from PIL import Image
D=sys.argv[1];os.makedirs('media/wall',exist_ok=True)
for i in range(40):Image.open(f'{D}/w{i:03d}.png').save(f'media/wall/w{i:02d}.webp',quality=84,method=6)
im=Image.open(f'{D}/w039.png').convert('RGBA');im=im.crop(im.getbbox());print(im.size)
w=530;im=im.resize((w,int(w*im.height/im.width)),Image.LANCZOS);o=Image.new('RGBA',(960,540));o.paste(im,(215,(540-im.height)//2),im);o.save('media/seal/s-wall.webp',quality=88)
