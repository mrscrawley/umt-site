"""Собирает catalog.html из tools/catalog.json (данные с umt-i.ru) и шапки/подвала index.html."""
import json,re,os,html
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D=json.load(open(R+'/tools/catalog.json'));I=open(R+'/index.html').read()
V=re.search(r'style\.css\?v=(\d+)',I)[1];JV=re.search(r'app\.js\?v=(\d+)',I)[1]
e=lambda s:html.escape(s,quote=True)
def t(ru,en,tag='span',cls=''):
    c=f' class="{cls}"' if cls else ''
    return f'<{tag}{c} data-en="{e(en)}">{ru}</{tag}>'
CATS=[('trays','plug-containers','Лотки под запайку','Sealable trays','Полипропилен (ПП) и барьерный ПП+EVOH+ПП для упаковки в защитной атмосфере.','Polypropylene (PP) and barrier PP+EVOH+PP for modified atmosphere packaging.'),
('lids','fastfood-containers','Контейнеры с крышкой','Containers with lids','Контейнер и крышка идут отдельными артикулами.','The container and the lid are separate articles.'),
('hinged','salat-containers','Контейнеры с совмещённой крышкой','Hinged-lid containers','Крышка и дно - одна деталь.','Lid and base in one piece.'),
('cups','glass','Стаканы ПЭТ «Шейкер»','PET shaker cups','Один диаметр Ø95 мм для всех объёмов, две купольные крышки.','One Ø95 mm diameter for every volume, two dome lids.'),
('jars','gravy-boat','Банки под пресервы и мёд','Jars for preserves and honey','Диаметр 112 мм.','112 mm in diameter.'),
('cutlery','tableware','Столовые приборы','Cutlery','Вилки, ложки и ножи.','Forks, spoons and knives.')]
IMG={'19':'p136','38':'p140','20':'p142','41':'p142h','50':'p150','34':'p185','21':'tray','35':'p187f','22':'p190','23':'p205','25':'p227','40':'p238','27':'p260','28':'p325',
'12':'f108','33':'f179','32':'f111','17':'f136','16':'f142','39':'f260','68':'rks','69':'rk','43':'cup','53':'jar112','62':'crystal','63':'cutlery'}
COL={'прозрачный':('clear','Прозрачный','Clear'),'белый':('white','Белый','White'),'черный':('black','Чёрный','Black')}
def outline(g):
    m=re.match(r'(\d+)×(\d+)',g['rows'][0]['dim']);a,b=map(int,m.groups())
    if a<b:a,b=b,a
    k=200/a;w,h=a*k,b*k;x,y=(280-w)/2,(230-h)/2
    if g['gid']=='73':
        s=f'<path d="M{x} {y+h}L{x+w} {y+h}L{x+w/2} {y}Z" stroke-linejoin="round"/>'
    else:
        s=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22"/><rect x="{x+13}" y="{y+13}" width="{w-26}" height="{h-26}" rx="14"/>'
    return f'<svg viewBox="0 0 280 230" role="img" aria-label="Контур {a}×{b} мм"><g fill="rgba(255,255,255,.4)" stroke="#8b9195" stroke-width="1.5">{s}</g><text x="140" y="{y+h+24}" text-anchor="middle">{a} × {b}</text></svg>'
LB={'art':('Артикул','Article'),'name':('Наименование','Item'),'color':('Цвет','Colour'),'vol':('Объём, мл','Volume, ml'),'dim':('Размер, мм','Size, mm'),'qty':('В упаковке, шт.','Per pack, pcs'),'box':('Упаковка, мм','Pack size, mm')}
LID=t('Крышка','Lid')
def norm(r,sec):
    o=dict(art=e(r['art']),vol=e(r['vol']),dim=e(r['dim']),qty=r['qty'],box=r['box'],name='',color='',extra='')
    for k in('vol','dim'):
        if o[k]=='-':o[k]=''
    a=r['art']
    if sec=='tableware':
        m=re.match(r'(.+?)\s*Цвет: (\S+) (\S+)$',a);n=m[1].strip()
        w=n.split()[0];kind={'Вилка':'fork','Ложка':'spoon','Нож':'knife'}[w];adj='Столов' if 'Столов' in n else 'Чайн'
        ru=n.replace('Столовая','столовая').replace('Столовый','столовый').replace('Чайная','чайная').replace('"Премиум"','«Премиум»').replace('Эконом','«Эконом»')
        en=('Table ' if adj=='Столов' else 'Tea')+kind+(' Premium' if 'Премиум' in n else ' Economy')
        c=COL[m[2].lower().replace('ё','е')];o.update(name=t(ru,en),color=t(c[1],c[2]),art=m[3],dim=o['dim'].replace('мм',''),vol='')
    elif sec=='glass':
        if r['vol'].isdigit():o['name']=t('Стакан','Cup')
        else:
            o['name']=t(r['vol'],'Dome lid with hole' if 'отверст' in r['vol'] else 'Dome lid');o['vol']=''
        o['art']=''
    elif r['vol']=='крышка':o['vol']=LID
    elif a.startswith('Крышка'):
        o['art']=e(a.replace('Крышка ','').replace(' (ПЭТ)',''));o['vol']=t('Крышка, ПЭТ','Lid, PET')
    else:
        o['art']=e(a.replace(' круглый','').replace(' Круглый',''))
        if 'руглый' in a:o['extra']=t('круглый','round')
        if '(' in a:
            b,c=a.split(' (',1);c=c.rstrip(')');o['art']=e(b)
            en={'с карманом':'with pocket','дно с разделением 50/50':'divided base 50/50'}.get(c)
            o['extra']=t(c,en) if en else f'<span>{c}</span>'
    return o
total=0;body=[];nav=[]
for cid,sec,ru,en,dr,de in CATS:
    gs=[g for g in D if g['sec']==sec]
    gs.sort(key=lambda g:int((re.search(r'Серия (\d{3})',g['name']) or [0,'176'])[1]) if sec in('plug-containers','fastfood-containers') else 0)
    n=sum(len(g['rows']) for g in gs);total+=n
    nav.append((cid,*{'hinged':('С совмещённой крышкой','Hinged-lid'),'cups':('Стаканы','Cups'),'jars':('Банки','Jars'),'lids':('С крышкой','With lids'),'cutlery':('Приборы','Cutlery'),'trays':('Лотки под запайку','Sealable trays')}[cid]));out=[]
    for g in gs:
        nm=g['name'];sub=''
        m=re.match(r'(Серия 142 Н) \((.+)\)',nm)
        if m:nm,sub=m.groups()
        nm=nm.replace('Серия "Бутербродник"','Серия «Бутербродник»').replace('Банки 112мм','Банки 112 мм').replace('Столовые приборы Кристалл','«Кристалл»').replace('Столовые приборы Эконом','«Эконом»')
        ne=nm.replace('Серия «Бутербродник»','Sandwich box').replace('Серия','Series').replace('Банки 112 мм','Jars 112 mm').replace('«Кристалл»','Crystal').replace('«Эконом»','Economy')
        if sec=='glass':nm,ne='Стаканы Ø95 мм','Cups Ø95 mm'
        rows=[norm(r,sec) for r in g['rows']]
        cols=[k for k in('name','art','color','vol','dim','qty','box') if any(r[k] for r in rows)]
        th=''.join(t(*LB[k],tag='th') for k in cols)
        tb=''
        for r,src in zip(rows,g['rows']):
            key=e(' '.join([nm,src['art'],src['vol'],src['dim'],ru]).lower())
            td=''
            for k in cols:
                v=r[k] or '<span class="nil">-</span>'
                if k=='art' and r['extra']:v+=f' <small>{r["extra"]}</small>'
                td+=f'<td class="c-{k}"><i data-en="{LB[k][1]}">{LB[k][0]}</i>{v}</td>'
            tb+=f'<tr data-k="{key}">{td}</tr>'
        low=g['note'].lower().replace('ё','е')
        cs=[c for k,c in COL.items() if k[:-2] in low]
        col='<ul class="cols">'+''.join(f'<li><i class="dot dot-{c[0]}"></i>{t(c[1],c[2])}</li>' for c in cs)+'</ul>' if cs else ''
        im=IMG.get(g['gid'])
        pic=f'<img src="media/cat-{im}.webp" width="640" height="640" alt="{e(nm)}" loading="lazy">' if im else outline(g)
        out.append(f'''<article class="ser" id="s{g['gid']}">
  <div class="ser-l"><div class="ser-img">{pic}</div></div>
  <div class="ser-r">
    <header><div><h3 data-en="{e(ne)}">{nm}</h3>{f'<p class="ser-sub">{sub}</p>' if sub else ''}</div>{col}</header>
    <table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table>
    <a class="ask" href="index.html?item={e(ru+', '+nm)}#contacts" data-en="Request a price">Запросить цену</a>
  </div>
</article>''')
    body.append(f'''<section class="cs" id="{cid}" data-cat="{cid}">
<div class="cs-head"><h2 data-en="{e(en)}">{ru}</h2><p data-en="{e(de)}">{dr}</p></div>
{chr(10).join(out)}
</section>''')
# материалы: на старом сайте таблиц нет, только описание
MAT=[('film','film','Плёнка для запайки','Sealing film','Стандартные ширины на складе. Состав подбирается под материал лотка.','Standard widths in stock. The structure is matched to the tray material.',
 [('Пил-эффект: легко снимается, без следов','Peel effect: opens easily, leaves no marks'),('Антифог: не запотевает','Antifog: stays clear when chilled'),('С печатью','With print'),('С перфорацией для овощей и фруктов','Perforated for fruit and vegetables'),('Для пастеризации и стерилизации','For pasteurisation and sterilisation')]),
('pads','pads','Влаговпитывающие салфетки','Absorbent pads','Удерживают влагу от мяса, рыбы, овощей и ягод.','Hold moisture from meat, fish, vegetables and berries.',
 [('Слой с полиэтиленом или синтетический','Polyethylene or synthetic layer'),('Цветные по желанию','Coloured on request'),('Впайка салфетки в лоток','Pads can be sealed into the tray'),('Не расслаиваются во влажном состоянии','Do not delaminate when wet')])]
nav.append(('materials','Плёнка и салфетки','Film and pads'))
mc=''
for i,im,r,n,d,dn,li in MAT:
    k=e((r+' '+d+' '+' '.join(x[0] for x in li)).lower())
    mc+=f'''<article class="mat" id="{i}" data-k="{k}"><div class="mat-img"><img src="media/cat-{im}.webp" width="640" height="640" alt="" loading="lazy"></div><div><h3 data-en="{n}">{r}</h3><p data-en="{dn}">{d}</p><ul>{''.join(t(a,b,'li') for a,b in li)}</ul><a class="ask" href="index.html?item={e(r)}#contacts" data-en="Request a price">Запросить цену</a></div></article>'''
body.append(f'<section class="cs" id="materials" data-cat="materials"><div class="cs-head"><h2 data-en="Film and pads">Плёнка и салфетки</h2></div><div class="mats">{mc}</div></section>')
EQ=[('173','Everlong FS 106','Ручной, с обрезкой плёнки по контуру','Manual, trims film along the tray edge','до 240 × 165 мм','up to 240 × 165 mm','Тайвань','Taiwan'),
('256','CAS CTP-320','Ручной, без обрезки по контуру','Manual, without contour trimming','187 × 137 мм','187 × 137 mm','Корея','Korea'),
('257','Everlong FS-1091, FS-1092','Полуавтомат с обрезкой по контуру','Semi-automatic with contour trimming','Любой','Any','Тайвань','Taiwan'),
('258','Everlong FS-1091N, FS-1092N','Полуавтомат с впрыском газа','Semi-automatic with gas injection','Любой','Any','Тайвань','Taiwan'),
('259','Everlong FS-1070','Полуавтомат, вакуум-газ','Semi-automatic, vacuum and gas','до 320 × 265 × 100 мм','up to 320 × 265 × 100 mm','Тайвань','Taiwan'),
('260','Traseal RS Mini','Полуавтомат с поворотным столом','Semi-automatic with a rotary table','до 240 × 190 × 100 мм','up to 240 × 190 × 100 mm','Корея','Korea'),
('261','Utien FSC','Автоматическая линия','Automatic line','187 × 137 мм','187 × 137 mm','Китай','China')]
total+=len(EQ);nav.append(('equipment','Оборудование','Equipment'));q=''
for i,m,r,n,s,sn,c,cn in EQ:
    k=e(f'{m} {r} {s} {c} оборудование запайщик'.lower())
    q+=f'''<article class="eq" data-k="{k}"><div class="eq-img"><img src="media/eq-{i}.webp" width="640" height="640" alt="{m}" loading="lazy"></div><h3>{m}</h3><p data-en="{n}">{r}</p><dl><div><dt data-en="Tray size">Размер лотка</dt><dd data-en="{sn}">{s}</dd></div><div><dt data-en="Made in">Страна</dt><dd data-en="{cn}">{c}</dd></div></dl></article>'''
body.append(f'<section class="cs" id="equipment" data-cat="equipment"><div class="cs-head"><h2 data-en="Sealing equipment">Оборудование для запайки</h2><p data-en="From manual sealers to an automatic line.">От ручных аппаратов до автоматической линии.</p></div><div class="eqs">{q}</div></section>')
fix=lambda s:re.sub(r'href="#(?!main)','href="index.html#',s).replace('index.html#catalog"','catalog.html"')
hd=fix(I[I.index('<a class="skip"'):I.index('<main')]);ft=fix(I[I.index('<footer'):I.index('</footer>')+9])
hd=hd.replace('<a href="catalog.html"','<a href="catalog.html" aria-current="page"')
pl='<button type="button" data-cat="" aria-pressed="true" data-en="All">Все</button>'+''.join(f'<button type="button" data-cat="{a}" aria-pressed="false" data-en="{c}">{b}</button>' for a,b,c in nav)
head=I[:I.index('<link rel="preload"')]
head=re.sub(r'<title>.*?</title>','<title>Каталог - ЮМТ-Индастри</title>',head);head=re.sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="Каталог упаковки ЮМТ-Индастри: {total} позиций с размерами, объёмами и количеством в упаковке.">',head)
open(R+'/catalog.html','w').write(f'''{head}<link rel="stylesheet" href="style.css?v={V}">
<link rel="stylesheet" href="catalog.css?v={V}">
</head>
<body class="p-cat">
{hd}<main id="main">
<div class="ch" id="top">
  <h1 class="h-l" data-en="Catalogue">Каталог</h1>
  <p class="lead" data-en="{total} items with sizes, volumes and pack quantities.">{total} позиции с размерами, объёмами и количеством в упаковке.</p>
</div>
<div class="bar">
  <label class="find"><span class="vh" data-en="Search the catalogue">Поиск по каталогу</span><svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><circle cx="9" cy="9" r="6" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M13.5 13.5 18 18" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg><input id="q" type="search" autocomplete="off" placeholder="Артикул или размер" data-ph="Article or size"></label>
  <div class="pills" role="group" aria-label="Разделы каталога">{pl}</div>
</div>
<p class="count" aria-live="polite" id="count" hidden></p>
{chr(10).join(body)}
<div class="none" id="none" hidden><p data-en="Nothing found. Try another size or article.">Ничего не нашлось. Попробуйте другой размер или артикул.</p><button type="button" class="btn btn-glass" id="reset" data-en="Show everything">Показать всё</button></div>
</main>
{ft}
<script src="app.js?v={JV}"></script>
<script src="catalog.js?v={V}"></script>
</body>
</html>
''')
n=len(re.findall(r'<tr data-k',open(R+'/catalog.html').read()));src=sum(len(g['rows']) for g in D);assert n==src==155,(n,src);print('rows',n,'total',total,len(nav))
