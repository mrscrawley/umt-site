"""Карта в стиле сайта: python3 tools/map.py osm.json Manrope.ttf media/map
osm.json - выгрузка Overpass (out geom) по рамке 55.765,36.94,55.945,37.47: дороги до tertiary, ж/д, лес, вода, жильё."""
import json,math,sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
P=(55.861907,37.183732);d=json.load(open(sys.argv[1]))['elements']
F=TTFont(sys.argv[2])
if 'fvar' in F:F=instantiateVariableFont(F,{'wght':600})
KX=111320*math.cos(math.radians(P[0]));KY=111320
TOWNS={'Нахабино':1,'Дедовск':1,'Красногорск':1,'Митино':0,'Снегири':0,'Опалиха':0}
def text(s,x,y,size,col='#5c6164',rot=0,halo='#eeefef',sp=0):
  gs=F.getGlyphSet();cm=F.getBestCmap();u=F['head'].unitsPerEm;p=[];adv=0
  for c in s:
    g=cm.get(ord(c))
    if not g:adv+=u*.3;continue
    pen=SVGPathPen(gs,lambda v:str(round(v)));gs[g].draw(pen);p.append(f'<path transform="translate({adv:.0f} 0)" d="{pen.getCommands()}"/>');adv+=gs[g].width+sp*u
  k=size/u
  return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({k:.5f} {-k:.5f}) translate({-adv/2:.0f} {-u*.35:.0f})" fill="{col}" stroke="{halo}" stroke-width="{4.5/k:.0f}" paint-order="stroke" stroke-linejoin="round">'+''.join(p)+'</g>'
def make(W,H,px,py,mpp,out,sz,rw,skip,roads,moscow):
  xy=lambda p:((p['lon']-P[1])*KX/mpp+px,(P[0]-p['lat'])*KY/mpp+py)
  L={}
  def add(k,g,close,tol):
    pts=[xy(p) for p in g if p]
    if len(pts)<2:return
    xs=[p[0] for p in pts];ys=[p[1] for p in pts]
    if max(xs)<-20 or min(xs)>W+20 or max(ys)<-20 or min(ys)>H+20:return
    if close and (max(xs)-min(xs))*(max(ys)-min(ys))<140:return
    o=[pts[0]]
    for q in pts[1:-1]:
      if math.hypot(q[0]-o[-1][0],q[1]-o[-1][1])>=tol:o.append(q)
    o.append(pts[-1]);L.setdefault(k,[]).append('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in o)+('Z' if close else ''))
  for e in d:
    t=e.get('tags',{});h=t.get('highway')
    if e['type']=='node':continue
    gs=[e['geometry']] if e['type']=='way' else [m['geometry'] for m in e.get('members',[]) if m.get('geometry') and m.get('role')!='inner']
    k=('wood' if t.get('natural')=='wood' or t.get('landuse')=='forest' else 'water' if t.get('natural')=='water' else 'town' if t.get('landuse') in('residential','industrial') else
       'river' if t.get('waterway') else 'rail' if t.get('railway')=='rail' else 'big' if h in('motorway','trunk') else 'pri' if h=='primary' else 'sec' if h=='secondary' else 'ter' if h=='tertiary' else None)
    if not k:continue
    ar=k in('wood','water','town')
    for g in gs:
      if ar and e['type']=='relation' and g[0]!=g[-1]:continue
      add(k,g,ar,2.4 if ar else 1.5)
  a=lambda k,st:f'<path d="{"".join(L[k])}" {st}/>' if k in L else ''
  ln=lambda k,col,w,x='':a(k,f'fill="none" stroke="{col}" stroke-width="{w*rw:.1f}" stroke-linecap="round" stroke-linejoin="round" {x}')
  s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="#e6e7e8"/>'
  s+=a('wood','fill="#d9dfd7"')+a('town','fill="#dbdcde"')+a('water','fill="#c3ccd1"')+ln('river','#c3ccd1',2.5)
  s+=ln('ter','#f1f2f2',1.8)+ln('sec','#fbfbfb',3)+ln('rail','#a3a7aa',1.6)
  s+=ln('pri','#bfc2c4',6)+ln('big','#aeb2b4',8.5)+ln('pri','#fff',4.4)+ln('big','#fff',6.6)
  for nm,label,near in roads:
    c=None;nx,ny=near
    for e in d:
      t=e.get('tags',{})
      if e['type']!='way' or t.get('highway') not in('motorway','trunk','primary') or nm not in t.get('name',''):continue
      q=[xy(p) for p in e['geometry']]
      for i in range(len(q)-1):
        m=((q[i][0]+q[i+1][0])/2,(q[i][1]+q[i+1][1])/2);l=math.hypot(m[0]-nx,m[1]-ny)
        if c is None or l<c[0]:
          j=i;b=i+1
          while j>0 and math.hypot(q[j][0]-q[b][0],q[j][1]-q[b][1])<60:j-=1
          while b<len(q)-1 and math.hypot(q[j][0]-q[b][0],q[j][1]-q[b][1])<60:b+=1
          c=(l,m,q[j],q[b])
    if not c:print('нет дороги',nm);continue
    _,m,p,b=c;r=math.degrees(math.atan2(b[1]-p[1],b[0]-p[0]));r=r-180 if r>90 else r+180 if r<-90 else r
    print(label,[round(v) for v in m],round(r));s+=text(label,m[0],m[1],sz*.78,'#5c6164',round(r,1),'#fff')
  seen=set()
  for e in d:
    t=e.get('tags',{});n=t.get('name')
    if e['type']=='node' and t.get('place') in('city','town','suburb') and n in TOWNS and n not in skip and n not in seen:
      seen.add(n);x,y=xy(e);print(n,round(x),round(y))
      s+=text(n,x,y,sz*(1.15 if TOWNS[n] else .88),'#3f4447' if TOWNS[n] else '#6b7073')
  s+=text('Москва',moscow[0],moscow[1],sz*1.1,'#3f4447',0,'#eeefef')
  s+=f'<circle cx="{px}" cy="{py}" r="44" fill="#46cf1d" opacity=".18"/><g transform="translate({px} {py}) scale(1.25)"><path d="M0 0c-5-11-20-20-20-37a20 20 0 0 1 40 0c0 17-15 26-20 37z" fill="#3a8a2c"/><circle cx="0" cy="-37" r="7.5" fill="#fff"/></g></svg>'
  open(out,'w').write(s);print(out,len(s))
O=sys.argv[3]
make(1600,600,640,250,17,O+'/map.svg',21,1,('Снегири','Дедовск'),(('Волоколамское','Волоколамское шоссе',(905,415)),('Пятницкое','Пятницкое шоссе',(1150,140)),('МКАД','МКАД',(1400,300))),(1510,250))
make(600,560,120,235,36,O+'/map-m.svg',25,1,('Снегири','Опалиха','Дедовск','Митино'),(('МКАД','МКАД',(485,290)),),(540,215))
