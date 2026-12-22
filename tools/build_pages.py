"""Страницы из подвала: company.html, services.html, suppliers.html, vacancies.html, certificates.html.
Русские тексты берутся дословно из сохранённых страниц старого сайта (tools/old), шапка и подвал - из index.html."""
import re,os,html
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));I=open(R+'/index.html').read()
V=re.search(r'style\.css\?v=(\d+)',I)[1];JV=re.search(r'app\.js\?v=(\d+)',I)[1]
VEN=''.join(f'<script src="vendor/{x}.min.js"></script>\n' for x in('gsap','ScrollTrigger','lenis'))
fix=lambda s:re.sub(r'href="#(?!main)','href="index.html#',s)
hd=fix(I[I.index('<a class="skip"'):I.index('<main')]);ft=fix(I[I.index('<footer'):I.index('</footer>')+9])
e=lambda s:html.escape(s,quote=True)
def old(p):
  h=open(f'{R}/tools/old/{p}.txt').read();h=h[h.index('<hr'):h.index('<!-- end content -->')]
  mails=iter({'post':['info@umt-i.ru'],'vacancy':['postmaster@umt-i.ru']}.get(p,[]))
  h=re.sub(r'<script.*?</script>',lambda m:'@@'+next(mails)+'@@',h,flags=re.S)
  return re.sub(r'</?span[^>]*>','',h).replace('&nbsp;','\u00a0')
def clean(s):
  s=html.unescape(re.sub(r'<[^>]+>','',s));s=re.sub(r'[ \t\r\n]+',' ',s).strip();s=re.sub(r' (?=\()|(?<=ООО) +',' ',s)
  return re.sub(r'@@(.+?)@@',r'<a href="mailto:\1">\1</a>',html.escape(s,quote=False))
def page(f,ru,en,desc,body):
  head=I[:I.index('<link rel="preload"')];head=re.sub(r'<title>.*?</title>',f'<title>{ru} - ЮМТ-Индастри</title>',head);head=re.sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{desc}">',head)
  foot=ft.replace(f'<a href="{f}"',f'<a href="{f}" aria-current="page"');assert foot!=ft,f
  top=hd.replace(f'<a href="{f}"',f'<a href="{f}" aria-current="page"')
  open(f'{R}/{f}','w').write(f'''{head}<link rel="stylesheet" href="style.css?v={V}">
<link rel="stylesheet" href="pages.css?v=4">
</head>
<body class="p-page">
{top}<main id="main">
<h1 class="h-l pg-h" id="top" data-en="{en}">{ru}</h1>
{body}
<div class="pg-cta"><h2 data-en="Ask us about packaging solutions">Обращайтесь за упаковочными решениями!</h2><a class="btn btn-dark" href="index.html#contacts" data-en="Leave a request">Оставить заявку</a></div>
</main>
{foot}
{VEN}<script src="app.js?v={JV}"></script>
</body>
</html>
''')
ps=lambda h:[clean(x) for x in re.findall(r'<p[^>]*>(.*?)</p>',h,re.S)]
P=lambda ru,en,c='':f'<p{c} data-en="{e(en)}">{ru}</p>'
M=lambda a:f'<a href="mailto:{a}">{a}</a>'
# поставщикам
h=old('post');a=ps(h);l=[clean(x) for x in re.findall(r'<li>(.*?)</li>',h,re.S)]
LE=['Polypropylene;','Multilayer laminated films for sealing PP trays;','Colourants and additives for polypropylene;','Packing materials: cardboard boxes, adhesive tape, stretch film; PE liners;','Absorbent pads;','Labels;','Films for laminating PP sheet.']
assert len(a)==3 and len(l)==7
IM=['pp','film','dye','pack','pads','labels','lam'];strip=lambda x:x.rstrip(';.')
def band(img,alt,inner):return f'<section class="band pg-band"><div class="band-pic"><img class="band-img" src="media/{img}.webp" width="2688" height="1152" alt="{alt}" loading="lazy"></div><div class="band-text">{inner}</div></section>'
big=lambda a:f'<a class="pg-mail" href="mailto:{a}">{a}</a>'
tail=re.sub(r' *<a href="mailto.*','',a[2])
page('suppliers.html','Поставщикам','For suppliers','ЮМТ-Индастри: какие материалы покупаем и куда направлять предложения.',
 '<div class="pg-in">'+P(a[0],'Our relations with suppliers rest on business ethics and contractual obligations. Successful cooperation depends directly on the partner’s ability to strictly meet our requirements for product quality and reliable delivery.',' class="lead"')+'</div>'
 +'<section class="pg-sup"><div class="sec-head"><h2 class="pg-say" data-en="We are interested in contacts with manufacturers and suppliers of the following goods:">'+a[1]+'</h2></div><ul class="sup">'
 +''.join(f'<li><span class="sup-img"><img src="media/sup/{k}.webp" width="1200" height="900" alt="" loading="lazy"></span><b data-en="{e(strip(n))}">{strip(r)}</b></li>' for r,n,k in zip(l,LE,IM))+'</ul></section>'
 +band('macro-ribs','Чёрный, белый и прозрачный лотки, крупный план',P(tail,'We welcome new offers. Please send them to',' class="lead"')+big('info@umt-i.ru')))
# вакансии
h=old('vacancy');b=[[clean(y) for y in re.split(r'<br ?/?>',x)] for x in re.findall(r'<p[^>]*>(.*?)</p>',h,re.S)];b=[x for x in b if ''.join(x).strip('\u00a0 ')]
assert [len(x) for x in b]==[1,6,4],[len(x) for x in b]
E1=['We are glad you are interested in working for our company.','All this time we have been growing dynamically and setting ambitious goals. New projects appear, new people join, new ideas are born.','We have created decent working conditions for our staff and a positive atmosphere in which everyone can reach career and professional heights.',
'We want to strengthen our team with both professionals and promising young specialists. Send us your CV and we will gladly offer interesting work in different departments and share our many years of experience.','Please see the current list of vacancies. To take part in the selection, send your CV by e-mail '+M('postmaster@umt-i.ru'),
'If there is no vacancy matching your qualifications right now, send us your CV and we will add you to the database of potential employees of UMT-Industry LLC.']
E2=['Sales manager: salary based on interview + % of sales','Employment: Full time','Conditions: Benefits package, sick leave, mobile phone, travel expenses paid','Duties: Active client search, contracts, growing sales volume, extending the range, negotiations, commercial offers, receivables control, market and competitor analysis, work in 1C.']
def row(r,n):
  k,v=r.split(':',1);kn,vn=n.split(':',1);return f'<div><dt data-en="{e(kn)}:">{k}:</dt><dd data-en="{e(vn.strip())}">{v.strip()}</dd></div>'
h2=clean(re.search(r'<h2>(.*?)</h2>',h,re.S)[1]);t=b[1]
page('vacancies.html','Вакансии','Vacancies','Вакансии ЮМТ-Индастри и адрес для резюме.',
 '<div class="pg-in">'+P(b[0][0],'Dear applicants!',' class="lead"')+'</div><section class="pg-sup"><div class="sec-head"><h2 class="pg-say" data-en="'+e(E1[0])+'">'+t[0]+'</h2></div>'
 +'<div class="pg-cols">'+''.join(P(t[i],E1[i]) for i in(1,2,3))+'</div></section>'
 +f'<section class="pg-sup"><div class="sec-head"><h2 class="h-l" data-en="Our vacancies:">{h2}</h2>'+P(t[4],E1[4],' class="lead"')+f'</div><div class="job"><h3 data-en="{e(E2[0])}">{b[2][0]}</h3><dl>'+''.join(row(r,n) for r,n in zip(b[2][1:],E2[1:]))+'</dl></div></section>'
 +band('macro-film','Филе лосося в чёрном лотке под запаянной плёнкой, крупный план',P(t[5],E1[5])+big('postmaster@umt-i.ru')))
# сертификаты (на старом сайте у письма ВНИМИ стоит чужой файл doc_1.pdf, само письмо - doc_5.pdf)
h=old('docs');c=re.findall(r'<strong>(.*?)</strong>.*?information_items_(\d+)\.\w+" class.*?href="/files/([^"]+)" target="_blank">(.*?)</a>',h,re.S);assert len(c)==10,len(c)
CE=['Customs Union declaration of conformity for containers','Customs Union declaration of conformity for lids','State registration certificate for polypropylene containers','State registration certificate for barrier containers','Letter from VNIMI','Specifications for polypropylene lids','Special assessment of working conditions','Specifications for polypropylene containers','Quality management system certificate','Halal certificate']
q=''
for (n,i,f,d),en in zip(c,CE):
  f='docs/'+os.path.basename(f).replace('doc_1.pdf','doc_5.pdf');assert os.path.exists(R+'/'+f);n=clean(n)
  q+=f'<li><a href="{f}" target="_blank" rel="noopener"><span class="doc-img"><img src="media/docs/d-{i}.webp" width="480" height="679" alt="" loading="lazy"></span><b data-en="{en}">{n}</b><span class="doc-dl" data-en="Download / print">{clean(d)}</span></a></li>'
page('certificates.html','Сертификаты','Certificates','Сертификаты, декларации и технические условия на упаковку ЮМТ-Индастри.',f'<ul class="docs">{q}</ul>')
# о компании
h=old('company');sp=lambda x:re.split(r'(?<=\.) (?=[А-Я])',x);a=ps(h);A=sp(a[0].replace('2008 году','2008\u00a0году'));B=sp(a[1]);C=sp(a[2])
assert (len(a),len(A),len(B),len(C))==(14,6,5,3),(len(a),len(A),len(B),len(C))
S=lambda ru,en:f'<span data-en="{e(en)}">{ru}</span>'
AE=['Since its foundation in 2008, UMT-Industry has been and remains a company focused on making only high-quality, modern plastic food packaging.','The company specialises in packaging solutions for food products.',
'We make various types of sealable trays and containers with lids, and offer our customers a wide choice of related consumables (absorbent pads, sealing films) and services (pad insertion, labelling).',
'We also sell equipment for launching pilot projects or processing small volumes (manual and semi-automatic sealers).',
'For customers who need automatic sealing lines we provide technical support and help choose equipment with the right output made by our partners.',
'We give customers full advice on finding the best packaging solutions and also create custom packaging solutions.']
BE=['The main purpose of our packaging is the safety, preservation and attractive look of food products.','The range of packaging made by the company is constantly expanding.','Investment in new products and in expanding production is one of our priorities.',
'The plant has new first-class imported equipment with a high level of automation, which ensures product quality and high output.','Production and office staff pass certification every year and raise their professional level at specialised training.']
CE2=['The key goal of the company is to maintain a high level of quality at every stage of the product life cycle and to steadily increase customer satisfaction.','The company runs a Quality Management System (QMS) to the international standard ISO 9001:2015, which keeps every process of the product life cycle under control, from incoming inspection of purchased materials to after-sales service.','The main goal of the company is achieved through:']
DE=['a quality management system based on quality management principles and on quality control and management tools, and including advanced methods in quality management;','continuous improvement of all production processes;','constant growth of staff knowledge in quality;','systematic analysis of the root causes of nonconformities to prevent them from recurring.']
FE='The key goal is achieved by involving all employees of the company in continuous quality improvement.'
KE=[('For customers',['reliability','modern packaging','best quality','product safety']),('For suppliers',['long-term cooperation','meeting obligations','loyalty']),('For employees',['interesting work','material and moral satisfaction','confidence in the future','social security']),('For society',['tax contributions to the budget','new jobs','social responsibility'])]
ul=re.findall(r'<ul>(.*?)</ul>',h,re.S);li=[[clean(x) for x in re.findall(r'<li>(.*?)</li>',u,re.S)] for u in ul];assert [len(x) for x in li]==[4,3,4,3,6]
im=lambda *n:'<span class="co-img">'+''.join(f'<img src="media/{x}.webp" alt="" loading="lazy">' for x in n)+'</span>'
co=''.join(f'<li>{g}{P(r,n)}</li>' for g,r,n in zip([im('m-meat-front','m-fish-front'),im('cat-sealer'),im('eq-261'),im('m-berry-grey','m-salad-grey')],A[2:],AE[2:]))
nd=''
for x in re.findall(r'<li>(<a.*?</a>)</li>',ul[4],re.S):
  f='docs/'+os.path.basename(re.search(r'href="([^"]+)"',x)[1]);assert os.path.exists(R+'/'+f),f;t=clean(x);y=t[-4:]
  n=('Summary of the special assessment of working conditions ' if 'svodnaya' in f else 'List of recommended measures to improve working conditions ')+y
  nd+=f'<li><a href="{f}" target="_blank" rel="noopener"><span data-en="{n}">{t}</span><i>PDF</i></a></li>'
page('company.html','О компании','Company','ЮМТ-Индастри: пластиковая пищевая упаковка с 2008 года, производство, качество и ценности компании.',
 f'<section class="pg-first"><div class="sec-head"><h2 class="pg-say pg-wide" data-en="{e(AE[0])}">{A[0]}</h2>'+P(A[1],AE[1],' class="lead"')+f'</div><ul class="co">{co}</ul></section>'
 +band('macro-film','Филе лосося в чёрном лотке под запаянной плёнкой, крупный план',f'<h2 class="co-say" data-en="{e(BE[0])}">{B[0]}</h2>')
 +'<section class="pg-sup"><div class="pg-cols"><p>'+S(B[1],BE[1])+' '+S(B[2],BE[2])+'</p>'+P(B[3],BE[3])+P(B[4],BE[4])+'</div></section>'
 +f'<section class="pg-sup"><div class="sec-head"><h2 class="pg-say pg-wide" data-en="{e(CE2[0])}">{C[0]}</h2>'+P(C[1],CE2[1],' class="lead"')+'</div><div class="job co-q"><h3 data-en="'+e(CE2[2])+'">'+C[2]+'</h3><ul>'
 +''.join(f'<li data-en="{e(n)}">{r.lstrip("-")}</li>' for r,n in zip(a[3:7],DE))+'</ul></div>'+P(a[7],FE,' class="lead co-end"')+'</section>'
 +f'<section class="pg-sup"><div class="sec-head"><h2 class="h-l" data-en="Our values:">{a[8]}</h2></div><div class="vals">'
 +''.join(f'<div><h3 data-en="{k[0]}">{t}</h3><ul>'+''.join(f'<li data-en="{n}">{r}</li>' for r,n in zip(l,k[1]))+'</ul></div>' for t,l,k in zip(a[9:13],li,KE))+'</div></section>'
 +f'<section class="pg-sup"><div class="sec-head"><h2 class="pg-say" data-en="Regulatory documents">{a[13]}</h2></div><ul class="nd">{nd}</ul></section>')
# услуги: на старом сайте отдельной страницы нет, фразы собраны из /assortment/salfetki, /assortment/packing-solutions, /sale-rent, /company
nb=lambda x:re.sub(r'(?<![А-Яа-яёЁ])([А-Яа-яёЁ]{1,2}|для|под|или|его|при) (?=\S)','\\1\u00a0',x)
def T(ru,en,t='p',c=''):
  ru=nb(ru).replace(' шт','\u00a0шт');return f'<{t}{c} data-en="{e(en)}">{ru}</{t}>'
UL=lambda x:'<ul>'+''.join(T(r,n,'li') for r,n in x)+'</ul>'
def sv(i,img,alt,inner):return f'<section class="sv" id="{i}"><div class="sv-pic"><img src="media/sup/{img}.webp" width="1200" height="900" alt="{alt}" loading="lazy"></div><div class="sv-text">{inner}</div></section>'
G=[('Полностью готовый к работе продукт','A product fully ready for work'),('Уменьшение ручного труда на производстве по вкладыванию салфетки в лоток','Less manual work placing pads into trays'),('Увеличение производительности труда','Higher labour productivity'),('Экономия площади для хранения салфеток','Less storage space for pads'),('Экономия расходов на логистику','Lower logistics costs'),
('Презентабельный вид упаковки, положение вкладыша в контейнере строго зафиксировано, не меняет положение при транспортировке','Presentable packaging: the pad is firmly fixed in the container and does not move in transit'),('Ваша упаковка всегда будет выгодно выделяться на прилавках розничных сетей, а салфетка всегда будет находиться между лотком и продуктом','Your packaging always stands out on retail shelves, and the pad always stays between the tray and the product')]
ST=[('cat-tray-black','Лоток','Tray','Реализация проекта по запайке Вашего продукта всегда начинается с выбора основного расходного материала, а именно – контейнера под запайку.','A sealing project for your product always starts with choosing the main consumable: the sealable container.'),
('eq-260','Оборудование','Equipment','Исходя из Ваших предпочтений по лотку уже подбирается оборудование, которое способно упаковывать нужное количество контейнеров.','Based on the tray you prefer, we select equipment able to pack the number of containers you need.'),
('sup/film','Плёнка','Film','Следующим шагом является подбор верхней, укрывной пленки и разработка ее дизайна.','The next step is selecting the top covering film and developing its design.')]
IN=[('Полуавтоматический запайщик лотков Тайваньского производства с производительностью (в зависимости от размера контейнера) от 10 до 20 лотков в минуту','Semi-automatic tray sealer made in Taiwan, 10 to 20 trays per minute depending on container size'),('Матрица для запайки под контейнеры на выбор: 142*92, 136*136, 205*160, 325*265 – гастроемкость'.replace('*','×'),'Sealing die for a container of your choice: 142×92, 136×136, 205×160, 325×265 (gastronorm)'),('Датчик фотометки. Позволяет запаивать контейнеры пленкой с полноцветной печатью','Photo-mark sensor: seals containers with full-colour printed film'),('Датчик присутствия лотка в матрице. Позволяет работать в автоматическом режиме, не нажимая на кнопку старт, для старта цикла','Tray sensor in the die: automatic operation without pressing the start button'),('Лотки под запайку от 140 до 780 шт в зависимости от выбранного Вами размера','140 to 780 sealable trays, depending on the size you choose'),('Пленка для запайки лотков (1 ролик)','Tray sealing film (1 roll)')]
AD=[('Функция газозамещения. Замещение среды внутри контейнера на инертный газ с целью увеличения срока годности','Gas flushing: inert gas replaces the air in the container to extend shelf life'),('Доставка до дверей','Door-to-door delivery'),('Запуск оборудования на вашем производстве','Equipment start-up at your site'),('Сменная матрица для запайки контейнера с другим периметром','Interchangeable die for a container with a different perimeter'),('Датировщик. Позволяет ставить дату производства в автоматическом режиме','Date coder: applies the production date automatically'),('Компрессор','Compressor'),('Инертный газ','Inert gas')]
EQ=[('cat-sealer','Ручные запайщики','Manual sealers','С вырубкой пленки по контуру лотка – позволяет быстро произвести запайку и получить упаковку товарного вида.','With film cutting along the tray edge: quick sealing and retail-ready packaging.'),
('eq-259','Полуавтоматические запайщики','Semi-automatic sealers','Отличаются простотой и удобством, предназначены для герметичной упаковки любых видов продукции с обрезкой пленки по контуру лотка.','Simple and convenient, for airtight packing of any product with film cut along the tray edge.'),
('eq-261','Конвейерная линия','Conveyor line','Позволяет существенно увеличить производительность по запаиванию лотков по сравнению с полуавтоматическими запайщиками.','Greatly increases tray sealing output compared with semi-automatic sealers.')]
tri=lambda X:'<ul class="co tri">'+''.join(f'<li>{im(i)}{T(r,n,"h3")}{T(p,pe)}</li>' for i,r,n,p,pe in X)+'</ul>'
page('services.html','Услуги','Services','Услуги ЮМТ-Индастри: впайка салфеток, наклейка этикеток, подбор упаковочных решений и оборудование для запайки.',
 '<div class="pg-in">'+T('Больше, чем упаковка','More than packaging','p',' class="lead"')+'</div>'
 +sv('pads','svcpad','Чёрный лоток с впаянной влаговпитывающей салфеткой',T('Впайка салфеток','Pad sealing','h2',' class="h-l"')+T('За счет использования контейнеров с заранее впаянной салфеткой Вы получаете массу преимуществ:','Containers with a pre-sealed pad give you many advantages:','p',' class="lead"')+UL(G))
 +sv('labels','svclab','Рулон этикеток и чёрный лоток под плёнкой с наклеенной этикеткой',T('Наклейка этикеток','Labelling','h2',' class="h-l"')+T('Сами наклеим ваши этикетки на тару перед отгрузкой.','We apply your labels at our site before shipping.','p',' class="lead"'))
 +'<section class="pg-sup" id="solutions"><div class="sec-head">'+T('Подбор решения','Finding the solution','h2',' class="h-l"')+'</div>'+tri(ST)+'</section>'
 +band('macro-ribs','Чёрный, белый и прозрачный лотки, крупный план',T('Мы оказываем всесторонние консультации клиентам по поиску лучших упаковочных решений, а также создаем индивидуальные решения в упаковке.','We give customers full advice on finding the best packaging solutions and also create custom packaging solutions.','h2',' class="co-say"'))
 +'<section class="pg-sup" id="equipment"><div class="sec-head">'+T('Оборудование для запайки','Sealing equipment','h2',' class="h-l"')+T('Клиентам, которым необходимо подобрать автоматические линии для запайки, мы окажем техническую поддержку и поможем выбрать оптимальное по производительности оборудование производства наших партнеров.','For customers who need automatic sealing lines we provide technical support and help choose equipment with the right output made by our partners.','p',' class="lead"')+'</div>'+tri(EQ)
 +'<p class="cat-all"><a class="btn btn-dark" href="catalog.html#equipment" data-en="Models in the catalogue">Модели в каталоге</a></p></section>'
 +'<section class="pg-sup" id="startup"><div class="sec-head">'+T('Запуск пилотного проекта','Launching a pilot project','h2',' class="h-l"')+T('Промышленное оборудование, которое используется для запуска пилотных проектов или когда количество запаянных лотков в месяц не превышает 100 000 лотков. Прекрасно подходит для упаковки салатов и готовых обедов.','Industrial equipment for launching pilot projects or for volumes up to 100,000 sealed trays a month. Ideal for packing salads and ready meals.','p',' class="lead"')
 +'</div><div class="job pair"><div>'+T('Включает:','Includes:','h3')+UL(IN)+'</div><div>'+T('Дополнительно:','Optional extras:','h3')+UL(AD)+'</div></div></section>')
print('ok')
