/* Photoreal scenes that move: each scene is a few path traced views with their true depth. Every pixel finds its place in the two
   nearest views, so the camera can glide, lean with the finger, and lamps can be lit one by one with their own real light. */
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k;
const HEAD=`#version 300 es
precision highp float;precision highp int;precision highp sampler2D;
uniform vec3 C;uniform mat3 R;uniform float F,t;uniform vec2 fit;
`;
const VS=HEAD+`in vec2 p;out vec2 d;void main(){d=p*fit/F;gl_Position=vec4(p,0.,1.);}`;
const FS=HEAD+`in vec2 d;out vec4 o;uniform sampler2D cA,dA,cB,dB,gA,hA,gB,hB;uniform vec3 CA,CB;uniform mat3 RA,RB;uniform vec2 rA,rB;uniform sampler2D zT;uniform vec2 res;uniform float mixk,asp,alpha,lit,amb,fl,seven,wy,wz,rip,gain;uniform float L[7];
float dep(sampler2D s,vec2 u,vec2 r){float i=texture(s,u).r;return 1./(r.x+i*i*(r.y-r.x));}
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
vec4 look(sampler2D c,sampler2D ds,sampler2D g,sampler2D g2,vec3 K,mat3 Q,vec2 r,float w0){
 vec3 dir=vec3(d,-1.)*R;/* = transpose(R)*d */vec2 u=vec2(.5);vec3 zz=texture(zT,gl_FragCoord.xy/res).rgb;float v0=dot(zz,vec3(1.,1./255.,1./65025.)),z=v0<.0005?900.:.04/(v0*v0),z0=z;
 float e=0.;for(int i=0;i<3;i++){vec3 q=Q*(C+dir*z-K);float zq=max(-q.z,.01);u=vec2(q.x/asp,q.y)/zq*F+.5;float s=dep(ds,clamp(u,.001,.999),r);e=abs(s-zq)/zq;vec3 X=K+(vec3((u.x-.5)*asp/F,(u.y-.5)/F,-1.)*Q)*s;float zn=max(.02,-(R*(X-C)).z);if(abs(zn-z0)<.03*z0)z=zn;}
 vec3 m=texture(ds,clamp(u,.001,.999)).rgb;
 if(rip>0.&&m.b>.5&&dir.z<-.0005){float tw=(wz-C.z)/dir.z;vec2 X=(C+dir*tw).xy;float vd=max((wy-C.y)/max(dir.y,.02),tw);vec3 q=Q*(C+dir*vd-K);vec2 v=vec2(q.x/asp,q.y)/max(-q.z,.01)*F+.5;
  float s=rip;float n1=sin(X.x*s*1.7+X.y*s*.9+t*1.7)*.5+sin(X.x*s*-2.3+X.y*s*2.1-t*2.3)*.35+sin(X.y*s*4.1+X.x*s*.6+t*3.1)*.25,n2=cos(X.y*s*3.3-t*2.1+X.x*.7);v+=vec2(n1*.55/asp,n2*.9)*.0105/max(tw*rip*.32,1.);if(texture(ds,clamp(v,.001,.999)).b>.5)u=v;e=0.;}
 vec3 col=texture(c,clamp(u,.0006,.9994)).rgb;float k;
 if(seven>.5){vec3 a=texture(g,u).rgb,b=texture(g2,u).rgb;float s=a.r+a.g+a.b+b.r+b.g+b.b+m.g;float on=a.r*L[0]+a.g*L[1]+a.b*L[2]+b.r*L[3]+b.g*L[4]+b.b*L[5]+m.g*L[6];k=max(1.-s,.0)*amb+on*(1.+fl);}
 else k=(1.-m.g)*amb+m.g*lit*(1.+fl*cos(u.x*4.+1.));
 col=pow(col,vec3(1.))*pow(max(k,0.),.5);vec2 b=step(vec2(0.),u)*step(u,vec2(1.));return vec4(col,1.)*(w0*(exp(-e*e*900.)+.003)*(b.x*b.y+.0004)+1e-6);}
void main(){vec4 a=vec4(0.);if(mixk<.999)a+=look(cA,dA,gA,hA,CA,RA,rA,1.-mixk);if(mixk>.001)a+=look(cB,dB,gB,hB,CB,RB,rB,mixk);vec3 c=a.rgb/a.a*gain;vec2 q=gl_FragCoord.xy;c+=(h(q+fract(t)*61.)-.5)*.018;o=vec4(c*alpha,alpha);}`;
/* the visible surface as seen by the moved camera: both depth pictures drawn as meshes; torn cells sink behind everything */
const VS0=HEAD+`in vec2 p;uniform sampler2D dA;uniform vec3 CA;uniform mat3 RA;uniform vec2 rA,cell;uniform float asp;out float iz;out float tear;
float dp(vec2 u){float i=texelFetch(dA,ivec2(clamp(u,vec2(0.),vec2(.9999))*vec2(textureSize(dA,0))),0).r;return 1./(rA.x+i*i*(rA.y-rA.x));}
void main(){float z=dp(p),a=dp(p+vec2(cell.x,0.)),b=dp(p-vec2(cell.x,0.)),c=dp(p+vec2(0.,cell.y)),d=dp(p-vec2(0.,cell.y));float hi=max(max(a,b),max(c,d)),lo=min(min(a,b),min(c,d));tear=(abs(a+b-2.*z)>.035*z||abs(c+d-2.*z)>.035*z)?1.:0.;
 vec3 X=CA+(vec3((p.x-.5)*asp/F,(p.y-.5)/F,-1.)*RA)*z;vec3 q=R*(X-C);float Z=-q.z;iz=1./max(Z,.02);gl_Position=vec4(q.xy*F/fit,(1.-.04/max(Z,.021)*2.)*Z,Z);}`;
const FS0=HEAD+`in float iz;in float tear;out vec4 o;void main(){float z=1./iz;float g=gl_FragCoord.z;gl_FragDepth=tear>.02?.5+.5*g:.5*g;float v=clamp(sqrt(iz*.04),0.,.99999);vec3 e=fract(v*vec3(1.,255.,65025.));e-=e.yzz*vec3(1./255.,1./255.,0.);o=vec4(e,1.);}`;
/* flames, their glow, and free lights: instanced sprites. a: x y z size, b: light seed kind(0 flame 1 glow 2 light 3 mirrored light) */
const VS2=HEAD+`in vec2 p;in vec4 a;in vec3 b;uniform sampler2D dA;uniform vec3 CA;uniform mat3 RA;uniform vec2 rA;uniform float asp;out vec2 u;out vec3 v;out float vis;
void main(){u=p;v=b;vec3 q=R*(a.xyz-C);float z=-q.z;vec2 s=b.z<.5?vec2(.34,.66):b.z<1.5?vec2(5.6):b.z<2.5?vec2(1.):vec2(.55,2.6);vec2 o=p*s*a.w;if(b.z<.5)o.y+=.60*a.w;else if(b.z<1.5)o.y+=.5*a.w;
 vec3 k=RA*(a.xyz+vec3(0.,0.,a.w*.4)-CA);vec2 w=vec2(k.x/asp,k.y)/-k.z*F+.5;float i=textureLod(dA,clamp(w,.001,.999),0.).r;float ds=1./(rA.x+i*i*(rA.y-rA.x));vis=(b.z>1.5||ds>-k.z*.965)?1.:0.;if(z<.05)vis=0.;
 gl_Position=vis<.5?vec4(2.,2.,0.,1.):vec4((q.xy+o)*F/fit,0.,z);}`;
const FS2=HEAD+`in vec2 u;in vec3 v;in float vis;out vec4 o;uniform float alpha;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){float L=v.x,s=v.y;vec3 c;
 if(v.z<.5){float y=u.y*.5+.5,H=.8*(.35+.65*min(L,1.))*(1.+.1*(n(vec2(t*3.,s*9.))-.5)),Y=y/H;float sw=((n(vec2(s*7.,t*1.6-y))-.5)*.9+.14*sin(y*5.-t*9.+s*40.))*y*y;float r=.88*pow(clamp(Y,0.,1.),.5)*pow(clamp(1.-Y,0.,1.),.72)+.001;float q=abs(u.x-sw)/r;float b=exp(-pow(q,2.6)*1.25)*clamp((1.-Y)/.12,0.,1.)*clamp(Y/.05,0.,1.),k=exp(-pow(q/.62,2.2))*clamp((.86-Y)/.35,0.,1.)*clamp((Y-.1)/.2,0.,1.),bl=exp(-q*q*.8)*exp(-pow((Y-.07)/.075,2.));c=b*vec3(1.25,.56,.16)+k*vec3(.55,.78,.72)+bl*vec3(-.25,.1,.42);c*=smoothstep(.02,.3,L);}
 else{float d=length(u);if(d>1.)discard;if(v.z<1.5)c=vec3(1.,.46,.13)*pow(1.-d,3.2)*.42*L*(1.+.14*sin(t*8.+s*30.));else{float f=.85+.15*sin(t*(2.+s*3.)+s*40.);if(v.z<2.5)c=(vec3(1.3,1.05,.7)*smoothstep(.17,.02,d)+vec3(1.,.48,.14)*pow(1.-d,3.4)*.8)*L*f;else c=vec3(1.,.55,.2)*pow(1.-d,2.)*.34*L*f;}}
 o=vec4(max(c,0.)*alpha,0.);}`;
const VS3=HEAD+`in vec3 a;in vec3 b;out vec3 c;void main(){vec3 q=R*(a-C);c=b;gl_Position=vec4(q.xy*F/fit,0.,-q.z);}`,FS3=HEAD+`in vec3 c;out vec4 o;uniform float alpha;void main(){o=vec4(c*alpha,alpha);}`;

export async function createPhoto(canvas,base){
  const gl=canvas.getContext('webgl2',{antialias:true,alpha:false,powerPreference:'high-performance'});if(!gl)throw Error('no webgl2');
  const prog=(v,f)=>{const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o));gl.attachShader(p,o)}gl.bindAttribLocation(p,0,'p');gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));const u={},n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const a=gl.getActiveUniform(p,i).name.replace('[0]','');u[a]=gl.getUniformLocation(p,a)}return{p,u,a:n=>gl.getAttribLocation(p,n)}};
  const Z0=prog(VS0,FS0),P=prog(VS,FS),Q=prog(VS2,FS2),G=prog(VS3,FS3),quad=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,quad);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
  const va=gl.createVertexArray();gl.bindVertexArray(va);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
  const MAX=1200,ib=gl.createBuffer(),id=new Float32Array(MAX*7),vb=gl.createVertexArray();gl.bindVertexArray(vb);gl.bindBuffer(gl.ARRAY_BUFFER,quad);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);gl.bindBuffer(gl.ARRAY_BUFFER,ib);gl.bufferData(gl.ARRAY_BUFFER,id.byteLength,gl.DYNAMIC_DRAW);{const a=Q.a('a'),b=Q.a('b');gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,4,gl.FLOAT,false,28,0);gl.vertexAttribDivisor(a,1);gl.enableVertexAttribArray(b);gl.vertexAttribPointer(b,3,gl.FLOAT,false,28,16);gl.vertexAttribDivisor(b,1)}
  const NU=30,NV=13,fd=new Float32Array((NU-1)*(NV-1)*6*6),fb=gl.createBuffer(),vf=gl.createVertexArray();gl.bindVertexArray(vf);gl.bindBuffer(gl.ARRAY_BUFFER,fb);gl.bufferData(gl.ARRAY_BUFFER,fd.byteLength,gl.DYNAMIC_DRAW);{const a=G.a('a'),b=G.a('b');gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,3,gl.FLOAT,false,24,0);gl.enableVertexAttribArray(b);gl.vertexAttribPointer(b,3,gl.FLOAT,false,24,12)}
  /* surface mesh and its target */
  const grid={};function mesh(a){const k=a<1?'v':'h';if(grid[k])return grid[k];const gx=a<1?200:320,gy=a<1?356:180,v=new Float32Array((gx+1)*(gy+1)*2),ix=new Uint32Array(gx*gy*6);let n=0;for(let j=0;j<=gy;j++)for(let i=0;i<=gx;i++){v[n++]=i/gx;v[n++]=j/gy}n=0;for(let j=0;j<gy;j++)for(let i=0;i<gx;i++){const q=j*(gx+1)+i;ix.set([q,q+1,q+gx+1,q+gx+1,q+1,q+gx+2],n);n+=6}const va=gl.createVertexArray();gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,v,gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,ix,gl.STATIC_DRAW);return grid[k]={va,n:ix.length,cell:[1/gx,1/gy]}}
  const zf=gl.createFramebuffer(),zt=gl.createTexture(),zb=gl.createRenderbuffer();let zw=0,zh=0;function ztarget(){const w=Math.max(64,W>>1),h=Math.max(64,H>>1);if(w===zw&&h===zh)return;zw=w;zh=h;gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,zt);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);for(const k of[gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,gl.NEAREST);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);gl.bindRenderbuffer(gl.RENDERBUFFER,zb);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,w,h);gl.bindFramebuffer(gl.FRAMEBUFFER,zf);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,zt,0);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,zb);gl.bindFramebuffer(gl.FRAMEBUFFER,null)}
  gl.enable(gl.BLEND);gl.disable(gl.DEPTH_TEST);
  let W=1,H=1,set='',J={},T={},queue=[],busy=0;const tex1=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex1);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4));
  const pump=()=>{while(busy<4&&queue.length){const q=queue.shift();busy++;q().finally(()=>{busy--;pump()})}};
  function get(name,near){const id=set+'/'+name;if(T[id])return T[id];const o=T[id]={t:null,p:null};o.p=new Promise(ok=>queue.push(async()=>{try{const b=await(await fetch(`${base}/${id}.webp`)).blob(),im=await createImageBitmap(b,{imageOrientation:'flipY',premultiplyAlpha:'none',colorSpaceConversion:'none'});if(T[id]!==o)return;const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);const f=near?gl.NEAREST:gl.LINEAR;gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,f);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,f);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);im.close();o.t=t}catch(e){delete T[id]}ok()}));pump();return o}
  const names=(s,k)=>s==='seven'?[s+k,s+k+'d',s+k+'p',s+k+'q']:[s+k,s+k+'d'];
  const need=s=>Promise.all(J[s].k.flatMap(k=>names(s,k.n).map((n,i)=>get(n).p)));
  const first=s=>Promise.all(J[s].k.slice(0,2).flatMap(k=>names(s,k.n).map(n=>get(n).p)));
  function keep(list){for(const id in T){const s=id.split('/')[1].replace(/\d.*/,'');if(!id.startsWith(set+'/')||!list.includes(s)){if(T[id].t)gl.deleteTexture(T[id].t);delete T[id]}}}
  const metas={};async function size(w,h,dpr){W=canvas.width=Math.round(w*dpr);H=canvas.height=Math.round(h*dpr);const s=w/h<.86?'v':'h';if(s!==set){const m=metas[s]||(metas[s]=await(await fetch(`${base}/${s}/scenes.json`)).json());set=s;J=m;for(const id in T){if(T[id].t)gl.deleteTexture(T[id].t);delete T[id]}return true}return false}
  /* the camera between two views; rows of M are world to camera */
  const camAt=(sc,u)=>{const K=sc.k,x=u*sc.nf;let i=0;while(i<K.length-2&&x>K[i+1].n)i++;const a=K[i],b=K[i+1],T0=clamp((x-a.n)/(b.n-a.n)),pos=k=>k.C||(k.C=[0,1,2].map(j=>-(k.M[j]*k.M[3]+k.M[4+j]*k.M[7]+k.M[8+j]*k.M[11])));const p0=pos(K[Math.max(0,i-1)]),p1=pos(a),p2=pos(b),p3=pos(K[Math.min(K.length-1,i+2)]),f0=i>0?.5:1,f1=i+2<K.length?.5:1,h=T0,C=p1.map((q,j)=>(2*h**3-3*h*h+1)*q+(h**3-2*h*h+h)*(p2[j]-p0[j])*f0+(-2*h**3+3*h*h)*p2[j]+(h**3-h*h)*(p3[j]-p1[j])*f1);
    let r=[0,4,8].map(o=>[0,1,2].map(j=>mix(a.M[o+j],b.M[o+j],T0)));const n=v=>{const l=Math.hypot(...v);return v.map(q=>q/l)},x3=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];r[2]=n(r[2]);r[0]=n(x3(r[1],r[2]));r[1]=x3(r[2],r[0]);return{a,b,T0,C,r,pos}};
  const col=r=>[r[0][0],r[1][0],r[2][0],r[0][1],r[1][1],r[2][1],r[0][2],r[1][2],r[2][2]],rowsOf=M=>col([M.slice(0,3),M.slice(4,7),M.slice(8,11)]);
  let cur=null;
  function view(name,u,sway,zoom){const sc=J[name],c=camAt(sc,clamp(u)),am={river:.055,baba:.16,seven:.1,jnight:1.5,jait:1.6,mahal:.6,card:.07}[name];const C=c.C.map((q,j)=>q+c.r[0][j]*sway[0]*am-c.r[1][j]*sway[1]*am*.6);
    // lean toward what is being looked at, so the subject stays put
    const D={river:4,baba:5,seven:4.6,jnight:125,jait:125,mahal:30,card:2.3}[name],ax=sway[0]*am/D,ay=sway[1]*am*.6/D;const r=c.r.map(v=>v.slice());for(let j=0;j<3;j++){r[2][j]=c.r[2][j]+c.r[0][j]*ax-c.r[1][j]*ay;r[0][j]=c.r[0][j]-c.r[2][j]*ax;r[1][j]=c.r[1][j]+c.r[2][j]*ay}
    const A=W/H,z=1/((zoom||1)*1.05),fit=A>sc.A?[sc.A*.5*z*1,sc.A/A*.5*z]:[A*.5*z,.5*z];return{sc,c,C,r,R:col(r),fit,F:sc.F}}
  const uni=(p,v,t,al)=>{gl.useProgram(p.p);gl.uniform3fv(p.u.C,v.C);gl.uniformMatrix3fv(p.u.R,false,v.R);gl.uniform1f(p.u.F,v.F);gl.uniform2fv(p.u.fit,v.fit);if(p.u.t)gl.uniform1f(p.u.t,t);if(p.u.alpha)gl.uniform1f(p.u.alpha,al)};
  const bind=(p,n,i,o)=>{if(!p.u[n])return;gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,o||tex1);gl.uniform1i(p.u[n],i)};
  /* o: {t,u,alpha,amb,lit,lamps,sway,zoom,gain,lights:[[x,y,z,size,l,seed,kind]],flag} -> false while pictures are still on their way */
  function scene(name,o){const v=view(name,o.u||0,o.sway||[0,0],o.zoom),{sc,c}=v,t=o.t,g=(k,x)=>get(name+k.n+x).t;let a=c.a,b=c.b,m=c.T0;const ok=k=>g(k,'')&&g(k,'d')&&(name!=='seven'||g(k,'p')&&g(k,'q'));if(!ok(a)&&!ok(b)){const alt=sc.k.filter(ok);if(!alt.length)return false;a=b=alt[0];m=0}else if(!ok(a)){a=b}else if(!ok(b)){b=a}
    const al=o.alpha??1,fl=.085*(Math.sin(t*7.3)*.45+Math.sin(t*12.9+2)*.3+Math.sin(t*3.1+1)*.25);
    ztarget();const mh=mesh(sc.A);gl.bindFramebuffer(gl.FRAMEBUFFER,zf);gl.viewport(0,0,zw,zh);gl.disable(gl.BLEND);gl.enable(gl.DEPTH_TEST);gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);uni(Z0,v,t,1);gl.uniform1f(Z0.u.asp,sc.A);gl.uniform2fv(Z0.u.cell,mh.cell);gl.bindVertexArray(mh.va);
    for(const k of a===b?[a]:m<.001?[a]:m>.999?[b]:[a,b]){bind(Z0,'dA',0,g(k,'d'));gl.uniform3fv(Z0.u.CA,c.pos(k));gl.uniformMatrix3fv(Z0.u.RA,false,rowsOf(k.M));gl.uniform2f(Z0.u.rA,k.a,k.b);gl.drawElements(gl.TRIANGLES,mh.n,gl.UNSIGNED_INT,0)}
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,W,H);gl.enable(gl.BLEND);gl.disable(gl.DEPTH_TEST);
    uni(P,v,t,al);bind(P,'zT',8,zt);gl.uniform2f(P.u.res,W,H);bind(P,'cA',0,g(a,''));bind(P,'dA',1,g(a,'d'));bind(P,'cB',2,g(b,''));bind(P,'dB',3,g(b,'d'));const sv=name==='seven';bind(P,'gA',4,sv&&g(a,'p'));bind(P,'hA',5,sv&&g(a,'q'));bind(P,'gB',6,sv&&g(b,'p'));bind(P,'hB',7,sv&&g(b,'q'));
    gl.uniform3fv(P.u.CA,c.pos(a));gl.uniform3fv(P.u.CB,c.pos(b));gl.uniformMatrix3fv(P.u.RA,false,rowsOf(a.M));gl.uniformMatrix3fv(P.u.RB,false,rowsOf(b.M));gl.uniform2f(P.u.rA,a.a,a.b);gl.uniform2f(P.u.rB,b.a,b.b);const w=sc.w||[0,0];for(const[n,x]of[['mixk',m],['asp',sc.A],['lit',o.lit??1],['amb',o.amb??1],['fl',fl],['seven',sv?1:0],['wz',w[0]],['wy',w[1]],['rip',sc.w?{mahal:3,jait:1.1,jnight:1.1}[name]||5:0],['gain',o.gain??1]])gl.uniform1f(P.u[n],x);gl.uniform1fv(P.u.L,o.lamps||[1,1,1,1,1,1,1]);
    gl.bindVertexArray(va);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
    if(o.flag!=null)drawFlag(v,t,al,o.flag,o.dawn);
    let n=0;const put=(x,y,z,s,l,sd,k)=>{if(l>.01&&n<MAX)id.set([x,y,z,s,l,sd,k],n++*7)};
    sc.fl.forEach((f,i)=>{const l=sv?(o.lamps?o.lamps[i]:1):(o.lit??1)*(o.chain?ss(i*.09,i*.09+.35,o.lit):1);put(f[0],f[1],f[2],f[3],l,(i*.37+.11)%1,0);put(f[0],f[1],f[2],f[3],l,(i*.37+.11)%1,1)});if(o.lights)for(const q of o.lights)put(...q);
    if(n){uni(Q,v,t,al);bind(Q,'dA',1,g(m<.5?a:b,'d'));const k=m<.5?a:b;gl.uniform3fv(Q.u.CA,c.pos(k));gl.uniformMatrix3fv(Q.u.RA,false,rowsOf(k.M));gl.uniform2f(Q.u.rA,k.a,k.b);gl.uniform1f(Q.u.asp,sc.A);gl.bindVertexArray(vb);gl.bindBuffer(gl.ARRAY_BUFFER,ib);gl.bufferSubData(gl.ARRAY_BUFFER,0,id.subarray(0,n*7));gl.blendFunc(gl.ONE,gl.ONE);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,n)}
    cur=v;return true}
  function drawFlag(v,t,al,up,dawn){if(up<.01)return;const pt=[],cl=[];for(let j=0;j<NV;j++)for(let i=0;i<NU;i++){const u=i/(NU-1),q=(j/(NV-1)-.5)*5.4*(1-u*.3),a=u*.95,ph=u*7-t*3.4+q*.35,s=ss(0,.12,up);pt.push([(u*9*.94)*s+.1,(Math.sin(ph)*.95+Math.sin(u*13-t*5.1)*.3)*a,82+mix(-7,2.6,up)+q*s+Math.sin(u*5-t*2.7)*.35*a-u*u*.8]);const l=.5+.5*Math.cos(ph),d=dawn;cl.push([mix(.34+.1*l,.70+.30*l,d),mix(.38+.1*l,.66+.29*l,d),mix(.50+.12*l,.66+.22*l,d)])}
    let k=0;for(let j=0;j<NV-1;j++)for(let i=0;i<NU-1;i++){const A=j*NU+i;for(const q of[A,A+1,A+NU,A+NU,A+1,A+NU+1]){fd.set(pt[q],k);fd.set(cl[q],k+3);k+=6}}
    uni(G,v,t,al);gl.bindVertexArray(vf);gl.bindBuffer(gl.ARRAY_BUFFER,fb);gl.bufferSubData(gl.ARRAY_BUFFER,0,fd);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.drawArrays(gl.TRIANGLES,0,k/6)}
  const project=(x,y,z,v=cur)=>{const q=v.r.map(r=>r[0]*(x-v.C[0])+r[1]*(y-v.C[1])+r[2]*(z-v.C[2]));return[q[0]*v.F/v.fit[0]/-q[2],q[1]*v.F/v.fit[1]/-q[2],-q[2]]};
  const begin=(c=[.012,.016,.035])=>{gl.viewport(0,0,W,H);gl.clearColor(...c,1);gl.clear(gl.COLOR_BUFFER_BIT)};
  return{size,scene,begin,need,first,keep,project,view,get J(){return J},gl}}
