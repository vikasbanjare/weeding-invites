import {createWorld,clamp,ss,mix} from './world.js';
const $=q=>document.querySelector(q),root=document.documentElement,still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const LEN=[1,1.7,2.6,4.4,2.1,2.5,1.5],SUM=LEN.reduce((a,b)=>a+b),way=$('#way'),says=[...document.querySelectorAll('.say')].map(e=>({e,at:e.dataset.at.split(' ').map(Number),v:-1}));
const teach=[...$('#seven').children],nav=$('#lamps');history.scrollRestoration='manual';
let W;const coarse=matchMedia('(pointer:coarse)').matches,lo=coarse||(navigator.hardwareConcurrency||4)<=4;
try{const t=document.createElement('canvas').getContext('webgl2');if(!t)throw 0;W=createWorld({canvas:$('#world'),quality:lo?.6:1,portraitURL:'img/baba.webp'})}catch(e){root.classList.add('flat')}
if(W){
  let vw,vh,dpr=Math.min(devicePixelRatio||1,lo?1.6:1.75);
  const size=()=>{const w=innerWidth,h=$('#world').clientHeight;if(w===vw&&h===vh)return;vw=w;vh=h;W.size(w,h,dpr);way.style.height=(SUM*100)+'vh'};size();addEventListener('resize',size);
  const total=()=>root.scrollHeight-innerHeight,toS=y=>{let p=clamp(y/total())*SUM,i=0;while(i<6&&p>LEN[i]){p-=LEN[i];i++}return i+clamp(p/LEN[i])},toY=s=>{const i=Math.min(6,Math.floor(s));let p=0;for(let k=0;k<i;k++)p+=LEN[k];return(p+(s-i)*LEN[i])/SUM*total()};
  const go=s=>scrollTo({top:toY(s),behavior:still?'auto':'smooth'});
  // music starts only after a touch, and can always be stopped
  const song=$('#song'),snd=$('#sound');let want=false;const play=on=>{want=on;snd.setAttribute('aria-pressed',on);if(on){song.volume=0;song.play().catch(()=>play(false))}else song.pause()};snd.onclick=()=>play(!want);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)song.pause();else if(want)song.play().catch(()=>{})});
  let litT=0,lit=0,flagT=0,flag=0,day=0,s=0,equal=0,settle=0;const lamps=Array(7).fill(0),m={x:0,y:0,sx:0,sy:0,px:0,py:-9,f:0};
  $('#light').onclick=()=>{litT=1;play(true);setTimeout(()=>go(1.3),still?0:1500)};
  $('#flag').onclick=e=>{flagT=1;e.currentTarget.textContent='The flag is flying';e.currentTarget.disabled=true};
  $('#again').onclick=()=>{flagT=0;const b=$('#flag');b.disabled=false;b.textContent='Raise the white flag';go(0)};
  const LS=i=>3.1+i*.122;teach.forEach((d,i)=>{const b=document.createElement('button');b.textContent=b.ariaLabel=d.firstElementChild.textContent;b.onclick=()=>go(LS(i)+.05);nav.append(b)});
  addEventListener('pointermove',e=>{m.x=e.clientX/innerWidth*2-1;m.y=e.clientY/innerHeight*2-1;m.px=m.x;m.py=-m.y;m.f=1},{passive:true});addEventListener('pointerdown',e=>{m.px=e.clientX/innerWidth*2-1;m.py=1-e.clientY/innerHeight*2;m.f=1.8},{passive:true});
  let last=performance.now(),t=0,slow=0,n=0,act=-2,ready=false;
  const damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt));
  function state(dt){const target=toS(scrollY);s=still?target:damp(s,target,4.2,dt);if(target>.2)litT=1;
    lit=damp(lit,litT,1.7,dt);const a=s<3.03||s>4?-1:Math.min(6,Math.floor((s-LS(0)+.03)/.122));for(let i=0;i<7;i++)lamps[i]=damp(lamps[i],s>=4||a>=i?1:0,5,dt);
    if(a!==act){act=a;teach.forEach((d,i)=>d.classList.toggle('now',i===Math.max(0,a)))}
    flag=damp(flag,Math.max(flagT,ss(5.74,5.94,s)),.75,dt);day=ss(4.5,5.3,s)*.24+flag*.56*ss(4.9,5.2,s);
    m.f=Math.max(0,m.f-dt*1.6);W.push(m.px,m.py,s>4.1&&s<5.1?m.f:0,Math.min(dt,.033));m.sx=damp(m.sx,coarse||still?0:m.x,2,dt);m.sy=damp(m.sy,coarse||still?0:m.y,2,dt);
    return{t,s,lit,lamps,form:ss(2.12,2.46,s),show:ss(2.42,2.6,s),fade:1-ss(2.88,3.02,s),equal:ss(4.28,4.7,s),settle:ss(4.95,5.35,s),flag,day,sway:[m.sx,m.sy]}}
  function words(){let on=0,top=false;for(const x of says){const[a,b]=x.at,v=ss(a,a+.1,s)*(1-ss(b-.08,b,s));if(Math.abs(v-x.v)>.004||(v===0)!==(x.v===0)){x.v=v;x.e.style.opacity=v;x.e.style.visibility=v>.01?'visible':'hidden';x.e.style.setProperty('--in',1-v)}if(v>on){on=v;top=x.e.classList.contains('top')}}
    const sh=$('#shade');sh.classList.toggle('t',top);sh.classList.toggle('z',s>6.15);sh.style.opacity=s<.5?0:on;const l=s>3.04&&s<3.97;nav.classList.toggle('on',l);if(l)[...nav.children].forEach((b,i)=>{const p=W.lampAt(i);b.style.transform=`translate(${p[0]}px,${p[1]}px)`})}
  function tick(now){requestAnimationFrame(tick);if(document.hidden){last=now;return}const dt=Math.min(.1,(now-last)/1000);last=now;t+=dt;size();W.draw(state(dt));words();if(want&&song.volume<.5)song.volume=Math.min(.5,song.volume+dt*.2);
    if(!ready&&++n>2){ready=true;root.classList.add('on')}
    // keep it smooth: soften resolution on slower phones instead of dropping frames
    if(ready&&dt<.1){slow=slow*.96+dt*.04;if(++n>90&&slow>.026&&dpr>.8){dpr=Math.max(.8,dpr*.82);vw=0;n=0;slow=0}}}
  window.__satnam={jump(v){scrollTo(0,toY(v));s=v},set(o){if('lit'in o)lit=litT=o.lit;if('flag'in o)flag=flagT=o.flag}};
  W.ready.then(()=>requestAnimationFrame(tick),()=>requestAnimationFrame(tick));
}
