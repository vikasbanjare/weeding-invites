const W={rsvpTo:'917587030760',music:'',start:'2027-01-31T17:00:00+05:30',mapMain:'Malik Mangalam Dadar Khurd Road Korba',mapAas:'Aas Mangalam Dadar Khurd Korba',
 events:[{name:'Mandap & Chulmati Ceremony',start:'2027-01-30T11:00:00+05:30',hrs:4,where:'Malik Mangalam, Dadar Khurd Road, Korba'},{name:'Sangeet & Mehendi',start:'2027-01-30T16:00:00+05:30',hrs:5,where:'Malik Mangalam, Dadar Khurd Road, Korba'},{name:'Mayan & Haridralepan (Haldi)',start:'2027-01-31',allDay:true,where:'Malik Mangalam, Dadar Khurd Road, Korba'},{name:'Baraat & Wedding Ceremony',start:'2027-01-31T17:00:00+05:30',hrs:6,where:'Baraat from Malik Mangalam to Aas Mangalam, Dadar Khurd, Korba'},{name:'Reception',start:'2027-02-01T19:30:00+05:30',hrs:4,where:'Malik Mangalam, Dadar Khurd Road, Korba'}]};
const $=i=>document.getElementById(i),q=new URLSearchParams(location.search),to=(q.get('to')||'').slice(0,60);
$('coverArt').innerHTML=coverArt();
$('footSky').insertAdjacentHTML('afterbegin',`<svg viewBox="0 0 1600 560" preserveAspectRatio="xMidYMax slice" aria-hidden="true">${Scenes.skyline(562,.96)}</svg>`);
document.querySelectorAll('[data-scene]').forEach(e=>e.innerHTML=e.dataset.scene==='dham'?jaitkhamScene():Scenes[e.dataset.scene]());
if(to){$('dear').textContent=`Dear ${to}`;$('rName').value=to}
/* reveal once, animate only what is on screen */
function watch(){document.querySelectorAll('[data-see]').forEach(el=>{const o=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){el.classList.add('in');o.disconnect()}}),{threshold:+el.dataset.see});o.observe(el)});
 const live=new IntersectionObserver(es=>es.forEach(e=>{e.target.classList.toggle('live',e.isIntersecting);const s=e.target.querySelector('svg');s&&(e.isIntersecting?s.unpauseAnimations():s.pauseAnimations())}));document.querySelectorAll('.world').forEach(w=>live.observe(w))}
$('enter').addEventListener('click',()=>{$('cover').classList.add('gone');document.body.classList.remove('locked');scrollTo(0,0);setTimeout(()=>{$('cover').hidden=true},1600);setTimeout(watch,500);if(W.music){song.play().then(()=>$('music').classList.remove('off')).catch(()=>{})}});
/* calendar */
function ics(list){const z=d=>d.toISOString().replace(/[-:]|\.\d{3}/g,''),L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Wedding//EN'];
 list.forEach((e,i)=>{const s=new Date(e.start),n=e.start.replace(/-/g,'');L.push('BEGIN:VEVENT',`UID:${e.start}-${i}@avinash-divya`,'DTSTAMP:'+z(new Date()),...(e.allDay?['DTSTART;VALUE=DATE:'+n,'DTEND;VALUE=DATE:20270201']:['DTSTART:'+z(s),'DTEND:'+z(new Date(+s+e.hrs*36e5))]),'SUMMARY:Avinash weds Divya: '+e.name,'LOCATION:'+e.where.replace(/,/g,'\\,'),'END:VEVENT')});
 L.push('END:VCALENDAR');const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([L.join('\r\n')],{type:'text/calendar'}));a.download='avinash-weds-divya.ics';a.click()}
document.addEventListener('click',e=>{const b=e.target.closest('[data-cal]');if(b)ics([W.events[+b.dataset.cal]])});$('calAll').onclick=()=>ics(W.events);
const map=s=>'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(s);$('mapMain').href=map(W.mapMain);$('mapAas').href=map(W.mapAas);
/* rsvp */
$('rEvents').innerHTML=W.events.map((e,i)=>`<label><input type="checkbox" checked value="${i}">${e.name}</label>`).join('');
function rsvp(){const ev=[...document.querySelectorAll('#rEvents input:checked')].map(c=>'- '+W.events[+c.value].name),m=$('rMsg').value.trim();
 $('rSend').href=`https://wa.me/${W.rsvpTo}?text=`+encodeURIComponent(`Jai Satnam 🙏\nRSVP for Avinash weds Divya\n\nName: ${$('rName').value.trim()||'-'}\nGuests: ${$('rCount').value}\nJoining for:\n${ev.join('\n')||'-'}${m?`\n\nMessage: ${m}`:''}`)}
['input','change'].forEach(t=>document.querySelector('.form').addEventListener(t,rsvp));rsvp();
/* countdown */
(function tick(){const ms=new Date(W.start)-Date.now();if(ms<=0){$('cLabel').textContent='The celebrations have begun';$('nums').hidden=true;return}const s=Math.floor(ms/1000);$('cd-d').textContent=Math.floor(s/86400);$('cd-h').textContent=Math.floor(s%86400/3600);$('cd-m').textContent=Math.floor(s%3600/60);$('cd-s').textContent=s%60;setTimeout(tick,1000)})();
/* music */
const song=$('song');if(W.music){song.src=W.music;$('music').hidden=false}$('music').onclick=()=>{song.paused?song.play():song.pause();$('music').classList.toggle('off',song.paused)};
