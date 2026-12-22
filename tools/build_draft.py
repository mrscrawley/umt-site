# пробная страница draft.html: главная + этап «Барьер» + ряд размеров
import json,re
from PIL import Image
h=open('index.html').read()
def r(o,n):
    global h
    assert h.count(o)==1,(h.count(o),o[:80]);h=h.replace(o,n)
r('<section class="seal" id="seal"','<section class="seal" id="seal" data-layers')
i=h.index('<div class="seal-step"><h2')
h=h[:i]+'<div class="seal-step"><h2 class="h-l" data-en="Barrier">Барьер</h2><p class="lead" data-en="For longer shelf life the wall is made of three layers. The thin film inside, EVOH, holds back oxygen.">Для долгого хранения стенку делают из трёх слоёв. Тонкая плёнка внутри, EVOH, задерживает кислород.</p></div>\n      '+h[i:]
r('<button type="button" data-en="Filling">','<button type="button" data-en="Barrier">Барьер</button><button type="button" data-en="Filling">')
r('<div class="seal-text">','''<ul class="seal-tags">
      <li style="top:29%;--w:8"><b data-en="Polypropylene">Полипропилен</b><span data-en="keeps the shape">держит форму</span></li>
      <li style="top:41%;--w:2.6"><b>EVOH</b><span data-en="holds back oxygen">задерживает кислород</span></li>
      <li style="top:60%;--w:1"><b data-en="Polypropylene">Полипропилен</b><span data-en="faces the product">обращён к продукту</span></li>
    </ul>
    <div class="seal-text">''')
D={g['gid']:g for g in json.load(open('tools/catalog.json'))}
li=[]
for gid,img in [('19','p136'),('38','p140'),('20','p142'),('41','p142h'),('50','p150'),('34','p185'),('21','tray'),('35','p187f'),('22','p190'),('23','p205'),('25','p227'),('27','p260'),('28','p325')]:
    g=D[gid];d=g['rows'][0]['dim'].split('×');n=re.sub(r'\s*\(.*','',g['name']).replace('Серия ','')
    v=sorted({int(x['vol']) for x in g['rows'] if x['vol'].isdigit()});v=str(v[0]) if len(v)==1 else f'{v[0]}-{v[-1]}'
    dim='Ø '+d[0] if len([x for x in d if x])==1 else f'{d[0]} × {d[1]}';w,q=Image.open(f'media/row/{img}.webp').size
    li.append(f'<li style="--w:{d[0]}" data-n="{n}" data-d="{dim}" data-v="{v}"><img src="media/row/{img}.webp" width="{w}" height="{q}" alt="Серия {n}, {dim} мм"></li>')
sec='''<section class="row" id="row">
  <div class="row-pin">
    <div class="sec-head"><p class="eyebrow" data-en="Sizes to scale">Размеры в одном масштабе</p><h2 class="h-l" data-en="From 136 to 325 mm">От 136 до 325 мм</h2></div>
    <div class="row-view"><ul class="row-line">'''+''.join(li)+'''</ul><div class="row-rule" aria-hidden="true"></div></div>
    <div class="row-info"><div><b></b><span data-en="series">серия</span></div><div><b></b><span data-en="size, mm">размер, мм</span></div><div><b></b><span data-en="volume, ml">объём, мл</span></div></div>
  </div>
</section>

'''
r('<section class="catalog" id="catalog">',sec+'<section class="catalog" id="catalog">')
open('draft.html','w').write(h);print('draft',len(li))
