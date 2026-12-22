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
document.querySelectorAll('.swatches button').forEach(function(b){b.addEventListener('click',function(){showTray(b.dataset.color)})});

/* ---------- form stub ---------- */
var form=document.getElementById('form');
if(form)form.addEventListener('submit',function(e){e.preventDefault();document.getElementById('form-ok').hidden=false});

/* запрос цены из каталога: позиция сразу в комментарии */
var item=new URLSearchParams(location.search).get('item'),msg=document.getElementById('form-msg');
if(item&&msg)msg.value=item.slice(0,200);

/* ---------- сцена: лоток - продукт - плёнка ---------- */
var seal=document.getElementById('seal');
if(seal)(function(){
  var N=120,V='?v=1',lite=reduce.matches||window.matchMedia('(max-width:900px),(pointer:coarse)').matches;
  doc.classList.toggle('lite',lite);
  var steps=seal.querySelectorAll('.seal-step'),bars=seal.querySelectorAll('.seal-bar i'),step=0;
  function seg(p,a,b){return Math.max(0,Math.min(1,(p-a)/(b-a)))}
  function progress(){var r=seal.getBoundingClientRect(),h=r.height-window.innerHeight;return h>0?Math.max(0,Math.min(1,-r.top/h)):0}
  function text(p){
    var k=p<.16?0:p<.55?1:2;
    if(k!==step){step=k;steps.forEach(function(el,i){el.classList.toggle('is-on',i===k)})}
    [[0,.16],[.16,.55],[.55,.94]].forEach(function(x,i){bars[i].style.setProperty('--p',(seg(p,x[0],x[1])*100).toFixed(1)+'%')});
  }
  function near(fn){new IntersectionObserver(function(e,o){if(e[0].isIntersecting){o.disconnect();fn()}},{rootMargin:'120% 0px'}).observe(seal)}

  if(lite){
    /* телефон: пять кадров с перетеканием, без покадрового рисования */
    var box=seal.querySelector('.seal-pics'),pics=[];
    [1,2,3,4,5].forEach(function(n,i){var im=new Image();im.alt='';im.width=960;im.height=540;if(!i){im.className='is-on';im.src='media/seal/s1.webp'+V}box.appendChild(im);pics.push(im)});
    near(function(){pics.forEach(function(im,i){if(i)im.src='media/seal/s'+(i+1)+'.webp'+V})});
    var cur=0,onS=function(){
      var p=progress();text(p);
      var k=p<.16?0:p<.32?1:p<.55?2:p<.74?3:4;
      if(k!==cur){pics[cur].classList.remove('is-on');cur=k;pics[k].classList.add('is-on')}
    };
    window.addEventListener('scroll',onS,{passive:true});onS();
    return;
  }

  var cv=seal.querySelector('.seal-cv'),cx=cv.getContext('2d'),fr=[],pos=0,last=-1,on=false;
  function load(i){var im=new Image();im.decoding='async';im.onload=function(){fr[i]=im;last=-1;kick()};im.src='media/seal/f'+('00'+(i+1)).slice(-3)+'.webp'+V}
  load(0);
  /* сначала каждый восьмой кадр, потом остальные: сцена работает и на медленной сети */
  near(function(){[8,4,2,1].forEach(function(st){for(var i=0;i<N;i+=st)if(!load[i]){load[i]=1;if(i)load(i)}});load(N-1)});
  function pick(i){for(var d=0;d<N;d++){if(fr[i-d])return i-d;if(fr[i+d])return i+d}return -1}
  function target(){var p=progress();text(p);var h=N/2;return p<.5?seg(p,.08,.46)*(h-1):h-1+seg(p,.55,.92)*h}
  function tick(){
    var t=target(),d=t-pos;pos=Math.abs(d)<.05?t:pos+d*.22;
    var i=pick(Math.round(pos));
    if(i>=0&&i!==last){last=i;cx.clearRect(0,0,cv.width,cv.height);cx.drawImage(fr[i],0,0,cv.width,cv.height)}
    if(pos!==t)requestAnimationFrame(tick);else on=false;
  }
  function kick(){if(!on){on=true;requestAnimationFrame(tick)}}
  window.addEventListener('scroll',kick,{passive:true});window.addEventListener('resize',kick);kick();
})();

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
  /* крупные кадры медленно дрейфуют */
  if(!doc.classList.contains('lite'))gsap.utils.toArray('.band-img').forEach(function(im){
    gsap.fromTo(im,{scale:1.08},{scale:1,transformOrigin:'100% 50%',ease:'none',scrollTrigger:{trigger:im.parentNode.parentNode,start:'top bottom',end:'bottom top',scrub:true}});
  });
  /* reveals */
  gsap.utils.toArray('.sec-head,.fact,.m-card,.cat-grid li,.s-card,.band-text,.about-text,.about-list li,.c-text,.form').forEach(function(el){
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
