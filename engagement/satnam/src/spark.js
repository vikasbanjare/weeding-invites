/* The one small light. It falls out of the dark, follows the hand, lights the lamp, then goes ahead through every scene.
   Position is kept on the screen (x,y in -1..1, D metres away) so it stays whole when one scene gives way to the next. */
import {clamp,ss,mix} from './photo.js';
const TL=74*Math.PI/180,CARD=[[-.33,.02],[.33,.02],[.33,.98],[-.33,.98]].map(([x,y])=>[x,y*Math.cos(TL)-.02,.012+y*Math.sin(TL)]);
export function createSpark(W,still){
  const p={x:.75,y:1.25,D:3.2,vx:0,vy:0,l:0,on:0},E=[],rings=[];let phase=still?'idle':'in',T=0,wave=0,rise=0,scene='',since=9,away=0,drop=0,q=7;const r=()=>(q=q*48271%2147483647)/2147483647;
  const ring=(x,y,a)=>{rings.push([x,y,0,a]);if(rings.length>6)rings.shift()};
  const water=(x,y,v)=>{const a=W.place(x,y,1,v),d=a.map((k,i)=>k-v.C[i]);return d[2]<-.02?-v.C[2]/d[2]:1e9};
  const throwEmbers=(w,n,k,up)=>{for(let i=0;i<n&&E.length<190;i++){const a=r()*6.283,b=Math.pow(r(),.6)*k;E.push({p:w.slice(),v:[Math.cos(a)*b*.55,Math.sin(a)*b*.4,up*(.35+r())],a:0,n:.7+r()*1.5,s:r(),k})}};
  /* where it wants to be */
  function target(name,v,o){const at=(x,y,z)=>{const a=W.project(x,y,z,v);return[a[0],a[1],Math.max(.2,a[2])]},{t,s,m}=o;
    if(name==='river'){const wick=at(0,0,.125);
      if(phase==='in'){const k=ss(0,1,T/3.3),a=1-k,X=a*a*a*.8+3*a*a*k*-.95+3*a*k*k*-.55+k*k*k*(wick[0]+.2),Y=a*a*a*1.25+3*a*a*k*.75+3*a*k*k*-.25+k*k*k*(wick[1]+.40);return[X,Y,mix(3.4,1.45,k),1,30]}
      if(phase==='dive')return[wick[0],wick[1],wick[2]-.03,1.2,70];
      if(phase==='idle'){if(o.hand<2.8||o.mouse){const D=Math.min(2.4,water(m.px,m.py,v)*.94);return[m.px,m.py,D,1.05,26]}return[wick[0]+.26*Math.sin(t*.7),wick[1]+.40+.07*Math.sin(t*1.33),1.45,1,7]}
      const k=ss(.3,1.7,s);return[wick[0]*(1-k)+.30*Math.sin(t*.5+s*2)+m.sx*.1,mix(.02,.16,k)+.05*Math.sin(t*1.1),mix(1.7,2.6,k),.8,6]}
    if(name==='baba'){const k=ss(2.42,2.62,s),a=-.9+t*mix(.7,.3,k)+m.sx*.6,R=mix(1.0,1.26,k);return[...at(Math.cos(a)*R,-.62,1.72+Math.sin(a)*R),mix(1.2,.32,k),9]}
    if(name==='seven'){const f=v.sc.fl[Math.max(0,o.act)];return[...at(f[0],f[1],f[2]+(o.act<0?.7:.34)+.03*Math.sin(t*2)),.75,16]}
    if(name==='jnight'){if(o.flag>.03){const h=at(0,-2,86);return[h[0],Math.min(h[1],.9),h[2],1.3,10]}return[.34*Math.sin(t*.37),.34+.08*Math.sin(t*.6),34,.8,5]}
    if(name==='jait'){const h=at(0,-2,86);return[h[0],Math.min(h[1],.95),h[2],1.2*(1-o.dawn),10]}
    if(name==='mahal')return[mix(-.7,.62,ss(6.05,6.9,s))+.06*Math.sin(t),-.30+.09*Math.sin(t*.8+s*5),6,.65,6];
    const u=(t*.42)%4,i=Math.floor(u),A=CARD[i],B=CARD[(i+1)%4],f=ss(0,1,u-i);return[...at(...A.map((k,j)=>mix(k,B[j],f))),.75,22]}
  function step(dt,name,v,o){T+=dt;since+=dt;let hit=false;for(const g of rings)g[2]+=dt;while(rings.length&&rings[0][2]>5)rings.shift();
    if(phase==='in'&&(T>3.3||o.touched&&T>.9)){phase='idle'}
    if(name!==scene){scene=name;E.length=0}
    const[x,y,D,l,k]=target(name,v,o),c=2*Math.sqrt(k)*.82;
    if(still){p.x=x;p.y=y;p.D=D}else if(phase==='in'&&name==='river'){p.vx=(x-p.x)/Math.max(dt,.001);p.vy=(y-p.y)/Math.max(dt,.001);p.x=x;p.y=y;p.D=D}else for(let i=0;i<3;i++){const h=dt/3;p.vx+=((x-p.x)*k-p.vx*c)*h;p.vy+=((y-p.y)*k-p.vy*c)*h;p.x+=p.vx*h;p.y+=p.vy*h;p.D+=(D-p.D)*(1-Math.exp(-5*h))}
    let L=l;if(phase==='dive'&&(Math.hypot(p.x-x,p.y-y)<.035||T>1)){hit=true;phase='lit';T=0;wave=.01;rise=0}
    if(phase==='lit'){rise+=dt;if(name==='river')L*=ss(1.15,2.1,rise);if(rise<1.15&&name==='river'){p.x=x*.0+W.project(0,0,.2,v)[0];p.y=W.project(0,0,.2,v)[1];p.vx=p.vy=0}wave=Math.min(60,.15+Math.pow(rise,1.45)*2.1)}
    p.l+=(L-p.l)*(1-Math.exp(-(L<p.l?14:5)*dt));
    const w=W.place(p.x,p.y,p.D,v),sc=p.D;p.w=w;
    if(hit){const f=v.sc.fl[0],z=[f[0],f[1],f[2]+.05];throwEmbers(z,95,.55,.75);ring(0,0,1.05)}
    // it sheds embers, more when it moves; close to the water it leaves rings
    const sp=Math.hypot(p.vx,p.vy);if(!still){drop+=dt*(5+Math.min(sp,3)*26)*Math.min(1,p.l);while(drop>1){drop--;throwEmbers(w,1,.035*sc,.012*sc)}}
    if(name==='river'&&phase!=='lit'&&sp>.35&&w[2]<.3&&since>.2){since=0;ring(w[0],w[1],Math.min(.55,sp*.4))}
    for(let i=E.length;i--;){const e=E[i];e.a+=dt/e.n;if(e.a>=1){E.splice(i,1);continue}const g=e.k>.5?.42:.03*sc;e.v[0]+=Math.sin(e.s*40+e.a*9)*dt*.25*e.k;e.v[2]-=g*dt*(e.k>.5?1:.6);for(let j=0;j<3;j++){e.v[j]*=Math.exp(-1.1*dt);e.p[j]+=e.v[j]*dt}if(name==='river'&&e.p[2]<.01)e.a=1}
    return hit}
  /* sprites and light for the scene being drawn */
  const R={river:1.0,baba:.8,seven:.75,jnight:13,jait:13,mahal:3.4,card:.17};
  function draw(name,v){if(p.l<.01||name!==scene)return{list:embers(name,v)};const w=W.place(p.x,p.y,p.D,v),S=p.D*({card:.12,jnight:.17,jait:.15,mahal:.17,baba:.24}[name]||.34),o=embers(name,v);o.push([...w,S,p.l,name==='river'?1:0,7]);const h=v.sc.w;if(h&&w[2]>h[0])o.push([w[0],w[1],2*h[0]-w[2],S*.30,p.l*.8,.3,3]);return{list:o,light:{p:w,l:p.l*(name==='card'?1.3:name==='baba'?1.5:phase==='lit'&&name==='river'?.45:.95),r:R[name]}}}
  function embers(name,v){if(name!==scene)return[];return E.map(e=>[e.p[0],e.p[1],e.p[2],(e.k>.5?.011:.0062*p.D)*(1+.7*e.s),(1-e.a)*(.6+.4*Math.sin(e.a*30+e.s*60)),e.s,5])}
  return{step,draw,rings,ring,water,p,get phase(){return phase},get wave(){return wave},get rise(){return rise},
    dive(){if(phase==='in'||phase==='idle'){phase='dive';T=0;return true}},skip(){if(phase==='lit')return;phase='lit';T=0;rise=1;wave=1;},reset(){phase='idle';T=0;wave=0;rise=0}}}
