/* Living paintings: small feathered areas of each illustration are redrawn from the same picture with a gentle warp,
   so flames, water, flags and garlands move while the rest stays exactly as painted.
   [kind, x%, y%, w%, h%, strength] in picture coordinates; m = phone picture, w = wide picture */
const PAINT={
 mandap:{m:[['fire',45,73.6,10,8.2,1]],w:[['fire',47.4,61.5,5.2,9.5,1],['glow',50,67,16]]},
 sangeet:{m:[['swing',38.4,54.4,5.8,6.6,1],['swing',56.8,54.4,5.8,6.6,1.1],['glow',41.2,58.4,17],['glow',59.6,58.4,17],['glow',15,74,20],['glow',84,73,24]],w:[['swing',44.2,37,3.6,8.4,1],['swing',52.3,37,3.6,8.4,1.1],['glow',46.1,42,9],['glow',54,42,9],['glow',5.9,74,12],['glow',94.2,73,12],['glow',20.6,64,9],['glow',79,64,9],['glow',34.6,66,9],['glow',64,65,11]]},
 haldi:{m:[['swing',1.5,0,9.5,55.5,.8],['swing',89,0,9.5,55.5,.9]],w:[['swing',.6,0,5.2,58,1],['swing',4.9,0,6.4,52,.9],['swing',9.9,0,5.8,39.5,1],['swing',19,0,4.4,34,1],['swing',23.4,0,4.8,26,.9],['swing',94.3,0,5.2,58,1],['swing',89,0,6.4,52,.9],['swing',84.2,0,5.8,39.5,1],['swing',76.6,0,4.4,34,1],['swing',71.6,0,4.8,26,.9]]},
 baraat:{m:[['fire',1.6,71.2,6.2,4.6,1],['fire',8.6,68.8,5.4,4,1],['fire',86.2,68.8,5.4,4,1],['fire',92.6,71.2,6.2,4.6,1],['glow',4.7,73.5,22],['glow',95.5,73.5,22],['glow',11,70.6,15],['glow',89,70.6,15]],w:[['fire',12.4,66.2,3.2,7.8,1],['fire',23.7,65.6,2.8,5.4,1],['fire',29,66.2,3,6.4,1],['fire',69,66.2,3,7,1],['fire',74.1,66.4,2.7,5.2,1],['fire',84.4,66.6,3.2,7.4,1],['glow',14,70,11],['glow',30.5,69,10],['glow',70.4,70,10],['glow',86,70.5,11],['swing',19.6,38,2.8,14,.7]]},
 reception:{m:[['water',16,82,68,8.6,1],['glow',50,69,34]],w:[['water',36,80,28,12.5,1],['glow',50,68,16]]},
 dham:{m:[['flag',50.6,42.6,5.4,3.4,1],['water',52,89,47,10,1]],w:[['flag',50.3,18.2,3.2,4.2,1],['water',62,88,26,10.5,.8]]},
 cover:{w:[['flag',53.7,53.2,3.8,5,1],['flag',4.9,56,3.4,4.6,1],['flag',62.6,62.2,3.2,4.2,1],['flag',86.6,66.8,3.2,4.2,1]]}};
const Paint=(()=>{const all=[];
 function mount(el,name){const wide=()=>el.clientWidth>el.clientHeight*.86,p={el,name,live:true};
  function build(){const k=wide()?'w':'m';if(name==='cover'&&k==='m'){el.innerHTML='';p.k='';p.img=null;p.cv=[];p.ready=Promise.resolve();return}if(p.k===k&&p.img){fit();return}p.k=k;el.innerHTML='<div class="plate"><img alt=""></div>';p.plate=el.firstChild;p.img=p.plate.firstChild;p.img.src=`art/paint/${name}-${k}.webp`;p.cv=[];
   for(const q of(PAINT[name]||{})[k]||[]){if(q[0]==='glow'){const g=document.createElement('i');g.className='glow';g.style.cssText=`left:${q[1]}%;top:${q[2]}%;width:${q[3]}%`;p.plate.appendChild(g);p.cv.push({g,s:q[1]*7+q[2]});continue}
    const c=document.createElement('canvas');c.className='warp '+q[0];c.style.cssText=`left:${q[1]}%;top:${q[2]}%;width:${q[3]}%;height:${q[4]}%`;p.plate.appendChild(c);p.cv.push({c,q,s:q[1]*3.1+q[2]})}
   p.ready=p.img.decode().catch(()=>{}).then(()=>{fit();draw1(p,0)})}
  function fit(){if(!p.img||!p.img.naturalWidth)return;const W=el.clientWidth,H=el.clientHeight,r=p.img.naturalWidth/p.img.naturalHeight,w=Math.max(W,H*r);p.plate.style.width=w+'px';p.plate.style.height=w/r+'px'}
  build();new ResizeObserver(build).observe(el);p.done=()=>p.ready;all.push(p);return p}
 function draw1(p,t){const I=p.img;if(!I||!I.naturalWidth)return;const W=I.naturalWidth,H=I.naturalHeight;
  for(const o of p.cv){if(o.g){o.g.style.opacity=(.5+.16*Math.sin(t*2.3+o.s)+.1*Math.sin(t*5.7+o.s*2)+.05*Math.sin(t*11+o.s)).toFixed(3);continue}
   const [k,x,y,w,h,a]=o.q,sx=x*W/100,sy=y*H/100,sw=w*W/100,sh=h*H/100,c=o.c;if(c.width!==Math.round(sw)){c.width=Math.round(sw);c.height=Math.round(sh);o.x=c.getContext('2d')}const g=o.x,cw=c.width,ch=c.height,st=2;
   g.drawImage(I,sx,sy,sw,sh,0,0,cw,ch);
   if(k==='flag'){for(let i=0;i<cw;i+=st){const u=i/cw,d=Math.sin(u*7-t*4.2+o.s)*u*ch*.075*a;g.clearRect(i,0,st,ch);g.drawImage(I,sx+i,sy,st,sh,i,d,st,ch)}continue}
   for(let j=0;j<ch;j+=st){const v=j/ch;let d=0,s=1;
    if(k==='fire'){const b=Math.pow(1-v,1.25);d=(Math.sin(t*6.1+v*6+o.s)*.6+Math.sin(t*10.7+v*11+o.s*2)*.4)*b*cw*.075*a}
    else if(k==='swing')d=Math.sin(t*1.15+o.s)*v*v*cw*.07*a;
    else d=(Math.sin(v*46-t*2.1)+Math.sin(v*23+t*1.3))*cw*.0024*a*(.4+v);
    g.drawImage(I,sx,sy+j,sw,st,d,j,cw,st)}
   if(k==='fire'){const m=Math.sin(t*7.3+o.s)*.5+.5;c.style.filter=`brightness(${(1+m*.09).toFixed(3)})`}}}
 const draw=t=>{for(const p of all)if(p.live)draw1(p,t)};
 return{mount,draw,all}})();
