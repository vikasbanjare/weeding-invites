import {createSound} from './sound.js';
import {HI,SAY,firstLang} from './lang.js';
import {createSpark} from './spark.js';
import {createPhoto,clamp,ss,mix} from './photo.js';
const $=q=>document.querySelector(q),root=document.documentElement,still=matchMedia('(prefers-reduced-motion:reduce)').matches,coarse=matchMedia('(pointer:coarse)').matches;
const LEN=[1,1.8,2.6,4.2,2,2.6,1.7,1.5],N=LEN.length,SUM=LEN.reduce((a,b)=>a+b),way=$('#way'),says=[...document.querySelectorAll('.say')].map(e=>({e,at:e.dataset.at.split(' ').map(Number),v:-1}));
const teach=[...$('#seven').children],nav=$('#lamps'),open_=$('#open');history.scrollRestoration='manual';
/* words arrive one after another; the title is made of letters the light can touch */
const cut=(e,by)=>{const w=e.textContent;e.setAttribute('aria-label',w);if(!/^H\d$/.test(e.tagName))e.setAttribute('role','text');e.textContent='';let i=0;w.split(' ').forEach((q,j)=>{if(j)e.append(' ');const o=document.createElement('span');o.ariaHidden='true';o.className='w';for(const c of by==='letter'?q:[q]){const x=document.createElement('span');x.textContent=c;x.className='c';x.style.setProperty('--i',i++);o.append(x)}e.append(o)})};
const EN=HI.map(([q])=>$(q).innerHTML),told=[];let lang='en';
function speak(l){lang=l;root.lang=l;document.title=SAY[l].title;HI.forEach(([q,h],i)=>{const e=$(q);e.innerHTML=l==='hi'?h:EN[i]});cut($('h1'),l==='hi'?'':'letter');document.querySelectorAll('.say:not(.seven):not(.cover) h2:not(.hi)').forEach(e=>cut(e));
  const b=$('#lang');b.textContent=SAY[l].other;b.lang=l==='hi'?'en':'hi';$('#sound').ariaLabel=SAY[l].music;const u=new URL(open_.href);l==='hi'?u.searchParams.set('lang','hi'):u.searchParams.delete('lang');open_.href=u.href;told.forEach(f=>f(l))}
speak(firstLang());cut($('h2.hi'));
$('#lang').onclick=()=>{speak(lang==='hi'?'en':'hi');try{localStorage.setItem('lang',lang)}catch(e){}const u=new URL(location.href);u.searchParams.set('lang',lang);history.replaceState(null,'',u)};
createPhoto($('#world'),'img').then(run,()=>root.classList.add('flat'));
async function run(W){
  let vw,vh,dpr=Math.min(devicePixelRatio||1,coarse?1.7:1.6),sizing=null;way.style.height=SUM*100+'vh';
  const size=()=>{const w=innerWidth,h=$('#world').clientHeight;if(w===vw&&h===vh)return sizing;vw=w;vh=h;return sizing=W.size(w,h,dpr)};await size();addEventListener('resize',size);
  const total=()=>root.scrollHeight-innerHeight,toS=y=>{let p=clamp(y/total())*SUM,i=0;while(i<N-1&&p>LEN[i]){p-=LEN[i];i++}return i+clamp(p/LEN[i])},toY=s=>{const i=Math.min(N-1,Math.floor(s));let p=0;for(let k=0;k<i;k++)p+=LEN[k];return(p+(s-i)*LEN[i])/SUM*total()};
  let ride=null;const go=(to,d)=>{if(still)return scrollTo(0,toY(to));ride={a:scrollY,b:toY(to),t:0,d:d||clamp(Math.abs(toY(to)-scrollY)/innerHeight*.9,1.1,4)}};
  for(const e of['wheel','touchstart','keydown'])addEventListener(e,()=>ride=null,{passive:true});
  const S=createSpark(W,still);
  const fx=createSound(),guest=(new URLSearchParams(location.search).get('to')||'').slice(0,60);if(guest){const u=new URL(open_.href);u.searchParams.set('to',guest);open_.href=u.href}for(const k of['ev','note']){const v=new URLSearchParams(location.search).get(k);if(v){const u=new URL(open_.href);u.searchParams.set(k,v.slice(0,180));open_.href=u.href}}
  const song=$('#song'),snd=$('#sound');let want=false,fresh=false,quiet=false;try{quiet=sessionStorage.getItem('quiet')==='1'}catch(e){}
  /* the music starts by itself; where the browser first wants a touch, the very first one starts it. Whoever stops it is left in peace */
  const show=on=>{want=on;snd.setAttribute('aria-pressed',on)},GO=['pointerup','touchend','click','keydown'],first=e=>{if(!e.target.closest?.('#sound'))sing()},arm=on=>GO.forEach(n=>on?addEventListener(n,first,{capture:true,passive:true}):removeEventListener(n,first,{capture:true}));
  const sing=()=>{if(quiet||want)return;if(document.hidden)return document.addEventListener('visibilitychange',sing,{once:true});song.volume=0;const p=song.play();if(p)p.then(()=>{if(quiet)return hush();arm(false);show(true);fx.start()}).catch(()=>arm(true))},hush=()=>{song.pause();fx.stop();show(false);arm(false)};
  snd.onclick=()=>{quiet=want;try{sessionStorage.setItem('quiet',quiet?'1':'0')}catch(e){}quiet?hush():sing()};sing();
  document.addEventListener('visibilitychange',()=>{if(document.hidden){song.pause();fx.stop()}else if(want){song.play().catch(()=>{});fx.start()}});
  let now=null,litT=0,lit=0,flagT=0,flag=0,dawn=0,s=0,shrine=0,wait=0,left=false,armed=true;const lamps=Array(7).fill(0),m={x:0,y:0,sx:0,sy:0,px:0,py:-9,f:0};
  let hand=9,mouse=false,touched=false,follow=0;
  const kindle=()=>{if(!S.dive())return;follow=1;sing();root.classList.add('lit');fx.flame()};$('#light').onclick=kindle;
  // touch the lamp and it is lit; touch the water and it answers
  const wick=()=>{const v=now&&now[0]==='river'&&now[1];if(!v)return 9;const a=W.project(0,0,.08,v);return Math.hypot((a[0]-m.px)*vw/vh,a[1]-m.py)};
  addEventListener('click',e=>{if(e.target.closest('button,a')||s>.4||litT)return;pt(e);if(wick()<.24)kindle()});
  addEventListener('pointerdown',e=>{pt(e);touched=true;hand=0;if(now&&now[0]==='river'&&!e.target.closest('button,a')){const d=S.water(m.px,m.py,now[1]);if(d<9){const w=W.place(m.px,m.py,d,now[1]);S.ring(w[0],w[1],1);fx.drop&&fx.drop()}}},{passive:true});
  addEventListener('pointermove',e=>{if(e.pointerType==='mouse'){mouse=touched=true;hand=0;document.body.style.cursor=!litT&&s<.4&&wick()<.24?'pointer':''}},{passive:true});addEventListener('touchmove',()=>{hand=0},{passive:true});
  /* the way on: always in sight, it calls louder when the page rests, and it walks to the next place when it is touched */
  const down=$('#down'),STOPS=[1.42,2.2,2.72,3.15,3.27,3.39,3.51,3.63,3.75,3.88,4.5,5.5,6.45,7.97];let rest=0,was=-1;down.onclick=()=>{if(S.phase!=='lit'&&!litT)return kindle();const to=STOPS.find(k=>k>toS(scrollY)+.04);if(to)go(to)};
  const beckon=dt=>{rest=Math.abs(scrollY-was)>2||ride||follow?0:rest+dt;was=scrollY;down.classList.toggle('on',s<7.5&&(s>.3||!litT&&t>2.5));down.classList.toggle('call',rest>(s<.3?6:3.5))};
  $('#flag').onclick=e=>{flagT=1;fx.bell(7,1.2);e.currentTarget.textContent=SAY[lang].up;e.currentTarget.disabled=true};
  $('#again').onclick=()=>{flagT=0;const b=$('#flag');b.disabled=false;b.textContent=SAY[lang].raise;fresh=true;go(0)};
  const leave=()=>{if(left)return;left=true;root.classList.add('leaving');setTimeout(()=>location.href=open_.href,still?50:850)};open_.onclick=e=>{e.preventDefault();leave()};
  // coming back from the invitation must not throw the visitor straight into it again
  addEventListener('pageshow',e=>{if(e.persisted){left=false;armed=false;wait=0;root.classList.remove('leaving')}});
  const LS=i=>3.1+i*.122;teach.forEach((d,i)=>{const b=document.createElement('button');b.textContent=b.ariaLabel=d.firstElementChild.textContent;b.onclick=()=>go(LS(i)+.05);nav.append(b)});
  const pt=e=>{m.x=m.px=e.clientX/innerWidth*2-1;m.y=e.clientY/innerHeight*2-1;m.py=-m.y};addEventListener('pointermove',e=>{pt(e);m.f=1},{passive:true});addEventListener('pointerdown',e=>{pt(e);m.f=1.8},{passive:true});
  // touch screens: the picture leans with the finger, then with the phone itself where that is allowed
  addEventListener('touchmove',e=>{const q=e.touches[0];pt(q);m.f=1.4},{passive:true});addEventListener('deviceorientation',e=>{if(e.gamma!=null){m.x=clamp(e.gamma/28,-1,1);m.y=clamp((e.beta-48)/34,-1,1)}},{passive:true});
  /* equal lights: every one starts at its own height */
  const E=[];{let q=31;const r=()=>(q=q*48271%2147483647)/2147483647;for(let i=0;i<(coarse?120:170);i++){const b=Math.pow(r(),1.7);E.push({x:(r()*2-1)*10.2,y:mix(-119,-65,b),h:.6+Math.pow(r(),1.2)*15,s:r(),d:0,v:0})}}
  const lights=[];function field(o,dt,v){const eq=ss(4.3,4.68,s),al=ss(4.02,4.2,s)*(1-ss(5.62,5.9,s)*.85)*mix(1,.58,eq),down=ss(4.95,5.3,s);lights.length=0;for(const e of E){const k=ss(0,1,eq*1.5-e.s*.5),lev=mix(.75,.1,down),z=mix(e.h+Math.sin(o.t*.5+e.s*30)*.3,lev+Math.sin(o.t*.8+e.x*.4+e.y*.2)*.04,k);
      if(m.f>0&&s<5.05){const p=W.project(e.x,e.y,z+e.d-.72,v),d=Math.hypot((p[0]-m.px)*vw/vh,(p[1]-m.py)*1.15);if(d<.36)e.v+=m.f*(1-d/.36)*dt*120}e.v+=(-e.d*9-e.v*2.4)*dt;e.d+=e.v*dt;const H=Math.max(.1,z+e.d),S=mix(1.05,.95,down),q=Math.min(1,Math.pow(17/(e.y+127),.8));lights.push([e.x,e.y,H-.72,S,al*q,e.s,2],[e.x,e.y,-H-.72,S*1.15,al*.7*q,e.s,3])}return lights}
  const damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt));let last=performance.now(),t=0,act=-2,ready=false,slow=0,n=0,want2='';
  const ORDER=['river','baba','seven','jnight','jait','mahal','card'];const at=()=>s<1.95?0:s<3?1:s<4?2:s<5?3:s<6?4:s<7?5:6;
  let stock=-1;function load(){const i=at();if(i===stock)return;stock=i;W.keep(ORDER.slice(Math.max(0,i-1),i+3));W.need(ORDER[i]).then(()=>{if(stock===i)ORDER.slice(i+1,i+3).reduce((p,k)=>p.then(()=>stock===i&&W.need(k)),Promise.resolve())})}
  /* air: mist on the water, fireflies, incense and dust */
  const A=[];{let q=77;const r=()=>(q=q*48271%2147483647)/2147483647;for(let i=0;i<64;i++)A.push([r(),r(),r(),r()])}
  const air={river:(t,k)=>{const o=[];for(let i=0;i<9;i++){const a=A[i];o.push([mix(-7,8,(a[0]+t*.004)%1),mix(3.5,8.5,a[1]),.28+a[2]*.25,1.6+a[3]*1.5,.5,a[2],4])}for(let i=9;i<44;i++){const a=A[i];o.push([mix(-6,7,a[0])+Math.sin(t*.4+a[3]*50)*.5,mix(1.5,11,a[1])+Math.cos(t*.33+a[2]*40)*.4,.25+a[2]*1.9+Math.sin(t*.7+a[3]*90)*.2,.13,Math.pow(.5+.5*Math.sin(t*(1+a[3]*1.4)+a[0]*80),3)*k,a[3],5])}return o},
    seven:(t,k)=>{const o=[];for(let i=0;i<8;i++){const a=A[i];o.push([mix(-5,5,(a[0]+t*.005)%1),mix(2.4,6.6,a[1]),.2+a[2]*.2,1.3+a[3]*1.2,.42,a[2],4])}for(let i=9;i<30;i++){const a=A[i];o.push([mix(-4,4,a[0])+Math.sin(t*.4+a[3]*50)*.5,mix(2,10,a[1]),.25+a[2]*1.7,.12,Math.pow(.5+.5*Math.sin(t*(1+a[3]*1.4)+a[0]*80),3)*k,a[3],5])}return o},
    baba:(t,k)=>{const o=[];for(const X of[-1.62,1.62])for(let i=0;i<9;i++){const p=(i/9+t*.05)%1;o.push([X+Math.sin(p*5+t*.5+X)*.09*p*2,-1.0+Math.cos(p*4+t*.3)*.05,.72+p*2.3,.09+p*.5,.55*Math.sin(p*3.14)*k,(i*.37)%1,4])}for(let i=0;i<40;i++){const a=A[i];o.push([mix(-1.6,1.6,a[0])+Math.sin(t*.2+a[3]*30)*.2,mix(-2.6,-.6,a[1]),(a[2]*3.4+t*.035*(1+a[3]))%3.4+.4,.018+a[3]*.012,.5*k*(.5+.5*Math.sin(t*.9+a[0]*50)),a[3],5])}return o},
    jnight:(t,k)=>{const o=[];for(let i=0;i<10;i++){const a=A[i];o.push([mix(-46,46,(a[0]+t*.003)%1),mix(-64,-44,a[1]),.6+a[2]*1.6,9+a[3]*8,.34*k,a[2],4])}return o},
    mahal:(t,k)=>{const o=[];for(let i=0;i<34;i++){const a=A[i];o.push([mix(-8,8,a[0])+Math.sin(t*.3+a[3]*30)*.4,mix(-24,-5,a[1]),(a[2]*7+t*.12*(1+a[3]))%7+.2,.09,.45*k*(.5+.5*Math.sin(t*.8+a[0]*50)),a[3],5])}return o},
    card:(t,k)=>{const o=[];for(let i=0;i<30;i++){const a=A[i];o.push([mix(-.9,.9,a[0])+Math.sin(t*.25+a[3]*30)*.05,mix(-.9,.5,a[1]),(a[2]*1.4+t*.02*(1+a[3]))%1.4,.010+a[3]*.012,.5*k*(.5+.5*Math.sin(t*.9+a[0]*50)),a[3],5])}return o}};
  function step(dt){if(ride&&ride.at!=null&&Math.abs(scrollY-ride.at)>40)ride=null;if(ride){ride.t+=dt/ride.d;const k=clamp(ride.t),e=k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;ride.at=mix(ride.a,ride.b,e);scrollTo(0,ride.at);if(k>=1)ride=null}
    hand+=dt;beckon(dt);const g=toS(scrollY);if(follow&&S.phase==='lit'&&S.rise>2.7){follow=0;if(g<.2){go(1.42,6.5);root.classList.add('off')}}if(!ride&&s<.2||s>.6)root.classList.remove('off');
    if(fresh&&s<.12&&!ride){fresh=false;litT=lit=0;S.reset();root.classList.remove('lit');lamps.fill(0)}s=still?g:damp(s,g,4,dt);if(g>.25&&!fresh&&!litT){litT=1;S.skip();root.classList.add('lit')}lit=damp(lit,litT,.9,dt);const a=s<3.04||s>4?-1:Math.min(6,Math.floor((s-LS(0)+.03)/.122));for(let i=0;i<7;i++)lamps[i]=damp(lamps[i],s>=4||a>=i?1:0,3.2,dt);if(a!==act){if(a>act&&a>=0){fx.bell(a);fx.flame()}act=a;teach.forEach((d,i)=>d.classList.toggle('now',i===Math.max(0,a)))}
    flag=damp(flag,Math.max(flagT,ss(5.72,5.9,s)),.8,dt);dawn=damp(dawn,flag>.35&&s>5?1:s<5?0:dawn,.85,dt);m.f=Math.max(0,m.f-dt*1.6);wind+=clamp(m.x-m.lx||0,-.2,.2)*.12;m.lx=m.x;const k=still?0:1;m.sx=damp(m.sx,(m.x+Math.sin(t*.33)*.34)*k,2.2,dt);m.sy=damp(m.sy,(m.y+Math.sin(t*.47+1)*.22)*k,2.2,dt);intro=still?1:Math.min(1,intro+dt/5);
    if(now){if(S.step(dt,now[0],now[1],{t,s,m,act:a,flag,dawn,hand,mouse,touched})){litT=1;fx.flame();[0,2,4,7].forEach((n,i)=>fx.bell(n,1-i*.17,i*.42))}glow(dt)}
    if(want)fx.set(s<2?1-.6*ss(1.2,2,s):s<3?.12:s<5?.9:s<6?.6:.35,s<2?1:s<3?.25:s<5?.8:.8*(1-dawn),s>5&&s<6?1:.3);
    // the invitation opens by itself once the journey is complete
    if(g<7.5)armed=true;const end=armed&&!left&&g>7.93&&s>7.8;wait=end?wait+dt/2.6:Math.max(0,wait-dt*2);open_.style.setProperty('--p',clamp(wait));if(wait>=1)leave()}
  const wave=()=>{const g=S.wave,k=S.rise;if(S.phase!=='lit')return[0,0,.001,0,.30];return k>8||still?[0,0,99,0,1]:[0,0,g,1.5*Math.exp(-k*.75)*ss(0,.12,k),mix(.30,1,ss(2.2,6,k))]};
  /* petals on the air: they turn as they fall, catch the light as they pass it, and give way to the hand */
  const BOX={river:[-1.1,1.3,-.75,2.6,1.5,.021],mahal:[-3.2,3.2,-29,-20,4.2,.05],card:[-.8,.8,-1.35,.4,1.35,.0125]};let wind=0;
  function petals(k,v,L){const b=BOX[k],o=[],n=k==='river'?15:26;for(let i=0;i<n;i++){const a=A[i+20],sp=.045+a[3]*.05,z=b[4]*(1-((a[2]+t*sp)%1)),x=mix(b[0],b[1],(((a[0]+Math.sin(t*(.3+a[3]*.4)+a[1]*20)*.07+wind*(.4+a[2])+t*.006)%1)+1)%1),y=mix(b[2],b[3],a[1])+Math.cos(t*.4+a[0]*30)*.05*(b[3]-b[2])*.3;let l=k==='river'?(S.phase==='lit'?.5:.2):.62;if(L){const d=Math.hypot(x-L.p[0],y-L.p[1],z-L.p[2])/L.r;l+=1.5*L.l/Math.pow(1+d*d*2,1.5)}o.push([x,y,z+.02,b[5]*(.75+a[3]*.6)*ss(0,.10,z/b[4]),l,a[3],6])}return o}
  /* the title warms as the light goes by */
  let LT,box;const words_=l=>{LT=[...document.querySelectorAll('h1 .c')].map((e,i)=>({e,i,g:0,o:-1,x:0,y:0}));box=0;[...nav.children].forEach((b,i)=>b.textContent=b.ariaLabel=teach[i].firstElementChild.textContent);if(guest)$('#dear').textContent=SAY[l].to(guest);const f=$('#flag');f.textContent=f.disabled?SAY[l].up:SAY[l].raise;W.tongue(l)};told.push(words_);words_(lang);
  function glow(dt){if(s>.5)return;if((box-=dt)<0){box=.6;for(const q of LT){const r=q.e.getBoundingClientRect();q.x=(r.left+r.width/2)/vw*2-1;q.y=1-(r.top+r.height/2)/vh*2}}const e=S.phase==='lit'?Math.exp(-Math.pow((S.rise-.35-0)/.8,2))*1.0:0;for(const q of LT){const d=Math.hypot((q.x-S.p.x)*vw/vh,q.y-S.p.y),w=Math.max(e,S.p.l*Math.exp(-d*d*16));q.g=damp(q.g,w,w>q.g?9:1.7,dt);if(Math.abs(q.g-q.o)>.012){q.o=q.g;q.e.style.setProperty('--g',q.g.toFixed(3))}}}
  function paint(){const sway=[m.sx,m.sy],b={t,sway};W.begin();let ok=true;now=null;const D=(k,o)=>{if(!W.J[k]){ok=false;return}const v=W.view(k,o.u||0,sway,o.zoom);if(!now||(o.alpha??1)>.5)now=[k,v];const q=S.draw(k,v),l=o.lights?o.lights.slice():[];l.push(...q.list);if(o.petals)l.push(...petals(k,v,q.light));const r=W.scene(k,{...b,...o,lights:l,spark:q.light});ok=ok&&r;return r};
    const x=(a,b)=>ss(a,b,s);
    if(s<2.1)D('river',{air:air.river(t,lit),u:x(.35,1.9)*.92+.0,lit:S.phase==='lit'?1:0,wave:wave(),rings:S.rings,petals:true,zoom:mix(1.34,1,1-Math.pow(1-intro,3)),amb:1,alpha:1-x(1.88,1.97)});
    if(s>1.96&&s<3){const r=x(2.4,2.62);D('baba',{air:air.baba(t,x(2.45,2.65)),u:x(2.05,3)*.82,lit:x(2.3,2.52),chain:true,amb:mix(.035,1,r),alpha:x(1.97,2.08)*(1-x(2.93,2.99))})}
    if(s>2.98&&s<4.16)D('seven',{air:air.seven(t,1),zoom:1+.05*x(3,4),u:.06*x(3,4),lamps,amb:1,alpha:x(2.99,3.09)});
    if(s>4&&s<5.99&&(dawn<.999||s<5.02)){const v=W.J.jnight&&W.view('jnight',x(4.1,5),sway);D('jnight',{air:air.jnight(t,1-dawn),u:x(4.1,5),alpha:x(4,4.14),lights:field(b,last_dt,v),flag,dawn:dawn})}
    if(s>5&&s<6.02&&dawn>.001)D('jait',{u:x(5.35,6.1),alpha:ss(0,1,dawn)*(1-x(5.93,6.01)),lights:s<5.9&&dawn<.98?field(b,0,W.view('jait',x(5.35,6.1),sway)).map(q=>{q=q.slice();q[4]*=1-dawn;return q}):null,flag,dawn});
    if(s>6&&s<7)D('mahal',{air:air.mahal(t,1),petals:true,u:x(6,7.1),alpha:x(6.01,6.12)*(1-x(6.9,6.98))});
    if(s>6.97)D('card',{air:air.card(t,1),petals:true,u:.82+.18*x(7,7.95),alpha:x(6.98,7.1),zoom:1+ss(0,1,wait)*.03+(left?.12:0)});
    return ok}
  let hold=false,last_dt=0,intro=0;
  function words(){let on=0,top=false;for(const x of says){const[a,b]=x.at,v=ss(a,a+.08,s)*(1-ss(b-.07,b,s));if(Math.abs(v-x.v)>.004||(v===0)!==(x.v===0)){x.v=v;x.e.classList.toggle('in',v>.12);x.e.style.opacity=v;x.e.style.visibility=v>.01?'visible':'hidden';x.e.style.setProperty('--in',1-v)}if(v>on){on=v;top=(vw/vh<1.25?/top|seven/:/seven/).test(x.e.className)}}
    const sh=$('#shade');sh.classList.toggle('t',top);sh.style.opacity=s<.5?0:on;const l=s>3.06&&s<3.97&&W.J.seven;nav.classList.toggle('on',!!l);if(l){const v=W.view('seven',.06*ss(3,4,s),[m.sx,m.sy],1+.05*ss(3,4,s));[...nav.children].forEach((b,i)=>{const f=W.J.seven.fl[i],p=W.project(f[0],f[1],f[2],v);b.style.transform=`translate(${Math.round((p[0]*.5+.5)*vw)}px,${Math.round((.5-p[1]*.5)*vh)}px)`})}}
  function tick(now){requestAnimationFrame(tick);if(document.hidden||hold){last=now;return}const dt=last_dt=Math.min(.1,(now-last)/1000);last=now;t+=dt;size();step(dt);load();const ok=paint();words();if(want&&song.volume<.5)song.volume=Math.min(.5,song.volume+dt*.2);
    if(!ready&&ok){ready=true;root.classList.add('on')}
    if(ready){slow=slow*.95+dt*.05;if(++n>80&&slow>.027&&dpr>.75){dpr=Math.max(.75,dpr*.8);vw=0;n=0;slow=0}}}
  window.__satnam={S,pause(){hold=true},run(sec,cb){for(let q=0;q<sec*30;q++){last_dt=1/30;t+=1/30;size();step(1/30);load();if(q%3===0||q>sec*30-2)paint();words()}W.gl.finish()},jump(v){ride=null;follow=0;scrollTo(0,toY(v));s=v},set(o){if('lit'in o)lit=litT=o.lit;if('flag'in o)flag=flagT=dawn=o.flag;if('armed'in o)armed=o.armed},get s(){return s}};
  await W.first('river');requestAnimationFrame(tick);
}
