(function(){
'use strict';
var doc=document.documentElement;
doc.classList.add('js');
var reduce=window.matchMedia('(prefers-reduced-motion: reduce)');
var lang='ru';

/* ---------- language ---------- */
var saved=null;try{saved=localStorage.getItem('umt-lang')}catch(e){}
var ruCache=new WeakMap();
function setLang(l){
  lang=l;
  doc.lang=l;
  document.querySelectorAll('[data-en]').forEach(function(el){
    if(!ruCache.has(el)) ruCache.set(el,el.innerHTML);
    el.innerHTML = l==='en' ? el.getAttribute('data-en') : ruCache.get(el);
  });
  document.querySelectorAll('.lang button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.lang===l)});
}
document.querySelectorAll('.lang button').forEach(function(b){b.addEventListener('click',function(){setLang(b.dataset.lang);try{localStorage.setItem('umt-lang',b.dataset.lang)}catch(e){}})});
if(saved==='en')setLang('en');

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

/* ---------- form stub ---------- */
var form=document.getElementById('form');
if(form)form.addEventListener('submit',function(e){e.preventDefault();document.getElementById('form-ok').hidden=false});

/* запрос цены из каталога: позиция сразу в комментарии */
var item=new URLSearchParams(location.search).get('item'),msg=document.getElementById('form-msg');
if(item&&msg)msg.value=item.slice(0,200);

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
  if(!document.querySelector('.hero'))return;
  /* hero intro */
  gsap.from('.hero-text > *',{y:30,opacity:0,duration:1.1,ease:'power3.out',stagger:.1});
  gsap.from('.tray-wrap',{y:60,opacity:0,scale:.94,duration:1.4,ease:'power3.out',delay:.25});
  gsap.from('.swatches,.hero-cta',{y:20,opacity:0,duration:1,ease:'power3.out',delay:.6,stagger:.08});
  /* tray drifts with scroll */
  gsap.to('.tray-wrap',{yPercent:-10,scale:1.06,ease:'none',scrollTrigger:{trigger:'.hero',start:'top top',end:'bottom top',scrub:true}});
  /* reveals */
  gsap.utils.toArray('.sec-head,.fact,.m-card,.cat-grid li,.s-card,.about-text,.about-list li,.c-text,.form').forEach(function(el){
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
