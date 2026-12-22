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

/* ---------- form stub ---------- */
var form=document.getElementById('form');
if(form)form.addEventListener('submit',function(e){e.preventDefault();document.getElementById('form-ok').hidden=false});

/* запрос цены из каталога: позиция сразу в комментарии */
var item=new URLSearchParams(location.search).get('item'),msg=document.getElementById('form-msg');
if(item&&msg)msg.value=item.slice(0,200);

/* ---------- сцена: лоток - продукт - плёнка ---------- */
var seal=document.getElementById('seal'),startSeal=null;
if(seal)(function(){
  var N=120,V='?v=1',STOPS=[0,.49,.97],lite=reduce.matches||window.matchMedia('(max-width:900px),(pointer:coarse)').matches;
  doc.classList.toggle('lite',lite);
  var steps=seal.querySelectorAll('.seal-step'),bars=seal.querySelectorAll('.seal-bar button'),step=0;
  bars[0].classList.add('is-on');
  function clamp(v){return Math.max(0,Math.min(1,v))}
  function range(){return Math.max(1,seal.offsetHeight-window.innerHeight)}
  function progress(){return clamp((window.scrollY-seal.offsetTop)/range())}
  function yAt(p){return seal.offsetTop+range()*p}
  function show(k){if(k===step)return;step=k;[steps,bars].forEach(function(l){l.forEach(function(el,i){el.classList.toggle('is-on',i===k)})})}
  function fill(i,v){bars[i].style.setProperty('--p',(clamp(v)*100).toFixed(1)+'%')}
  function near(fn){new IntersectionObserver(function(e,o){if(e[0].isIntersecting){o.disconnect();fn()}},{rootMargin:'120% 0px'}).observe(seal)}

  if(lite){
    /* телефон: пять кадров с перетеканием, обычная прокрутка */
    var box=seal.querySelector('.seal-pics'),pics=[];
    [1,2,3,4,5].forEach(function(n,i){var im=new Image();im.alt='';im.width=960;im.height=540;if(!i){im.className='is-on';im.src='media/seal/s1.webp'+V}box.appendChild(im);pics.push(im)});
    near(function(){pics.forEach(function(im,i){if(i)im.src='media/seal/s'+(i+1)+'.webp'+V})});
    var cur=0,onS=function(){
      var p=progress(),k=p<.2?0:p<.34?1:p<.6?2:p<.76?3:4;
      show(k?k<3?1:2:0);[0,1,2].forEach(function(i){fill(i,i<=step?1:0)});
      if(k!==cur){pics[cur].classList.remove('is-on');cur=k;pics[k].classList.add('is-on')}
    };
    window.addEventListener('scroll',onS,{passive:true});onS();
    bars.forEach(function(b,i){b.addEventListener('click',function(){window.scrollTo({top:yAt([0,.47,.95][i]),behavior:reduce.matches?'auto':'smooth'})})});
    return;
  }

  var cv=seal.querySelector('.seal-cv'),cx=cv.getContext('2d'),fr=[],last=-1,on=false,prevT=0;
  var target=progress(),pos=target,aim=null; /* aim - этап, к которому едем */
  function load(i){var im=new Image();im.decoding='async';im.onload=function(){fr[i]=im;last=-1;kick()};im.src='media/seal/f'+('00'+(i+1)).slice(-3)+'.webp'+V}
  load(0);
  /* сначала каждый восьмой кадр, потом остальные: сцена работает и на медленной сети */
  near(function(){[8,4,2,1].forEach(function(st){for(var i=0;i<N;i+=st)if(!load[i]){load[i]=1;if(i)load(i)}});if(!load[N-1]){load[N-1]=1;load(N-1)}});
  function pick(i){for(var d=0;d<N;d++){if(fr[i-d])return i-d;if(fr[i+d])return i+d}return -1}
  function draw(){
    var h=N/2,a=clamp(pos/STOPS[1]),b=clamp((pos-STOPS[1])/(STOPS[2]-STOPS[1]));
    var i=pick(Math.round(pos<STOPS[1]?a*(h-1):h-1+b*h));
    show(pos<.06?0:pos<STOPS[1]+.06?1:2);fill(0,1);fill(1,a);fill(2,b);
    if(i>=0&&i!==last){last=i;cx.clearRect(0,0,cv.width,cv.height);cx.drawImage(fr[i],0,0,cv.width,cv.height)}
  }
  /* кадры идут с ровной скоростью, как видео */
  function tick(t){
    var dt=Math.min(3,prevT?(t-prevT)/16.67:1),left=target-pos;prevT=t;
    var v=Math.max(Math.abs(left)*.2,.0045)*dt;if(aim!==null)v=Math.min(v,.0085*dt);
    pos=Math.abs(left)<=v?target:pos+(left<0?-v:v);
    draw();
    if(pos!==target)requestAnimationFrame(tick);else{on=false;prevT=0}
  }
  function kick(){if(!on){on=true;requestAnimationFrame(tick)}}
  function onScroll(){target=aim===null?progress():aim;kick()}
  window.addEventListener('scroll',onScroll,{passive:true});window.addEventListener('resize',onScroll);kick();

  /* этапы как на сайте сублиматов: прокрутка не блокируется, один жест ведёт к соседнему этапу */
  startSeal=function(lenis){
    var idle=null,snapping=false,snapT=0,fromP=null,prevF=null,dir=0,acc=0,touching=false,byTouch=false,MIN=.006;
    function toStop(i,d){
      var y=yAt(STOPS[i]);
      if(lenis)lenis.scrollTo(y,{duration:d,easing:function(t){return 1-Math.pow(1-t,3)},force:true});else window.scrollTo({top:y,behavior:'smooth'});
    }
    /* f - откуда начали, p - куда докрутили */
    function choose(f,p){
      var d=f===null?0:p-f,L=STOPS.length,k=-1,i;
      if(Math.abs(d)<.004){k=0;for(i=1;i<L;i++)if(Math.abs(STOPS[i]-p)<Math.abs(STOPS[k]-p))k=i;return k}
      if(d>0){
        k=STOPS.findIndex(function(v){return v>f+.004});if(k<0)return -1;
        var nx=STOPS.findIndex(function(v){return v>=p});
        if(nx<0)return L-1;
        if(nx>k)return p-STOPS[nx-1]<(STOPS[nx]-p)*.5?nx-1:nx;
        return k;
      }
      for(i=0;i<L;i++)if(STOPS[i]<f-.004)k=i;
      if(k<0)return -1;
      var pv=-1;for(i=0;i<L;i++)if(STOPS[i]<=p)pv=i;
      if(pv<0)return 0;
      if(pv<k)return STOPS[pv+1]-p<(p-STOPS[pv])*.5?pv+1:pv;
      return k;
    }
    function along(f,p){return f===null||!dir?p:dir>0?Math.max(p,f+.005):Math.min(p,f-.005)}
    function free(){aim=null;onScroll()}
    function snap(){
      var f=fromP,p0=progress(),p=Math.abs(acc)>range()*MIN?along(f,p0):p0;prevF=f;fromP=null;dir=0;acc=0;
      if(snapping)return;
      if(p0>=1||(p0<=0&&aim===null))return free();
      if(p>STOPS[2]&&(f===null||f<=p))return free(); /* у нижнего края даём выйти */
      var k=choose(f,p);if(k<0||Math.abs(yAt(STOPS[k])-window.scrollY)<3)return free();
      snapping=true;aim=STOPS[k];onScroll();toStop(k,.85);snapT=setTimeout(function(){snapping=false;free()},900);
    }
    /* жест ещё идёт, а направление уже ясно: картинка сразу едет к этапу */
    function lead(e){
      var p0=progress(),dy=e.deltaY*(e.deltaMode===1?33:1),nd=dy>0?1:dy<0?-1:0;
      if(!nd||e.ctrlKey||p0>=1||(p0<=0&&nd<0)||Math.abs(e.deltaY)<Math.abs(e.deltaX))return;
      if(snapping){clearTimeout(snapT);snapping=false;fromP=prevF}
      if(dir&&nd!==dir){acc=0;fromP=p0}
      var had=Math.abs(acc)>range()*MIN;dir=nd;acc+=dy;if(Math.abs(acc)<=range()*MIN)return;
      if(!had&&aim!==null&&fromP===prevF)fromP=aim;
      var k=choose(fromP,along(fromP,clamp(((lenis?lenis.targetScroll:window.scrollY)-seal.offsetTop)/range())));
      if(k>=0){aim=STOPS[k];onScroll()}else if(aim!==null)free();
    }
    function arm(){clearTimeout(idle);idle=setTimeout(function(){if(!touching)snap()},140)}
    window.addEventListener('wheel',function(e){byTouch=false;if(fromP===null&&!snapping){fromP=progress();prevF=null}lead(e);arm()},{passive:true});
    window.addEventListener('touchstart',function(){touching=byTouch=true;clearTimeout(snapT);clearTimeout(idle);snapping=false;dir=acc=0;aim=null;fromP=progress()},{passive:true});
    ['touchend','touchcancel'].forEach(function(n){window.addEventListener(n,function(){touching=false;arm()},{passive:true})});
    window.addEventListener('scroll',function(){if(!snapping&&!touching&&(byTouch||!lenis))arm()},{passive:true});
    window.addEventListener('keyup',arm);
    bars.forEach(function(b,i){b.addEventListener('click',function(){clearTimeout(snapT);clearTimeout(idle);snapping=true;aim=STOPS[i];onScroll();toStop(i,1.1);snapT=setTimeout(function(){snapping=false;free()},1150)})});
  };
})();

/* ---------- motion ---------- */
if(window.gsap&&window.ScrollTrigger&&!reduce.matches){
  gsap.registerPlugin(ScrollTrigger);
  var lenis=null;
  if(window.Lenis&&!doc.classList.contains('lite')){
    lenis=new Lenis({lerp:.09});
    lenis.on('scroll',ScrollTrigger.update);
    gsap.ticker.add(function(time){lenis.raf(time*1000)});
    gsap.ticker.lagSmoothing(0);
    document.querySelectorAll('a[href^="#"]').forEach(function(a){a.addEventListener('click',function(e){
      var id=a.getAttribute('href');if(id.length<2)return;var el=document.querySelector(id);if(!el)return;
      e.preventDefault();if(id==='#top')lenis.scrollTo(0,{duration:1.2,force:true});else lenis.scrollTo(el,{offset:-90});
    })});
  }
  if(!seal)return;
  if(startSeal)startSeal(lenis);
  /* первый экран */
  gsap.from('.seal-first > *',{y:26,opacity:0,duration:1.1,ease:'power3.out',stagger:.1,clearProps:'all'});
  gsap.from('.seal-cv,.seal-pics',{opacity:0,duration:1.2,ease:'power2.out',clearProps:'opacity'});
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
