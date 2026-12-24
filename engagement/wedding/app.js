const W={music:'music.mp3',start:'2027-01-31T17:00:00+05:30',mapMain:'Malik Mangalam Dadar Khurd Road Korba',mapAas:'Aas Mangalam Dadar Khurd Korba',
 events:[{name:'Mandap & Chulmati Ceremony',start:'2027-01-30T11:00:00+05:30',hrs:4,where:'Malik Mangalam, Dadar Khurd Road, Korba'},{name:'Sangeet & Mehendi',start:'2027-01-30T16:00:00+05:30',hrs:5,where:'Malik Mangalam, Dadar Khurd Road, Korba'},{name:'Mayan & Haridralepan (Haldi)',start:'2027-01-31',allDay:true,where:'Malik Mangalam, Dadar Khurd Road, Korba'},{name:'Baraat & Wedding Ceremony',start:'2027-01-31T17:00:00+05:30',hrs:6,where:'Baraat from Malik Mangalam to Aas Mangalam, Dadar Khurd, Korba'},{name:'Reception',start:'2027-02-01T19:30:00+05:30',hrs:4,where:'Malik Mangalam, Dadar Khurd Road, Korba'}]};
const $=i=>document.getElementById(i),q=new URLSearchParams(location.search),to=(q.get('to')||'').slice(0,60);
document.querySelectorAll('[data-paint]').forEach(e=>{const p=Paint.mount(e,e.dataset.paint);e.paint=p;p.live=e.dataset.paint==='cover'});
(function loop(n){Paint.draw(n/1000);requestAnimationFrame(loop)})(0);
/* a family's own invitation: their name, a few words for them, and only the functions they are invited to */
const only=[...new Set((q.get('ev')||'').replace(/[^1-5]/g,''))].map(k=>k-1).sort(),mine=only.length&&only.length<5?only:[0,1,2,3,4],note=(q.get('note')||'').slice(0,180);
if(to)$('dear2').hidden=false;if(note){$('note').hidden=false;$('note').textContent=note}
if(mine.length<5){['mandap','sangeet','haldi','baraat','reception'].forEach((id,i)=>$(id).hidden=!mine.includes(i));document.querySelector('.lead h2').hidden=true;if(!mine.includes(3))$('mapAas').closest('.up').querySelectorAll('.k,h3,p,#mapAas').forEach(e=>e.hidden=true)}
Lang.start(to);
/* reveal once, animate only what is on screen */
function watch(){document.querySelectorAll('[data-see]').forEach(el=>{const o=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){el.classList.add('in');o.disconnect()}}),{threshold:+el.dataset.see});o.observe(el)});
 const live=new IntersectionObserver(es=>es.forEach(e=>{e.target.querySelector('.art').paint.live=e.isIntersecting}));document.querySelectorAll('.world').forEach(w=>live.observe(w))}
function enter(){document.body.classList.remove('locked');scrollTo(0,0);sing();setTimeout(watch,500);setTimeout(()=>{$('cover').hidden=true;document.querySelector('#cover .art').paint.live=false},1600)}
$('enter').addEventListener('click',()=>{$('cover').classList.add('gone');enter()});
/* arriving from the Guru Ghasidas Baba page: the doors swing open straight into the invitation */
if(q.get('open')==='1'){$('cover').hidden=true;history.replaceState(null,'',location.pathname+Lang.query(to));addEventListener('load',()=>setTimeout(()=>openDoors(enter),350))}
/* calendar */
function ics(list){const z=d=>d.toISOString().replace(/[-:]|\.\d{3}/g,''),L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Wedding//EN'];
 list.forEach((e,i)=>{const s=new Date(e.start),n=e.start.replace(/-/g,'');L.push('BEGIN:VEVENT',`UID:${e.start}-${i}@avinash-divya`,'DTSTAMP:'+z(new Date()),...(e.allDay?['DTSTART;VALUE=DATE:'+n,'DTEND;VALUE=DATE:20270201']:['DTSTART:'+z(s),'DTEND:'+z(new Date(+s+e.hrs*36e5))]),'SUMMARY:'+Lang.say('cal')+Lang.event(W.events.indexOf(e),e.name),'LOCATION:'+e.where.replace(/,/g,'\\,'),'END:VEVENT')});
 L.push('END:VCALENDAR');const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([L.join('\r\n')],{type:'text/calendar'}));a.download='avinash-weds-divya.ics';a.click()}
document.addEventListener('click',e=>{const b=e.target.closest('[data-cal]');if(b)ics([W.events[+b.dataset.cal]])});$('calAll').onclick=()=>ics(mine.map(i=>W.events[i]));
const map=s=>'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(s);$('mapMain').href=map(W.mapMain);$('mapAas').href=map(W.mapAas);
/* countdown */
(function tick(){const ms=new Date(W.start)-Date.now();if(ms<=0){$('cLabel').textContent=Lang.say('begun');$('nums').hidden=true;return}const s=Math.floor(ms/1000);$('cd-d').textContent=Math.floor(s/86400);$('cd-h').textContent=Math.floor(s%86400/3600);$('cd-m').textContent=Math.floor(s%3600/60);$('cd-s').textContent=s%60;setTimeout(tick,1000)})();
/* music */
/* it starts by itself; where the browser first wants a touch, the very first one starts it. Whoever stops it is left in peace */
const song=$('song');let quiet=false,on=false;try{quiet=sessionStorage.getItem('quiet')==='1'}catch(e){}
const GO=['pointerup','touchend','click','keydown'],first=e=>{if(!e.target.closest?.('#music'))sing()},arm=k=>GO.forEach(n=>k?addEventListener(n,first,{capture:true,passive:true}):removeEventListener(n,first,{capture:true})),show=k=>{on=k;$('music').classList.toggle('off',!k)};
function sing(){if(!W.music||quiet||on)return;if(document.hidden)return document.addEventListener('visibilitychange',sing,{once:true});song.play().then(()=>{if(quiet)return hush();arm(false);show(true)}).catch(()=>arm(true))}
function hush(){song.pause();show(false);arm(false)}
if(W.music){$('music').hidden=false;$('music').onclick=()=>{quiet=on;try{sessionStorage.setItem('quiet',quiet?'1':'0')}catch(e){}quiet?hush():sing()};document.addEventListener('visibilitychange',()=>{if(on)document.hidden?song.pause():song.play().catch(()=>{})});sing()}
/* the sign that there is more below: shown whenever the page rests, gone at the end */
{const d=$('down');let t;const ask=()=>{clearTimeout(t);d.classList.remove('on');d.classList.toggle('small',scrollY>innerHeight*.4);if(document.body.classList.contains('locked')||scrollY+innerHeight*1.6>document.documentElement.scrollHeight)return;t=setTimeout(()=>d.classList.add('on'),scrollY<innerHeight*.4?1800:4000)};addEventListener('scroll',ask,{passive:true});new MutationObserver(ask).observe(document.body,{attributes:true,attributeFilter:['class']});d.onclick=()=>scrollBy({top:innerHeight*.82,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}
