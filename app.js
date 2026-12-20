(function(){
'use strict';
var doc=document.documentElement;
doc.classList.add('js');
var reduce=window.matchMedia('(prefers-reduced-motion: reduce)');
var lang='ru';

/* ---------- language ---------- */
var ruCache=new WeakMap();
function setLang(l){
  lang=l;
  doc.lang=l;
  document.querySelectorAll('[data-en]').forEach(function(el){
    if(!ruCache.has(el)) ruCache.set(el,el.innerHTML);
    el.innerHTML = l==='en' ? el.getAttribute('data-en') : ruCache.get(el);
  });
  document.querySelectorAll('.lang button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.lang===l)});
  renderCfg();
}
document.querySelectorAll('.lang button').forEach(function(b){b.addEventListener('click',function(){setLang(b.dataset.lang)})});
var T={
  ru:{clear:'Прозрачный',white:'Белый',black:'Чёрный',pp:'ПП',evoh:'ПП+EVOH+ПП (МАР)',tray:'Лоток',size:'Размер, мм',vol:'Объём',color:'Цвет',mat:'Материал',film:'Плёнка для запайки',filmV:'подбор под лоток',pad:'Впитывающая салфетка',padV:'впаиваем в лоток',label:'Наклейка этикеток',labelV:'да',eq:'Запайка',none:'своё оборудование',hand:'ручной запайщик',semi:'полуавтомат',auto:'автоматическая линия',set:'Комплект: лоток',series:'Серия',ml:'мл',sent:'Список комплекта перенесён в форму заявки.'},
  en:{clear:'Clear',white:'White',black:'Black',pp:'PP',evoh:'PP+EVOH+PP (MAP)',tray:'Tray',size:'Size, mm',vol:'Volume',color:'Colour',mat:'Material',film:'Sealing film',filmV:'matched to the tray',pad:'Absorbent pad',padV:'sealed into the tray',label:'Labelling',labelV:'yes',eq:'Sealing',none:'own equipment',hand:'manual sealer',semi:'semi-automatic',auto:'automatic line',set:'Set: tray',series:'Series',ml:'ml',sent:'The set list has been copied into the request form.'}
};
function t(k){return T[lang][k]}

/* ---------- header / menu ---------- */
var hdr=document.getElementById('hdr');
function onScroll(){hdr.classList.toggle('is-scrolled',window.scrollY>20)}
window.addEventListener('scroll',onScroll,{passive:true});onScroll();
var burger=document.querySelector('.burger'),mmenu=document.getElementById('mmenu');
function closeMenu(){burger.setAttribute('aria-expanded','false');mmenu.hidden=true;document.body.style.overflow=''}
burger.addEventListener('click',function(){
  var open=burger.getAttribute('aria-expanded')!=='true';
  burger.setAttribute('aria-expanded',open);mmenu.hidden=!open;document.body.style.overflow=open?'hidden':'';
});
mmenu.querySelectorAll('a').forEach(function(a){a.addEventListener('click',closeMenu)});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!mmenu.hidden)closeMenu()});

/* ---------- hero swatches ---------- */
var trays=document.querySelectorAll('.tray');
function showTray(c){
  trays.forEach(function(im){im.classList.toggle('is-on',im.dataset.color===c)});
  document.querySelectorAll('.swatches button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.color===c)});
}
document.querySelectorAll('.swatches button').forEach(function(b){b.addEventListener('click',function(){stopAuto();showTray(b.dataset.color)})});
var autoT=null,order=['clear','white','black'],ai=0;
function startAuto(){if(reduce.matches||autoT)return;autoT=setInterval(function(){ai=(ai+1)%3;showTray(order[ai])},3200)}
function stopAuto(){clearInterval(autoT);autoT=null}
startAuto();
reduce.addEventListener&&reduce.addEventListener('change',function(){reduce.matches?stopAuto():startAuto()});

/* ---------- configurator ---------- */
var S=window.UMT_SERIES||[];
var st={s:S.findIndex(function(x){return x.id==='187'}),i:2,c:'clear',m:'pp',x:{film:true,pad:false,label:false},eq:'none'};
var elSeries=document.getElementById('cfg-series'),elSize=document.getElementById('cfg-size'),elColor=document.getElementById('cfg-color');
function chip(label,on,fn,dis){var b=document.createElement('button');b.type='button';b.innerHTML=label;b.setAttribute('aria-pressed',!!on);if(dis)b.disabled=true;b.addEventListener('click',fn);return b}
function renderCfg(){
  if(!S.length)return;
  var se=S[st.s];
  if(st.i>=se.items.length)st.i=0;
  if(se.colors.indexOf(st.c)<0)st.c=se.colors[0];
  elSeries.replaceChildren.apply(elSeries,S.map(function(x,k){return chip(x.id,k===st.s,function(){st.s=k;st.i=Math.min(2,x.items.length-1);renderCfg()})}));
  elSize.replaceChildren.apply(elSize,se.items.map(function(it,k){
    var l=it[0]+(it[1]?' <small>'+it[1]+' '+t('ml')+'</small>':'');
    return chip(l,k===st.i,function(){st.i=k;renderCfg()});
  }));
  elColor.replaceChildren.apply(elColor,['clear','white','black'].map(function(c){
    return chip('<i class="dot dot-'+c+'"></i>'+t(c),c===st.c,function(){st.c=c;renderCfg()},se.colors.indexOf(c)<0);
  }));
  document.querySelectorAll('#cfg-mat button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.v===st.m)});
  document.querySelectorAll('#cfg-extra button').forEach(function(b){b.setAttribute('aria-pressed',!!st.x[b.dataset.v])});
  document.querySelectorAll('#cfg-eq button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.v===st.eq)});
  var it=se.items[st.i];
  var img=document.getElementById('sum-img');
  var src='media/tray-'+st.c+'.jpg';
  if(img.getAttribute('src')!==src){img.style.opacity=0;setTimeout(function(){img.src=src;img.style.opacity=1},200)}
  img.alt=t(st.c)+' — '+it[0];
  document.getElementById('sum-title').textContent=t('set')+' '+it[0];
  var rows=[[t('series'),se.id],[t('size'),it[2]]];
  if(it[1])rows.push([t('vol'),it[1]+' '+t('ml')]);
  rows.push([t('color'),t(st.c)],[t('mat'),t(st.m)]);
  if(st.x.film)rows.push([t('film'),t('filmV')]);
  if(st.x.pad)rows.push([t('pad'),t('padV')]);
  if(st.x.label)rows.push([t('label'),t('labelV')]);
  rows.push([t('eq'),t(st.eq)]);
  var ul=document.getElementById('sum-list');
  ul.replaceChildren.apply(ul,rows.map(function(r){var li=document.createElement('li');var a=document.createElement('span');a.textContent=r[0];var b=document.createElement('span');b.textContent=r[1];li.append(a,b);return li}));
  st.text=document.getElementById('sum-title').textContent+'\n'+rows.map(function(r){return r[0]+': '+r[1]}).join('\n');
}
document.querySelectorAll('#cfg-mat button').forEach(function(b){b.addEventListener('click',function(){st.m=b.dataset.v;renderCfg()})});
document.querySelectorAll('#cfg-extra button').forEach(function(b){b.addEventListener('click',function(){st.x[b.dataset.v]=!st.x[b.dataset.v];renderCfg()})});
document.querySelectorAll('#cfg-eq button').forEach(function(b){b.addEventListener('click',function(){st.eq=b.dataset.v;renderCfg()})});
document.getElementById('sum-send').addEventListener('click',function(){
  document.getElementById('form-msg').value=st.text||'';
});
renderCfg();

/* ---------- form stub ---------- */
document.getElementById('form').addEventListener('submit',function(e){e.preventDefault();document.getElementById('form-ok').hidden=false});

/* ---------- motion ---------- */
if(window.gsap&&window.ScrollTrigger&&!reduce.matches){
  gsap.registerPlugin(ScrollTrigger);
  if(window.Lenis){
    var lenis=new Lenis({duration:1.1,smoothWheel:true});
    lenis.on('scroll',ScrollTrigger.update);
    gsap.ticker.add(function(time){lenis.raf(time*1000)});
    gsap.ticker.lagSmoothing(0);
    document.querySelectorAll('a[href^="#"]').forEach(function(a){a.addEventListener('click',function(e){
      var id=a.getAttribute('href');if(id.length<2)return;var el=document.querySelector(id);if(!el)return;
      e.preventDefault();lenis.scrollTo(el,{offset:id==='#top'?0:-90});
    })});
  }
  /* hero intro */
  gsap.from('.hero-text > *',{y:30,opacity:0,duration:1.1,ease:'power3.out',stagger:.1});
  gsap.from('.tray-wrap',{y:60,opacity:0,scale:.94,duration:1.4,ease:'power3.out',delay:.25});
  gsap.from('.swatches,.hero-note,.hero-cta',{y:20,opacity:0,duration:1,ease:'power3.out',delay:.6,stagger:.08});
  /* tray drifts with scroll */
  gsap.to('.tray-wrap',{yPercent:-10,scale:1.06,ease:'none',scrollTrigger:{trigger:'.hero',start:'top top',end:'bottom top',scrub:true}});
  /* reveals */
  gsap.utils.toArray('.sec-head,.fact,.m-card,.step,.cfg-sum,.cat-list li,.s-card,.about-text,.about-list li,.j-card,.c-text,.form').forEach(function(el){
    el.classList.add('rv');
    gsap.to(el,{opacity:1,y:0,duration:1,ease:'power3.out',scrollTrigger:{trigger:el,start:'top 88%',once:true}});
  });
  /* count-up */
  document.querySelectorAll('.num').forEach(function(el){
    var to=+el.dataset.to,from=to>1000?1990:0,o={v:from};
    ScrollTrigger.create({trigger:el,start:'top 90%',once:true,onEnter:function(){
      gsap.to(o,{v:to,duration:1.4,ease:'power2.out',onUpdate:function(){el.textContent=Math.round(o.v)}});
    }});
  });
}
})();
