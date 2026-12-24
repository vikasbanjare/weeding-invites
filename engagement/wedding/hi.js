/* The invitation in Hindi. English lives in index.html; each entry replaces the words of one element and gives them back again. */
const Lang=(()=>{const $$=q=>document.querySelector(q),MM='मलिक मंगलम, दादर खुर्द रोड',cal='कैलेंडर में जोड़ें';
const ev=(id,h,w,p,sub)=>[[`#${id} h2`,h],[`#${id} .when`,w],[`#${id} .where`,p],[`#${id} [data-cal]`,cal],...(sub?[[`#${id} .sub`,sub]]:[])],on=(d,t)=>`${d}<i class="cm">, </i><br>${t}`;
const fam=(n,a)=>['h3','dt:nth-of-type(1)','dd:nth-of-type(1)','dt:nth-of-type(2)','dd:nth-of-type(2)','.home'].map((q,i)=>[`.page:nth-child(${n}) ${q}`,a[i]]);
const HI=[['.lockup h1','<span>अविनाश</span><span class="w">संग</span><span>दिव्या</span>'],['.lockup .d','रविवार, 31 जनवरी 2027, कोरबा'],['#enter','निमंत्रण खोलिए'],
['.bless .t','संत शिरोमणि परम पूज्य <b>गुरु घांसीदास बाबा जी</b> की असीम कृपा और हमारे पूज्य पूर्वजों के आशीर्वाद से, हम अपने प्रिय बच्चों के शुभ विवाह में आपको सपरिवार सादर आमंत्रित करते हैं।'],
['#dham h2','गिरौदपुरी धाम'],['#dham .sub','बाबा गुरु घांसीदास जी की जन्मभूमि'],['#walk','बाबा जी के साथ चलिए'],
...fam(1,['अविनाश','सुपुत्र','श्री जी. एल. बंजारे<br>श्रीमती संध्या बंजारे','सुपौत्र','स्व. श्री बिसाहू राम बंजारे<br>स्व. श्रीमती बितावन बाई बंजारे','एकता विहार,<br>दादर खुर्द, जिला कोरबा (छ.ग.)']),
...fam(2,['दिव्या','सुपुत्री','श्री उत्तरा कुमार लहरे<br>श्रीमती इंदिरा लहरे','सुपौत्री','स्व. श्री दौराम लहरे<br>स्व. श्रीमती सुकवारा लहरे','हाउसिंग बोर्ड कॉलोनी,<br>दादर खुर्द, जिला कोरबा (छ.ग.)']),
['.lead h2','तीन दिनों का उत्सव'],['.lead p','इन शुभ अवसरों पर आपकी उपस्थिति सादर प्रार्थनीय है।'],
...ev('mandap','मंडप एवं चुलमाटी',on('शनिवार, 30 जनवरी','प्रातः 11 बजे से'),MM),['.tap','चित्र को छूकर देखिए'],
...ev('sangeet','संगीत एवं मेहंदी',on('शनिवार, 30 जनवरी','सायं 4 बजे'),MM),
...ev('haldi','हल्दी','रविवार, 31 जनवरी',MM,'मायन एवं हरिद्रालेपन'),
...ev('baraat','बारात एवं विवाह',on('रविवार, 31 जनवरी','सायं 5 बजे से'),'मलिक मंगलम से आस मंगलम'),
...ev('reception','स्वागत समारोह',on('सोमवार, 1 फरवरी','सायं 7.30 बजे से आपके आगमन तक'),MM),
['#cLabel','शुभ विवाह में शेष'],...['दिन','घंटे','मिनट','सेकंड'].map((t,i)=>[`#nums div:nth-child(${i+1}) span`,t]),
['.g>div:nth-child(1) .k','कार्यक्रम स्थल'],['.g>div:nth-child(1) h3','मलिक मंगलम'],['.g>div:nth-child(1) .k~p','दादर खुर्द रोड, कोरबा (छ.ग.)'],['#mapMain','रास्ता देखें'],['.g>div:nth-child(1) a[href^=tel]','फ़ोन करें'],
['.g>div:nth-child(2) .k','बारात एवं विवाह'],['.g>div:nth-child(2) h3','आस मंगलम'],['.g>div:nth-child(2) .k~p','दादर खुर्द, कोरबा। बारात रविवार, 31 जनवरी को सायं 5 बजे मलिक मंगलम से प्रस्थान करेगी।'],['#mapAas','रास्ता देखें'],['#calAll','सभी कार्यक्रम कैलेंडर में जोड़ें'],
['.foot>p:first-child','विनीत'],['.foot .n','श्री जी. एल. बंजारे<br>श्रीमती संध्या बंजारे<br>विकास चंद्र बंजारे<br>एवं समस्त बंजारे परिवार'],['#down span','नीचे स्क्रॉल कीजिए'],['.foot .last','आपकी उपस्थिति ही हमारा सबसे बड़ा आशीर्वाद है']];
const SAY={en:{dear:n=>`Dear ${n}`,begun:'The celebrations have begun',title:document.title,other:'हिन्दी',cal:'Avinash weds Divya: '},hi:{dear:n=>`आदरणीय ${n}`,begun:'उत्सव आरंभ हो चुका है',title:'अविनाश संग दिव्या, 31 जनवरी 2027',other:'English',cal:'अविनाश संग दिव्या: ',ev:['मंडप एवं चुलमाटी','संगीत एवं मेहंदी','मायन एवं हरिद्रालेपन (हल्दी)','बारात एवं विवाह','स्वागत समारोह']}};
const EN=HI.map(([q])=>$$(q).innerHTML);let l='en',guest='';
const query=to=>{const p=new URLSearchParams();if(to)p.set('to',to);if(l==='hi')p.set('lang','hi');const o=new URLSearchParams(location.search);for(const k of['ev','note'])if(o.get(k))p.set(k,o.get(k));return p.size===0||!p.toString()?'':'?'+p};
function speak(n){l=n;document.documentElement.lang=l;document.title=SAY[l].title;HI.forEach(([q,h],i)=>{const e=$$(q);if(e)e.innerHTML=l==='hi'?h:EN[i]});if(guest)for(const e of document.querySelectorAll('#dear,#dear2'))e.textContent=SAY[l].dear(guest);$$('#walk').href='../satnam/'+query(guest);const b=$$('#lang');b.textContent=SAY[l].other;b.lang=l==='hi'?'en':'hi'}
return{query,say:k=>SAY[l][k],event:(i,name)=>SAY[l].ev?SAY[l].ev[i]:name,start(to){guest=to;const q=new URLSearchParams(location.search).get('lang');let s;try{s=localStorage.getItem('lang')}catch(e){}speak((q||s)==='hi'?'hi':'en');
  $$('#lang').onclick=()=>{speak(l==='hi'?'en':'hi');try{localStorage.setItem('lang',l)}catch(e){}const u=new URL(location.href);u.searchParams.set('lang',l);history.replaceState(null,'',u)}}}})();
