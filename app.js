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
  var N=120,V='?v=1',L=seal.hasAttribute('data-layers'),STOPS=L?[0,.3,.64,.97]:[0,.49,.97],END=STOPS.length-1,lite=reduce.matches||window.matchMedia('(max-width:900px),(pointer:coarse)').matches;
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
    var set=L?['s1','s-wall','s2','s3','s4','s5']:['s1','s2','s3','s4','s5'],from=L?[0,.17,.4,.5,.72,.84]:[0,.2,.34,.6,.76],stage=L?[0,1,2,2,3,3]:[0,1,1,2,2];
    set.forEach(function(n,i){var im=new Image();im.alt='';im.width=960;im.height=540;if(!i){im.className='is-on';im.src='media/seal/s1.webp'+V}box.appendChild(im);pics.push(im)});
    near(function(){pics.forEach(function(im,i){if(i)im.src='media/seal/'+set[i]+'.webp'+V})});
    var cur=0,onS=function(){
      var p=progress(),k=0;from.forEach(function(v,i){if(p>=v)k=i});
      show(stage[k]);bars.forEach(function(b,i){fill(i,i<=step?1:0)});
      if(k!==cur){pics[cur].classList.remove('is-on');cur=k;pics[k].classList.add('is-on')}
    };
    window.addEventListener('scroll',onS,{passive:true});onS();
    bars.forEach(function(b,i){b.addEventListener('click',function(){window.scrollTo({top:yAt((L?[0,.28,.6,.95]:[0,.47,.95])[i]),behavior:reduce.matches?'auto':'smooth'})})});
    return;
  }

  var cv=seal.querySelector('.seal-cv'),cx=cv.getContext('2d'),fr=[],last=-1,on=false,prevT=0;
  var target=progress(),pos=target,aim=null; /* aim - этап, к которому едем */
  function load(i){var im=new Image();im.decoding='async';im.onload=function(){fr[i]=im;last=-1;kick()};im.src='media/seal/f'+('00'+(i+1)).slice(-3)+'.webp'+V}
  load(0);
  /* сначала каждый восьмой кадр, потом остальные: сцена работает и на медленной сети */
  near(function(){[8,4,2,1].forEach(function(st){for(var i=0;i<N;i+=st)if(!load[i]){load[i]=1;if(i)load(i)}});if(!load[N-1]){load[N-1]=1;load(N-1)}});
  function pick(i){for(var d=0;d<N;d++){if(fr[i-d])return i-d;if(fr[i+d])return i+d}return -1}
  var wall=[],WN=40,tags=seal.querySelectorAll('.seal-tags li'),wasOpen=0;
  /* кусочек стенки: выходит из лотка, поворачивается срезом, край расходится на слои */
  if(L)for(var wi=0;wi<WN;wi++)(function(i){var im=new Image();im.decoding='async';im.onload=function(){wall[i]=im;last=-1;kick()};im.src='media/wall/w'+('0'+i).slice(-2)+'.webp'+V})(wi);
  function wallAt(i){for(var d=0;d<WN;d++){if(wall[i-d])return wall[i-d];if(wall[i+d])return wall[i+d]}}
  function part(i){return clamp((pos-STOPS[i-1])/(STOPS[i]-STOPS[i-1]))}
  function layer(im,s,x,y,al){cx.globalAlpha=al;cx.drawImage(im,x-640*s,y-360*s,1280*s,720*s);cx.globalAlpha=1}
  var FOLD=.56; /* доля отрезка Барьер → Фасовка, за которую стенка складывается обратно в лоток */
  function draw(){
    var h=N/2,k=0,open=0,a,b=part(END),i;
    for(i=1;i<=END;i++){if(pos>STOPS[i-1]+(L&&i===2?.12:.05))k=i;fill(i,part(i))}
    show(k);fill(0,1);
    if(L){ /* раскрыться на слои, сложиться обратно, потом продукт */
      open=pos<=STOPS[1]?part(1):1-clamp(part(2)/FOLD);a=clamp((part(2)-FOLD)/(1-FOLD));open=open*open*(3-2*open);
      if(open!==wasOpen){
        seal.classList.toggle('is-open',open>0);
        tags.forEach(function(t,n){t.style.setProperty('--o',clamp((open-.8-n*.05)/.1).toFixed(2))});
        wasOpen=open;last=-1;
      }
      if(open>0&&fr[0]&&wallAt(0)){
        var e=clamp(open/.72),g=pos>STOPS[1]?clamp((open-.08)/.52):clamp((open-.12)/.24);e=e*e*(3-2*e);last=-1;cx.clearRect(0,0,1280,720);
        if(g<1)layer(fr[0],1-.06*g,640,360,1-g);
        layer(wallAt(Math.round(open*(WN-1))),.23+.43*e,640-85*e,588-208*e,clamp(open/.07));return;
      }
    }else a=part(1);
    i=pick(Math.round(b>0?h-1+b*h:a*(h-1)));
    if(i>=0&&i!==last){last=i;cx.clearRect(0,0,cv.width,cv.height);cx.drawImage(fr[i],0,0,cv.width,cv.height)}
  }
  /* кадры идут с ровной скоростью, как видео */
  function tick(t){
    var dt=Math.min(3,prevT?(t-prevT)/16.67:1),left=target-pos;prevT=t;
    var v=Math.max(Math.abs(left)*.2,.0045)*dt;
    if(L){ /* складывание стенки идёт спокойнее, дальние прыжки по этапам - быстрее */
      var m=pos>STOPS[1]&&pos<STOPS[2]?(pos<STOPS[1]+(STOPS[2]-STOPS[1])*FOLD?.0028:.0038):.0052;
      v=Math.min(v,(Math.abs(left)>.4?m*2:m)*dt);
    }else if(aim!==null)v=Math.min(v,.0085*dt);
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
      if(p>STOPS[END]&&(f===null||f<=p))return free(); /* у нижнего края даём выйти */
      var k=choose(f,p);if(k<0||Math.abs(yAt(STOPS[k])-window.scrollY)<3)return free();
      snapping=true;aim=STOPS[k];onScroll();toStop(k,.85);snapT=setTimeout(function(){snapping=false;free()},L?1300:900);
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
    bars.forEach(function(b,i){b.addEventListener('click',function(){clearTimeout(snapT);clearTimeout(idle);snapping=true;aim=STOPS[i];onScroll();toStop(i,1.1);snapT=setTimeout(function(){snapping=false;free()},L?2600:1150)})});
  };
})();

/* ---------- ряд размеров: лотки в одном масштабе ---------- */
var row=document.getElementById('row');
if(row)(function(){
  var view=row.querySelector('.row-view'),line=row.querySelector('.row-line'),rule=row.querySelector('.row-rule'),li=line.querySelectorAll('li'),out=row.querySelectorAll('.row-info b'),cur=-1,lite=doc.classList.contains('lite');
  function pickAt(x){
    var best=0,d=1e9;li.forEach(function(el,i){var v=Math.abs(el.offsetLeft+el.offsetWidth/2-x);if(v<d){d=v;best=i}});
    if(best===cur)return;cur=best;li.forEach(function(el,i){el.classList.toggle('is-on',i===best)});
    var s=li[best].dataset;out[0].textContent=s.n;out[1].textContent=s.d;out[2].textContent=s.v;
  }
  function ends(){var a=li[0],b=li[li.length-1];return [a.offsetLeft+a.offsetWidth/2,b.offsetLeft+b.offsetWidth/2]}
  function upd(){
    var half=view.clientWidth/2;
    if(lite){pickAt(view.scrollLeft+half);return}
    var r=row.getBoundingClientRect(),p=Math.max(0,Math.min(1,(-r.top/(r.height-window.innerHeight)-.04)/.9)),e=ends(),x=e[0]+(e[1]-e[0])*p;
    line.style.transform=rule.style.transform='translate3d('+(half-x).toFixed(1)+'px,0,0)';pickAt(x);
  }
  function size(){rule.style.width=line.offsetWidth+'px';if(lite&&cur<0)view.scrollLeft=ends()[0]-view.clientWidth/2;upd()}
  (lite?view:window).addEventListener('scroll',upd,{passive:true});window.addEventListener('resize',size);window.addEventListener('load',size);size();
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
