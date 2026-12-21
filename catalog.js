(function(){
'use strict';
var $=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var q=document.getElementById('q'),count=document.getElementById('count'),none=document.getElementById('none');
var pills=$('.pills button'),secs=$('.cs'),cat='';
/* 187x137, 187*137 и 187х137 - один и тот же запрос */
function norm(s){return s.toLowerCase().replace(/ё/g,'е').replace(/(\d)\s*[xх×*]\s*(?=\d)/g,'$1×').replace(/[«»"]/g,'').trim()}
var items=$('[data-k]').map(function(el){return {el:el,k:norm(el.dataset.k)}});
function lab(n){
  if(document.documentElement.lang==='en')return n+(n===1?' item found':' items found');
  var a=n%10,b=n%100,w=a===1&&b!==11?'позиция':a>1&&a<5&&(b<12||b>14)?'позиции':'позиций';
  return 'Найдено: '+n+' '+w;
}
function apply(){
  var w=norm(q.value).split(/\s+/).filter(Boolean),n=0;
  items.forEach(function(i){
    var ok=w.every(function(x){return i.k.indexOf(x)>-1});
    i.el.hidden=!ok;
    if(ok&&(!cat||i.el.closest('.cs').dataset.cat===cat))n++;
  });
  $('.ser').forEach(function(s){s.hidden=!s.querySelector('tbody tr:not([hidden])')});
  secs.forEach(function(s){s.hidden=(cat&&s.dataset.cat!==cat)||!s.querySelector('[data-k]:not([hidden])')});
  count.hidden=!w.length||!n;count.textContent=lab(n);none.hidden=n>0;
}
function pick(c){
  cat=c;pills.forEach(function(b){var on=b.dataset.cat===c;b.setAttribute('aria-pressed',on);
    if(on)b.parentNode.scrollTo({left:b.offsetLeft-b.parentNode.offsetLeft-60,behavior:'smooth'})});
  apply();
}
function toTop(){var y=document.querySelector('.bar').parentNode.querySelector('.ch').offsetHeight-30;if(window.scrollY>y)window.scrollTo(0,y)}
pills.forEach(function(b){b.addEventListener('click',function(){pick(b.dataset.cat);toTop();history.replaceState(null,'',b.dataset.cat?'#'+b.dataset.cat:location.pathname)})});
q.addEventListener('input',function(){apply();toTop()});
document.getElementById('reset').addEventListener('click',function(){q.value='';pick('');q.focus()});
/* ссылки вида catalog.html#lids открывают раздел */
function fromHash(){
  var h=location.hash.slice(1);if(!h)return;
  if(pills.some(function(b){return b.dataset.cat===h})){pick(h);window.scrollTo(0,0)}
  else if(document.getElementById(h)&&document.getElementById(h).closest('.cs'))document.getElementById(h).scrollIntoView();
}
window.addEventListener('hashchange',fromHash);fromHash();
q.dataset.ru=q.placeholder;
function ph(){q.placeholder=document.documentElement.lang==='en'?q.dataset.ph:q.dataset.ru;apply()}
document.querySelectorAll('.lang button').forEach(function(b){b.addEventListener('click',ph)});ph();
})();
