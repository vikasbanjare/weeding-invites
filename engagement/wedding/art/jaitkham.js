/* Girodhpuri Dham Jaitkham: an all-vector, animated twilight scene. Usage: el.innerHTML = jaitkhamScene() */
function jaitkhamScene(){
  let seed=5;const R=()=>((seed=(seed*16807)%2147483647)/2147483647),rr=(a,b)=>a+(b-a)*R(),f=n=>n.toFixed(1);
  // silhouette of the tower: radius at each height, read from the real building
  const K=[[0,62],[18,53],[42,38],[80,29],[125,30],[172,37],[215,52],[255,74],[295,102],[330,134]];
  const rad=y=>{for(let i=1;i<K.length;i++)if(y<=K[i][0]){const[a,b]=K[i-1],[c,d]=K[i],p=K[i-2]||K[i-1],q=K[i+1]||K[i],t=(y-a)/(c-a),h=c-a,
    m0=(d-p[1])/((c-p[0])||1)*h,m1=(q[1]-b)/((q[0]-a)||1)*h;return(2*t**3-3*t*t+1)*b+(t**3-2*t*t+t)*m0+(-2*t**3+3*t*t)*d+(t**3-t*t)*m1}return K[K.length-1][1]};
  const rib=(deg,back)=>{const a=deg*Math.PI/180,L=[],Q=[];
    for(let y=0;y<=330;y+=6){const r=rad(y),w=(y<14?y/14:1)*(.07+.035*(y/330)),dy=(back?-1:1)*Math.cos(a)*(4+10*y/330);
      L.push([r*Math.sin(a-w),y+dy]);Q.unshift([r*Math.sin(a+w)+(Math.abs(deg)>80?(deg>0?-1:1)*(3+y*.02):0),y+dy])}
    const P=[...L,...Q].map(p=>f(p[0])+' '+f(p[1])).join(' L');
    const e=(deg<0?L:[...Q].reverse()).map(p=>f(p[0])+' '+f(p[1])).join(' L');
    return `<path d="M${P}Z" fill="${back?'url(#jB)':deg<0?'url(#jL)':'url(#jR)'}" stroke="${back?'#9c7a78':'#b98f7c'}" stroke-width=".5"/>${back?'':`<path d="M${e}" fill="none" stroke="#fff" stroke-width="1" opacity=".85"/>`}`};
  const ring=(y,r,h,n,k)=>{let p='';for(let i=1;i<n;i++){const a=-Math.PI/2+Math.PI*i/n;p+=`<path d="M${f(r*Math.sin(a))} ${f(y+r*.13*Math.cos(a))}v${h}"/>`}
    return `<path d="M${-r+3} ${y+h} A${r-3} ${r*.13} 0 0 0 ${r-3} ${y+h} L${r*.72} ${y+h+7} A${r*.72} ${r*.1} 0 0 1 ${-r*.72} ${y+h+7}Z" fill="#7d4a55" opacity=".6"/>
    <path d="M${-r} ${y} A${r} ${r*.13} 0 0 0 ${r} ${y} V${y+h} A${r} ${r*.13} 0 0 1 ${-r} ${y+h}Z" fill="url(#jC)" stroke="#a98672" stroke-width=".5"/>
    <g stroke="#b79583" stroke-width=".45" opacity=".8">${p}</g><path d="M${-r} ${y} A${r} ${r*.13} 0 0 0 ${r} ${y}" fill="none" stroke="#fff" stroke-width="1.3"/>
    <path class="jg" style="--k:${k}" d="M${-r*.9} ${y+h+1} A${r*.9} ${r*.13} 0 0 0 ${r*.9} ${y+h+1}" fill="none" stroke="#ffd98a" stroke-width="2.4" stroke-linecap="round"/>`};
  const win=(y,k,w=5,h=9)=>[-1,0,1].map(i=>`<path class="jg" style="--k:${k}" d="M${i*11-w/2} ${y+h}V${y+w/2}a${w/2} ${w/2} 0 0 1 ${w} 0V${y+h}Z" fill="#ffcf73"/>`).join('');
  const tower=`<g>
    <ellipse cy="0" rx="60" ry="8" fill="#5b2a3b"/>${[-72,-44,-15,15,44,72].map(a=>rib(a,1)).join('')}
    <path d="M-20 22 L-22 150 L-30 250 L-44 334 H44 L30 250 L22 150 L20 22Z" fill="url(#jC)"/>
    ${[52,76,104,132,176,196].map((y,i)=>win(y,5-i*.7)).join('')}${[234,248].map(y=>win(y,1.4,6,10)).join('')}
    <path d="M-34 270 H34 V334 H-34Z" fill="#6b3a42"/>${[-24,-8,8,24].map(x=>`<rect class="jg" style="--k:.4" x="${x-5}" y="284" width="10" height="26" rx="5" fill="#ffc968"/>`).join('')}
    ${ring(30,30,5,12,5.4)}${ring(66,33,6,14,4.6)}${ring(150,37,8,16,3.2)}${ring(206,51,9,22,2)}${ring(260,76,11,30,.9)}
    ${[-88,88,-58,58,-31,31].map(a=>rib(a,0)).join('')}
    <path d="M-9 24 V-8 a9 7 0 0 1 18 0 V24Z" fill="url(#jC)" stroke="#b98f7c" stroke-width=".5"/><path class="jg" style="--k:6" d="M-4 12V-2a4 4 0 0 1 8 0V12Z" fill="#ffd98a"/>
    <path d="M0 -14 V-62" stroke="#f1d08a" stroke-width="1.8"/><circle cy="-63" r="2.4" fill="#ffe3a3"/>
    <path class="jflag" fill="#fff" stroke="#e8d6b2" stroke-width=".6" d="M1 -60 C12 -64 22 -55 36 -59 V-37 C22 -33 12 -42 1 -38Z"><animate attributeName="d" dur="2.6s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".4 0 .6 1;.4 0 .6 1" values="M1 -60 C12 -64 22 -55 36 -59 V-37 C22 -33 12 -42 1 -38Z;M1 -60 C12 -55 23 -65 35 -57 V-35 C23 -43 12 -33 1 -38Z;M1 -60 C12 -64 22 -55 36 -59 V-37 C22 -33 12 -42 1 -38Z"/></path>
    ${[-1,1].map(s=>`<g transform="scale(${s} 1)"><path d="M58 322 Q104 300 168 324 L168 328 Q104 310 58 330Z" fill="url(#jC)" stroke="#b98f7c" stroke-width=".5"/>${[92,118,144,162].map(x=>`<path d="M${x} 318V344" stroke="#f4e6da" stroke-width="2.4"/>`).join('')}<rect class="jg" style="--k:.2" x="74" y="326" width="92" height="18" fill="url(#jp)"/></g>`).join('')}
    <path d="M-44 344 V322 Q0 296 44 322 V344Z" fill="url(#jC)" stroke="#b98f7c" stroke-width=".6"/><path class="jg" style="--k:0" d="M-30 344V326Q0 308 30 326V344Z" fill="#ffc45f"/><path d="M-18 344V322M-6 344V318M6 344V318M18 344V322" stroke="#7d4a35" stroke-width="1"/>
    ${[0,1,2,3].map(i=>`<rect x="${-176-i*9}" y="${344+i*5}" width="${352+i*18}" height="5.4" fill="${i%2?'#cda88f':'#ecd3bd'}"/>`).join('')}</g>`;
  let stars='';for(let i=0;i<120;i++)stars+=`<circle class="jt" style="animation-delay:${f(-rr(0,5))}s" cx="${f(rr(-560,1040))}" cy="${f(rr(-30,330))}" r="${f(rr(.5,1.5))}" fill="#fff3d6"/>`;
  let rays='';for(let i=0;i<36;i++)rays+=`<path d="M0 0L-7 -330H7Z" transform="rotate(${i*10})" opacity="${i%2?.12:.24}"/>`;
  const cloud=(x,y,s,c,o)=>`<g transform="translate(${x} ${y}) scale(${s})" opacity="${o}"><path d="M-90 10 C-96 -4 -74 -14 -62 -6 C-58 -26 -26 -30 -16 -12 C-4 -26 26 -22 28 -4 C44 -14 70 -6 70 6 C88 4 96 12 88 16 H-84 C-90 16 -92 14 -90 10Z" fill="${c}"/><path d="M-70 2 C-62 -6 -50 -2 -50 5 M-30 -10 C-20 -14 -10 -6 -14 2 M10 -8 C22 -10 28 -2 22 5 M50 0 C58 -4 66 0 64 7" fill="none" stroke="#fff1d0" stroke-width="1.2" opacity=".6" stroke-linecap="round"/></g>`;
  const wing=(a,b)=>`M0 0 C-5 ${a} -12 ${a} -18 ${b} C-11 ${a+3} -5 ${a+4} 0 3 C5 ${a+4} 11 ${a+3} 18 ${b} C12 ${a} 5 ${a} 0 0Z`;
  const bird=(x,y,s,d)=>`<g transform="translate(${x} ${y}) scale(${s})"><path fill="#fff7e6" d="${wing(-7,-3)}"><animate attributeName="d" dur="${d}s" repeatCount="indefinite" values="${wing(-8,-6)};${wing(2,8)};${wing(-8,-6)}"/></path></g>`;
  const tree=(x,s,c)=>{let o='';for(let i=0;i<14;i++)o+=`<ellipse cx="${f(rr(-24,24))}" cy="${f(rr(-62,-26))}" rx="${f(rr(9,16))}" ry="${f(rr(8,13))}"/>`;return `<g transform="translate(${x} 672) scale(${s})" fill="${c}"><path d="M-2.5 0L-1.5 -34H1.5L2.5 0Z"/>${o}</g>`};
  const diya=(x,y,s,i)=>`<g transform="translate(${x} ${y}) scale(${s})"><circle class="jh" style="animation-delay:${-i*.37}s" cy="-9" r="17" fill="url(#jd)"/><path d="M-9 0 Q0 9 9 0 Q4 -3 0 -2 Q-4 -3 -9 0Z" fill="#a8562a" stroke="#f0c070" stroke-width=".7"/><path class="jf" style="animation-delay:${-i*.29}s" d="M0 -2 C-4 -7 -1 -11 0 -16 C1 -11 4 -7 0 -2Z" fill="#fff0b0"/></g>`;
  let sh='';for(let i=0;i<20;i++){const y=722+i*7;sh+=`<path class="js" style="animation-delay:${f(-rr(0,4))}s" d="M${f(240-rr(20,110+i*4))} ${y}H${f(240+rr(20,110+i*4))}" stroke="#ffe0a0" stroke-width="${f(rr(.6,1.8))}" stroke-linecap="round"/>`}
  return `<svg class="jsvg" viewBox="-560 -40 1600 900" preserveAspectRatio="xMidYMax slice" role="img" aria-label="The Jaitkham at Girodhpuri Dham at dusk"><defs>
    <linearGradient id="jS" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2d0a26"/><stop offset=".34" stop-color="#5c1238"/><stop offset=".6" stop-color="#a83a4c"/><stop offset=".78" stop-color="#ea9a55"/><stop offset=".8" stop-color="#f6c179"/></linearGradient>
    <linearGradient id="jp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a2433" stop-opacity=".75"/><stop offset="1" stop-color="#ffc56a" stop-opacity=".75"/></linearGradient><radialGradient id="jry" cx="0" cy="0" r="330" gradientUnits="userSpaceOnUse"><stop offset=".3" stop-color="#ffe6b0"/><stop offset="1" stop-color="#ffe6b0" stop-opacity="0"/></radialGradient><radialGradient id="jsun"><stop offset="0" stop-color="#fff6d8"/><stop offset=".55" stop-color="#ffe09a"/><stop offset="1" stop-color="#f7b65c"/></radialGradient>
    <radialGradient id="jhalo"><stop offset="0" stop-color="#ffd98a" stop-opacity=".75"/><stop offset="1" stop-color="#ffb35c" stop-opacity="0"/></radialGradient>
    <radialGradient id="jd"><stop offset="0" stop-color="#ffd98a" stop-opacity=".85"/><stop offset="1" stop-color="#ffb35c" stop-opacity="0"/></radialGradient>
    <linearGradient id="jC" x1="0" x2="1"><stop offset="0" stop-color="#fff8ec"/><stop offset=".45" stop-color="#fffdf8"/><stop offset=".75" stop-color="#ecd6cb"/><stop offset="1" stop-color="#c49f9c"/></linearGradient>
    <linearGradient id="jL" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#f1e0d4"/></linearGradient><linearGradient id="jR" x1="0" x2="1"><stop offset="0" stop-color="#f9ece2"/><stop offset="1" stop-color="#cfaeaa"/></linearGradient>
    <linearGradient id="jB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9bfba"/><stop offset="1" stop-color="#b08d8f"/></linearGradient>
    <linearGradient id="jW" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c8664f"/><stop offset=".45" stop-color="#7b2042"/><stop offset="1" stop-color="#560b23"/></linearGradient>
    <linearGradient id="jm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset=".8" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="jM"><rect y="700" width="480" height="160" fill="url(#jm)"/></mask>
    <filter id="jr" x="-10%" width="120%"><feTurbulence type="fractalNoise" baseFrequency=".008 .09" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter></defs>
    <rect x="-560" y="-40" width="1600" height="900" fill="url(#jS)"/>${stars}
    <g class="jsunrise"><g transform="translate(240 430)"><g class="jspin" fill="url(#jry)">${rays}</g><circle r="190" fill="url(#jhalo)"/><circle r="104" fill="url(#jsun)"/><circle r="112" fill="none" stroke="#ffe6b0" stroke-width="1" stroke-dasharray="1 6" stroke-linecap="round"/></g></g>
    <g class="jdrift">${cloud(70,360,.9,'#c9606a',.75)}${cloud(420,300,.7,'#a8465c',.8)}${cloud(-330,250,1.3,'#a8465c',.8)}${cloud(860,230,1.4,'#c9606a',.7)}</g><g class="jdrift b">${cloud(400,520,1.05,'#ec9a72',.8)}${cloud(60,560,1.15,'#f0a878',.75)}${cloud(-260,500,1.6,'#ec9a72',.75)}${cloud(790,520,1.7,'#f0a878',.75)}</g>
    <g transform="translate(-560 0) scale(3.34 1)"><path d="M0 640 Q60 604 130 626 T270 612 T400 620 T480 606 V700 H0Z" fill="#8c3148" opacity=".6"/><path d="M0 660 Q90 634 190 652 T370 644 T480 652 V700 H0Z" fill="#5e1c33" opacity=".75"/></g>
    ${[-500,-380,-250,-120,620,760,890,1000].map((x,i)=>tree(x,1.1+i%3*.35,i%2?'#52383a':'#3d2a2c')).join('')}${tree(28,1.15,'#3d2a2c')}${tree(66,.85,'#52383a')}${tree(414,.9,'#52383a')}${tree(456,1.2,'#3d2a2c')}
    <g class="jbirds">${bird(0,0,1,1.1)}${bird(-34,14,.8,1.25)}${bird(-30,-18,.75,1)}${bird(-66,30,.65,1.3)}${bird(-62,-32,.6,1.15)}</g>
    <g class="jtower" transform="translate(240 308) scale(1.06)">${tower}</g>
    <rect x="-560" y="694" width="1600" height="8" fill="#e6c49c"/><rect x="-560" y="700" width="1600" height="160" fill="url(#jW)"/>
    <g mask="url(#jM)"><g filter="url(#jr)" opacity=".75"><g transform="translate(240 1092) scale(1.06 -1.06)" opacity=".8">${[-88,-58,-31,31,58,88].map(a=>rib(a,0)).join("")}<path d="M-20 22L-22 150L-30 250L-44 334H44L30 250L22 150L20 22Z" fill="#ffe9cf"/></g></g></g>${sh}
    ${[-520,-440,-360,-280,-200,-120,-40,24,72,120,168,312,360,408,456,520,600,680,760,840,920,1000].map((x,i)=>diya(x,694,.95,i)).join('')}<g class="jbob">${diya(96,768,1.15,3)}${diya(356,752,1,6)}${diya(300,806,1.3,1)}${diya(-140,776,1.2,4)}${diya(-330,800,1.4,2)}${diya(640,780,1.3,5)}${diya(850,806,1.5,3)}</g><g class="jbob b">${diya(160,812,1.25,5)}${diya(414,800,1.1,2)}${diya(44,826,1.35,7)}</g>
  </svg>`;
}
