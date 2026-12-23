// Paints the invite's floral clusters (white gold-veined blossoms, sage leaves, small blue florets)
// to transparent images. Run: node flowers.js <outDir>
const {chromium}=require('playwright');
let s=7;const R=()=>((s=(s*16807)%2147483647)/2147483647),rr=(a,b)=>a+(b-a)*R();
const defs=`<defs>
<radialGradient id="pt" cx=".5" cy="1" r="1.05"><stop offset="0" stop-color="#c9c48a"/><stop offset=".2" stop-color="#ece6c4"/><stop offset=".5" stop-color="#fdfaf0"/><stop offset=".85" stop-color="#ffffff"/><stop offset="1" stop-color="#efe6da"/></radialGradient>
<radialGradient id="pb" cx=".5" cy="1" r="1.05"><stop offset="0" stop-color="#b9b27a"/><stop offset=".35" stop-color="#e4dcc3"/><stop offset="1" stop-color="#f3ece0"/></radialGradient>
<linearGradient id="lf" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#4c5f3b"/><stop offset=".55" stop-color="#8a9b68"/><stop offset="1" stop-color="#c0c795"/></linearGradient>
<linearGradient id="lf2" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#6d7a4a"/><stop offset="1" stop-color="#d3cf9f"/></linearGradient>
<linearGradient id="go" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8d6420"/><stop offset=".5" stop-color="#e9c778"/><stop offset="1" stop-color="#a87a2c"/></linearGradient>
<radialGradient id="bl"><stop offset="0" stop-color="#e9edf2"/><stop offset="1" stop-color="#8ea3bd"/></radialGradient>
<filter id="sh" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="2" dy="5" stdDeviation="5" flood-color="#5a4526" flood-opacity=".34"/></filter>
<filter id="ps" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="1.5" stdDeviation="2" flood-color="#6b5a35" flood-opacity=".3"/></filter></defs>`;
const petal=(L,W,fill)=>{const j=()=>rr(-.05,.05)*W;const w=W/2;
  const d=`M0 0 C${-w*.45} ${-L*.18} ${-w*1.12+j()} ${-L*.45} ${-w*.98} ${-L*.72} C${-w*.9} ${-L*.95+j()} ${-w*.4} ${-L*1.05} ${-w*.08} ${-L*.95} C${w*.05} ${-L*.92} ${w*.12} ${-L*.97} ${w*.2} ${-L*.99} C${w*.62} ${-L*1.03} ${w*.95} ${-L*.9+j()} ${w} ${-L*.7} C${w*1.1+j()} ${-L*.42} ${w*.42} ${-L*.18} 0 0Z`;
  let v='';for(const k of[-.62,-.36,-.12,.12,.36,.62]){const e=.86-Math.abs(k)*.22;v+=`<path d="M0 ${-L*.08} C${k*w*.3} ${-L*.3} ${k*w*1.0} ${-L*.5} ${k*w*1.08} ${-L*e}" stroke-width="${.9-Math.abs(k)*.5}"/>`}
  return `<g filter="url(#ps)"><path d="${d}" fill="${fill}" stroke="url(#go)" stroke-width="1.5"/><g fill="none" stroke="#c9a457" opacity=".6" stroke-linecap="round">${v}</g></g>`};
function bloom(x,y,r,rot=rr(0,72),sq=rr(.8,1)){let o='';const back=[0,1,2,3,4].map(i=>i*72+36),front=[0,2,4,1,3].map(i=>i*72);
  if(r>60)back.forEach(a=>o+=`<g transform="rotate(${a+rr(-6,6)})">${petal(r*.96,r*.8,'url(#pb)')}</g>`);
  front.forEach(a=>o+=`<g transform="rotate(${a+rr(-5,5)})">${petal(r*rr(.94,1.03),r*rr(.98,1.08),'url(#pt)')}</g>`);
  let st='';for(let i=0;i<22;i++){const a=rr(0,6.28),l=r*rr(.14,.3);st+=`<line x2="${Math.cos(a)*l}" y2="${Math.sin(a)*l}" stroke="#b58a35" stroke-width=".9"/><circle cx="${Math.cos(a)*l}" cy="${Math.sin(a)*l}" r="${r*.024+.7}" fill="${i%3?'#d9a93f':'#8d5f1c'}"/>`}
  return `<g filter="url(#sh)" transform="translate(${x} ${y}) rotate(${rr(-15,15)}) scale(1 ${sq}) rotate(${rot})">${o}<circle r="${r*.1}" fill="#8b9a4e"/>${st}</g>`}
function leaf(x,y,L,a,g){const w=L*.36;let v='';for(let i=1;i<6;i++){const t=-L*i/6.6;v+=`<path d="M0 ${t} Q${w*.3} ${t-L*.08} ${w*.62*(1-Math.abs(i-2.6)/6)} ${t-L*.13}"/><path d="M0 ${t} Q${-w*.3} ${t-L*.08} ${-w*.62*(1-Math.abs(i-2.6)/6)} ${t-L*.13}"/>`}
  return `<g filter="url(#ps)" transform="translate(${x} ${y}) rotate(${a})"><path d="M0 0 C${w} ${-L*.22} ${w*.95} ${-L*.68} 0 ${-L} C${-w*.95} ${-L*.68} ${-w} ${-L*.22} 0 0Z" fill="url(#${g||'lf'})" stroke="url(#go)" stroke-width="1.2"/><g fill="none" stroke="#dcc27c" stroke-width=".7" opacity=".8"><path d="M0 0V${-L*.94}" stroke-width="1.1"/>${v}</g></g>`}
function sprig(x,y,a,n,r){let o='';for(let i=0;i<n;i++){const t=i/n,q=rr(-1,1)*r*2.6*(1-t*.6),yy=-t*r*9-rr(0,r);o+=`<path d="M0 0Q${q*.2} ${yy*.6} ${q} ${yy}" stroke="#7b8653" stroke-width="1" fill="none"/>`+`<g transform="translate(${q} ${yy}) rotate(${rr(0,90)})">${[0,90,180,270].map(b=>`<ellipse cy="${-r*.55}" rx="${r*.42}" ry="${r*.55}" fill="url(#bl)" stroke="#c7a55c" stroke-width=".5" transform="rotate(${b})"/>`).join('')}<circle r="${r*.17}" fill="#e6c46d"/></g>`}
  return `<g filter="url(#ps)" transform="translate(${x} ${y}) rotate(${a})">${o}</g>`}
const bud=(x,y,r,a)=>`<g filter="url(#ps)" transform="translate(${x} ${y}) rotate(${a})"><path d="M0 0V${r*1.6}" stroke="#6d7a4a" stroke-width="2.4"/><g transform="translate(0 ${r*.4})">${[-24,24,0].map(b=>`<g transform="rotate(${b})">${petal(r*1.25,r*.8,'url(#pt)')}</g>`).join('')}</g><path d="M${-r*.4} ${r*.3} Q0 ${-r*.3} ${r*.4} ${r*.3} Q0 ${r*.8} ${-r*.4} ${r*.3}Z" fill="#7f8f58" stroke="url(#go)"/></g>`;
const svg=(w,h,b)=>`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${defs}${b}</svg>`;
const corner=()=>{s=11;return svg(620,620, // grows out of the bottom-left corner
  [[90,420,190,-8],[60,330,150,10],[210,470,190,38],[300,520,190,62],[330,560,180,82],[170,360,150,28],[30,260,120,-6],[420,575,130,78],[130,300,120,0],[260,430,130,48]].map(([x,y,l,a],i)=>leaf(x,y,l,a,i%3==1?'lf2':'')).join('')
  +sprig(70,250,6,13,11)+sprig(250,390,40,12,10)+sprig(410,520,64,13,11)
  +bud(190,235,30,16)+bud(505,498,28,66)+bud(98,150,22,2)
  +bloom(70,330,76)+bloom(240,455,82)+bloom(385,560,72)+bloom(95,505,112,20,.95)+bloom(268,582,74)+leaf(180,600,110,70)+bloom(165,395,50)+bloom(330,480,44))};
const spray=()=>{s=23;return svg(900,300, // symmetric swag used as a divider and under the niche
  [1,-1].map(f=>`<g transform="translate(450 170) scale(${f} 1)">`+[[40,10,170,78],[110,10,170,96],[190,0,150,72],[230,14,150,100],[60,-10,120,48],[70,30,120,122]].map(([x,y,l,a],i)=>leaf(x,y,l,a,i%2?'lf2':'')).join('')+sprig(180,-14,60,11,10)+sprig(290,8,88,11,9)+bud(330,-22,22,74)+bloom(230,2,46)+bloom(140,4,62)+`</g>`).join('')+bloom(450,166,92,0,.96))};
(async()=>{const o=process.argv[2]||'.';const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:1.6});
 for(const[n,x]of[['corner',corner()],['spray',spray()]]){await p.setContent(`<body style="margin:0;background:transparent">${x}</body>`);await(await p.$('svg')).screenshot({path:`${o}/${n}.png`,omitBackground:true})}await b.close()})();
