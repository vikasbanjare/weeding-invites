/* Small drawings for the first three occasions, in the same gold-outlined style as the blossoms */
function occasionArt(){
  const G='#a67c33',st=`stroke="${G}" stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round"`;
  const mg=(x,y,r,c='#e79a2b')=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" stroke="#a8641a" stroke-width=".8"/><circle cx="${x}" cy="${y}" r="${r*.5}" fill="none" stroke="#a8641a" stroke-width=".7"/>`;
  const swag=(x0,x1,y,d,n)=>{let o='';for(let i=0;i<=n;i++){const t=i/n;o+=mg((x0+(x1-x0)*t).toFixed(1),(y+d*4*t*(1-t)).toFixed(1),3.4,i%2?'#e79a2b':'#f3c14b')}return o};
  const hang=(x,y,n)=>{let o='';for(let i=0;i<n;i++)o+=mg(x,y+i*6.4,3.1,i%2?'#e79a2b':'#f3c14b');return o};
  const wrap=b=>`<svg class="occ" viewBox="0 0 140 130" aria-hidden="true">${b}</svg>`;
  const mandap=wrap(`<path d="M18 122H122L128 128H12Z" fill="#f3e2bf" ${st}/>${[24,110].map(x=>`<path d="M${x} 44H${x+6}V122H${x}Z" fill="#8d1a40" ${st}/><path d="M${x-2} 44h10v5h-10zM${x-2} 117h10v5h-10z" fill="#e7cb8c" ${st}/>`).join('')}
    <path d="M14 44C30 40 46 30 70 10C94 30 110 40 126 44Z" fill="#fffaf0" ${st}/><path d="M70 10C62 24 52 36 42 44M70 10C78 24 88 36 98 44M70 10V44" fill="none" ${st}/><path d="M12 44H128V50H12Z" fill="#8d1a40" ${st}/><path d="M70 10V3" ${st}/><circle cx="70" cy="3" r="2.6" fill="#e7cb8c" ${st}/>
    ${swag(32,70,53,11,8)}${swag(70,108,53,11,8)}${hang(34,58,6)}${hang(106,58,6)}
    <path d="M56 122L60 106H80L84 122Z" fill="#c9804a" ${st}/><path d="M56 106H84V110H56Z" fill="#e7cb8c" ${st}/><path d="M70 106C60 98 66 90 70 80C74 90 80 98 70 106Z" fill="#f0a02f" ${st}/><path d="M70 105C66 100 68 96 70 91C72 96 74 100 70 105Z" fill="#fff0b0"/>`);
  let rope='';for(let i=0;i<6;i++)rope+=`<path d="M${40+i*10} ${62-Math.abs(i-2.5)*1.2}L${45+i*10} ${101+Math.abs(i-2)*.4}L${50+i*10} ${62-Math.abs(i-1.5)*1.2}"/>`;
  const dhol=wrap(`<path d="M34 60C22 22 118 22 106 60" fill="none" stroke="#8d1a40" stroke-width="4"/><path d="M34 60C22 22 118 22 106 60" fill="none" stroke="#e7cb8c" stroke-width="1" stroke-dasharray="3 4"/>
    <path d="M34 60C54 52 86 52 106 60V103C86 112 54 112 34 103Z" fill="#8d1a40" ${st}/><g fill="none" stroke="#f3dca3" stroke-width="1.5">${rope}</g>
    <ellipse cx="34" cy="81.5" rx="9" ry="22.5" fill="#fffaf0" ${st}/><ellipse cx="34" cy="81.5" rx="4" ry="10" fill="#5a3a22"/><path d="M106 59C114 62 115 101 106 104C99 100 99 63 106 59Z" fill="#f3e2bf" ${st}/>
    ${swag(44,96,55,5,10)}<path d="M8 58L30 76" stroke="#a67c33" stroke-width="3.4" stroke-linecap="round"/><path d="M134 66L111 82" stroke="#a67c33" stroke-width="3.4" stroke-linecap="round"/><circle cx="8" cy="58" r="3.4" fill="#e7cb8c" ${st}/><circle cx="134" cy="66" r="3.4" fill="#e7cb8c" ${st}/>
    ${[[58,113],[82,113]].map(([x,y])=>`<path d="M${x} ${y-3}v5M${x-5} ${y+9}a5 7 0 0 1 10 0z" fill="#e7cb8c" ${st}/><circle cx="${x}" cy="${y+11}" r="1.6" fill="#8d1a40"/>`).join('')}`);
  const leaf=(x,y,a,l)=>`<path transform="translate(${x} ${y}) rotate(${a})" d="M0 0C${l*.34} ${-l*.25} ${l*.3} ${-l*.7} 0 ${-l}C${-l*.3} ${-l*.7} ${-l*.34} ${-l*.25} 0 0Z" fill="#8a9b68" ${st}/><path transform="translate(${x} ${y}) rotate(${a})" d="M0 0V${-l*.9}" stroke="#dcc27c" stroke-width=".9"/>`;
  const haldi=wrap(`${[-52,-26,0,26,52].map((a,i)=>leaf(70,66,a,i%2?44:50)).join('')}
    <path d="M36 72C44 48 96 48 104 72Z" fill="#f0b429" ${st}/><path d="M52 64C58 57 66 55 74 56M80 60C86 61 90 64 92 67" fill="none" stroke="#fbe08a" stroke-width="2" stroke-linecap="round"/>
    <ellipse cx="70" cy="73" rx="42" ry="7.5" fill="#e7cb8c" ${st}/><ellipse cx="70" cy="72" rx="36" ry="5" fill="#f0b429"/><path d="M28 74C30 100 48 112 70 112C92 112 110 100 112 74C96 84 44 84 28 74Z" fill="#c98f3a" ${st}/><path d="M38 92C52 101 88 101 102 92" fill="none" stroke="#fbe6b0" stroke-width="1.4" stroke-dasharray="1 5" stroke-linecap="round"/>
    <path d="M52 111H88L94 122H46Z" fill="#e7cb8c" ${st}/><path d="M42 122H98V127H42Z" fill="#c98f3a" ${st}/>${[22,34,106,118].map((x,i)=>mg(x,122,5.4,i%2?'#f3c14b':'#e79a2b')).join('')}`);
  return [mandap,dhol,haldi];
}
