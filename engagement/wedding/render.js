// node render.js <v|h> <framesDir> [stills t,t,t]  -> film.html to frames at 60 fps (FPS=) (v = 1080x1920, h = 1920x1080)
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const[,,k,dir,st]=process.argv,V=k==='v'?{w:432,h:768,s:2.5}:{w:1280,h:720,s:1.5},N=+process.env.WORKERS||4;fs.mkdirSync(dir,{recursive:true});const b=await chromium.launch();
const open=async()=>{const p=await b.newPage({viewport:{width:V.w,height:V.h},deviceScaleFactor:V.s});p.on('pageerror',e=>console.log(e.message));await p.goto('file://'+__dirname+'/film.html?hold');await p.waitForFunction('window.OK');await p.waitForTimeout(200);return p};
const shot=(p,t,f)=>p.evaluate(t=>seek(t),t).then(()=>p.screenshot({path:f,type:'jpeg',quality:98}));
const p0=await open(),D=await p0.evaluate(()=>DUR);console.log('duration',D.toFixed(2));if(st){for(const t of st.split(','))await shot(p0,+t,`${dir}/s${t}.jpg`);return b.close()}
const R=+process.env.FPS||60,F=Math.floor(D*R);let n=0;await Promise.all([...Array(N)].map(async(_,i)=>{const p=i?await open():p0;while(n<F){const f=n++;await shot(p,f/R,`${dir}/${String(f).padStart(5,'0')}.jpg`)}}));console.log('frames',F);await b.close()})()
