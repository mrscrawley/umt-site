"""Страницы из подвала: suppliers.html, vacancies.html, certificates.html.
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
  open(f'{R}/{f}','w').write(f'''{head}<link rel="stylesheet" href="style.css?v={V}">
<link rel="stylesheet" href="pages.css?v=2">
</head>
<body class="p-page">
{hd}<main id="main">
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
print('ok')
