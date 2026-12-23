/* Satnam: one continuous 3D world, all geometry built in code. 1 unit = 1 metre; the Jaitkham stands at its true 77 m.
   world.draw(state) is a pure function of the state it is given, so the same scene drives the website and the film. */
import * as T from 'three';
import {mergeGeometries,mergeVertices} from 'three/addons/utils/BufferGeometryUtils.js';
import {Reflector} from 'three/addons/objects/Reflector.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';

const protos={};const V=(x,y,z)=>new T.Vector3(x,y,z),C=h=>new T.Color(h);
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k;
const rng=s=>()=>((s=(s*48271)%2147483647)/2147483647);
const hash=(x,y)=>{const n=Math.sin(x*127.1+y*311.7)*43758.5453;return n-Math.floor(n)};
const vn=(x,y)=>{const i=Math.floor(x),j=Math.floor(y),u=x-i,v=y-j,a=u*u*(3-2*u),b=v*v*(3-2*v);return mix(mix(hash(i,j),hash(i+1,j),a),mix(hash(i,j+1),hash(i+1,j+1),a),b)};
const fbm=(x,y)=>vn(x,y)*.55+vn(x*2.1+7,y*2.1)*.3+vn(x*4.3,y*4.3+3)*.15;

export const TOWER=V(0,1.6,-400),TREE=V(-24.5,0,-152.5),SEAT=V(-21.2,0,-149),HUT=V(20,0,-60);
const river=z=>6*Math.sin(z*.018)*ss(-6,-40,z)*(1-ss(-170,-205,z)),wide=z=>13+46*ss(-205,-262,z);
const shore=(x,z)=>Math.max(Math.abs(x-river(z))-wide(z),-335-z);
export function ground(x,z){
  const d=shore(x,z);if(d<0)return Math.max(-3,d*.3);
  let h=ss(0,9,d)*1.5+fbm(x*.09,z*.09)*ss(1,14,d)*1.5+fbm(x*.021+4,z*.021)*ss(14,110,d)*17;
  h+=ss(70,240,Math.abs(x))*26*fbm(x*.011,z*.011+9)+ss(-470,-560,z)*34*fbm(x*.012+2,z*.012);
  const a=Math.hypot((x+92)/44,(z+205)/40);h+=32*Math.exp(-a*a*1.5)*(.86+.28*fbm(x*.07,z*.07)); // Chhata Pahad
  const q=1-ss(52,86,Math.hypot(x,z+400));h=mix(h,1.6,q);
  const m=1-ss(3,13,Math.hypot(x-SEAT.x,z-SEAT.z));h=mix(h,2.1,m*ss(0,4,d));
  const v=1-ss(9,20,Math.hypot(x-HUT.x-4,z-HUT.z));return mix(h,1.7,v*ss(0,4,d))}

const NOISE=`float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn(p);p=p*2.03+vec2(17.,9.);a*=.5;}return s;}`;

export function createWorld({canvas,quality=1,portraitURL,film=false}){
  const lo=quality<1,R=new T.WebGLRenderer({canvas,antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:film});
  R.toneMapping=T.NeutralToneMapping;R.toneMappingExposure=1;R.shadowMap.enabled=!lo;R.shadowMap.type=T.PCFShadowMap;R.shadowMap.autoUpdate=false;
  const S=new T.Scene(),cam=new T.PerspectiveCamera(40,1,.05,1400);S.fog=new T.FogExp2(0x0a1020,.006);
  // shared uniforms
  const U={t:{value:0},day:{value:0},fogC:{value:C(0)},fogD:{value:.006},sun:{value:V(.2,.06,-1).normalize()},sunC:{value:C(0)},amb:{value:C(0)},g:{value:V(0,0,0)},gl:{value:0},h:{value:V(SEAT.x,4,SEAT.z)},hl:{value:0}};
  const FOG=`uniform vec3 fogC;uniform float fogD;vec3 fogit(vec3 c,float d){return mix(fogC,c,exp(-fogD*fogD*d*d));}`;
  const WARM=`uniform vec3 g;uniform float gl;uniform vec3 h;uniform float hl;vec3 warm(vec3 p){float a=distance(p,g),b=distance(p,h);return vec3(1.,.52,.18)*(gl*1.5/(1.+a*a*.55)+hl*2.4/(1.+b*b*.05));}`;

  /* sky */
  const sky=new T.Mesh(new T.SphereGeometry(900,48,32),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{t:U.t,day:U.day,sun:U.sun},
    vertexShader:`varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`varying vec3 d;uniform float t,day;uniform vec3 sun;${NOISE}
    vec3 tri(vec3 a,vec3 b,vec3 c,float k){return k<.5?mix(a,b,smoothstep(0.,1.,k*2.)):mix(b,c,smoothstep(0.,1.,k*2.-1.));}
    void main(){vec3 n=normalize(d);float e=max(n.y,0.),k=day;
     vec3 top=tri(vec3(.004,.008,.028),vec3(.035,.05,.15),vec3(.12,.25,.5),k),mid=tri(vec3(.012,.024,.07),vec3(.24,.13,.24),vec3(.72,.48,.42),k),low=tri(vec3(.03,.05,.105),vec3(.85,.3,.16),vec3(1.05,.68,.36),k);
     vec3 c=mix(low,mid,smoothstep(0.,.2,e));c=mix(c,top,smoothstep(.1,.72,e));
     float s=max(dot(n,sun),0.);c+=vec3(1.,.42,.14)*pow(s,7.)*.42*smoothstep(.12,.6,k)+vec3(1.,.62,.26)*pow(s,60.)*.9*smoothstep(.3,.8,k);
     float disc=smoothstep(.99895,.99925,s)*smoothstep(-.012,.004,n.y);c+=vec3(5.,3.2,1.5)*disc*smoothstep(.4,.6,k);
     vec2 q=n.xz/(n.y+.16)*1.5;float cl=smoothstep(.5,.86,fbm(q+vec2(t*.006,0.)))*smoothstep(.02,.2,e);
     vec3 cc=mix(vec3(.03,.045,.09),mix(vec3(.75,.3,.28),vec3(1.25,.82,.6),smoothstep(.4,1.,k)),smoothstep(.1,.6,k));c=mix(c,cc,cl*mix(.35,.62,k));
     float st=0.;vec2 a=vec2(atan(n.x,-n.z)*70.,n.y*90.);vec2 i=floor(a),f=fract(a)-.5;float r=h21(i);vec2 o=(vec2(h21(i+3.1),h21(i+7.7))-.5)*.7;
     st=smoothstep(.12*fract(r*91.)+.03,0.,length(f-o))*step(.84,r)*(.55+.45*sin(t*(1.+fract(r*57.)*2.)+r*90.));
     float mw=fbm(vec2(n.x*3.+n.y*2.,n.y*5.-n.x*3.))*smoothstep(.5,.0,abs(n.x*.8+n.y*.55-.5));
     c+=(st*vec3(.9,.95,1.1)*1.3+mw*vec3(.05,.055,.1)*.9)*(1.-smoothstep(.12,.5,k))*smoothstep(.02,.22,e)*(1.-cl);
     gl_FragColor=vec4(c,1.);}`}));sky.frustumCulled=false;S.add(sky);

  /* lights */
  const hemi=new T.HemisphereLight(0x7f9cd8,0x20160f,.35),sun=new T.DirectionalLight(0xffb070,0),fill=new T.DirectionalLight(0x8fa8e0,.3);
  fill.position.set(-60,70,-250);fill.target.position.copy(TOWER);S.add(hemi,sun,sun.target,fill,fill.target);
  fill.castShadow=!lo;fill.shadow.mapSize.set(2048,2048);Object.assign(fill.shadow.camera,{left:-60,right:60,top:60,bottom:-60,near:20,far:320});fill.shadow.bias=-.0006;fill.shadow.normalBias=.12;fill.target.position.y=36;
  const PL=(c,d)=>{const l=new T.PointLight(c,0,d,1.9);S.add(l);return l},gL=PL(0xff9a45,26),hutL=PL(0xffa050,26),seatL=PL(0xffb868,34),tw=[PL(0xffc27a,30),PL(0xffc27a,30),PL(0xffc27a,34)];
  hutL.position.set(HUT.x-3.6,3.1,HUT.z+4.6);

  /* land */
  {const nx=lo?130:210,nz=lo?150:240,g=new T.PlaneGeometry(1,1,nx,nz),p=g.attributes.position,c=[];
   for(let i=0;i<p.count;i++){const u=p.getX(i)*2,v=p.getY(i)+.5,z=mix(40,-620,v),x=Math.sign(u)*Math.pow(Math.abs(u),1.9)*330+river(z)*(1-Math.abs(u)),y=ground(x,z);p.setXYZ(i,x,y,z);
     const n=fbm(x*.2,z*.2),pl=1-ss(50,60,Math.hypot(x,z+400)),w=1-ss(.05,.9,y),k=C(0x33402a).lerp(C(0x6a5a38),n).lerp(C(0x2a2118),w*.85).lerp(C(0xa58d72),pl);
     k.lerp(C(0x7a6248),1-ss(6,11,Math.hypot(x-HUT.x-3,z-HUT.z)));c.push(k.r,k.g,k.b)}
   g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.computeVertexNormals();
   const m=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,roughness:1,side:T.DoubleSide}));m.receiveShadow=true;S.add(m)}

  /* water: planar mirror, stretched and broken by small waves */
  const wsh={name:'w',uniforms:{color:{value:null},tDiffuse:{value:null},textureMatrix:{value:null},...U},
    vertexShader:`uniform mat4 textureMatrix;varying vec4 q;varying vec3 w;void main(){q=textureMatrix*vec4(position,1.);vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`,
    fragmentShader:`uniform sampler2D tDiffuse;varying vec4 q;varying vec3 w;uniform float t,day;${NOISE}${FOG}${WARM}
    void main(){vec3 v=cameraPosition-w;float D=length(v);v/=D;float fd=1./(1.+D*.02);
     vec2 p=w.xz;vec2 n=vec2(vn(p*vec2(.9,2.2)+vec2(t*.35,t*.6))-.5,vn(p*vec2(1.1,2.6)-vec2(t*.3,t*.7)+9.)-.5)+.6*vec2(vn(p*vec2(3.1,6.)+t*.9)-.5,vn(p*vec2(2.7,6.4)-t*.8)-.5);
     float calm=.45+.55*fbm(p*.045+t*.01);n*=calm;vec2 b=q.xy/q.w;vec3 r=vec3(0.);float W=0.;
     for(int i=0;i<6;i++){float k=float(i)/5.-.3;vec2 o=vec2(n.x*.014,(n.y*.05+k*.05*(.35+abs(n.y)))*1.)*(fd*.75+.25);float a=1.-abs(k)*.8;r+=texture2D(tDiffuse,clamp(b+o,.002,.998)).rgb*a;W+=a;}
     r/=W;vec3 N=normalize(vec3(n.x*.22,1.,n.y*.22));float f=.05+.95*pow(1.-max(dot(N,v),0.),3.6);
     vec3 deep=mix(vec3(.004,.009,.017),vec3(.05,.055,.05),day);vec3 c=mix(deep+warm(w)*.05,r*.94,clamp(f*1.15+.06,0.,1.));
     c+=warm(w)*pow(max(0.,n.x+n.y+.25),3.)*.6;
     gl_FragColor=vec4(fogit(c,D),1.);}`};
  const water=new Reflector(new T.PlaneGeometry(700,420),{textureWidth:lo?512:1024,textureHeight:lo?512:1024,clipBias:.002,shader:wsh,multisample:0});
  for(const k in U)water.material.uniforms[k]=U[k]; // keep uniforms shared, the constructor clones them
  water.rotation.x=-Math.PI/2;water.position.set(0,0,-160);S.add(water);

  /* grass and reeds */
  {const N=lo?9000:26000,r=rng(77),g=new T.InstancedBufferGeometry(),pos=[],ix=[];for(let i=0;i<=3;i++){const y=i/3,w=.5*(1-y*y*.96);pos.push(-w,y,0,w,y,0);if(i<3){const a=i*2;ix.push(a,a+1,a+2,a+2,a+1,a+3)}}
   g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(ix);const o=[],a=[];let k=0,G=0;
   while(k<N&&G++<N*30){const z=-2-Math.pow(r(),.9)*330,s=r()<.5?-1:1,d=Math.pow(r(),1.9)*(r()<.3?26:10)+.12,x=river(z)+s*(wide(z)+d);if(z<-335||Math.hypot(x-HUT.x-3,z-HUT.z)<8.5||Math.hypot(x-SEAT.x,z-SEAT.z)<3.4)continue;const reed=d<1.4&&vn(x*.4,z*.12)>.5;
     o.push(x,ground(x,z)-.05,z);a.push(reed?.06+r()*.03:.035+r()*.04,(reed?1.3+r()*1.1:.28+r()*.55),r()*6.28,r());k++}
   g.setAttribute('o',new T.InstancedBufferAttribute(new Float32Array(o),3));g.setAttribute('a',new T.InstancedBufferAttribute(new Float32Array(a),4));g.instanceCount=k;
   const m=new T.Mesh(g,new T.ShaderMaterial({side:T.DoubleSide,uniforms:{...U},vertexShader:`attribute vec3 o;attribute vec4 a;uniform float t;varying float y,s;varying vec3 w;
     void main(){y=position.y;s=a.w;vec3 p=vec3(position.x*a.x,position.y*a.y,0.);float c=cos(a.z),n=sin(a.z);p=vec3(p.x*c,p.y,p.x*n);float b=y*y*a.y*(.28+.22*a.w+.16*sin(t*1.3+o.x*.35+o.z*.22)+.05*sin(t*3.1+a.z));p.x+=b*c*.6+b*.3;p.z+=b*n;p.y-=b*.18;w=p+o;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,
     fragmentShader:`varying float y,s;varying vec3 w;uniform vec3 amb,sunC,sun;${FOG}${WARM}void main(){vec3 c=mix(vec3(.05,.075,.025),mix(vec3(.2,.26,.08),vec3(.36,.3,.12),s),y);float D=distance(w,cameraPosition);vec3 v=normalize(w-cameraPosition);
      vec3 l=amb*(.35+.65*y)+sunC*(.25+1.5*pow(max(dot(v,sun),0.),4.))*y*y;gl_FragColor=vec4(fogit(c*(l+warm(w)*(.3+y)),D),1.);}`}));m.frustumCulled=false;S.add(m)}

  /* trees */
  const sprig=(()=>{const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d'),r=rng(5);x.translate(128,250);
    const leaf=(px,py,a,l,s)=>{x.save();x.translate(px,py);x.rotate(a);x.fillStyle=`rgb(${s},${s},${s})`;x.beginPath();x.moveTo(0,0);x.quadraticCurveTo(l*.34,-l*.45,0,-l);x.quadraticCurveTo(-l*.34,-l*.45,0,0);x.fill();x.strokeStyle=`rgba(255,255,255,.35)`;x.lineWidth=1.4;x.beginPath();x.moveTo(0,-3);x.lineTo(0,-l*.85);x.stroke();x.restore()};
    for(let b=0;b<5;b++){const A=(b-2)*.42;for(let i=2;i<11;i++){const q=i*20*(1-Math.abs(b-2)*.1),px=Math.sin(A)*q,py=-Math.cos(A)*q;for(const s of[-1,1])leaf(px,py,A+s*(1.05-i*.05)+(r()-.5)*.4,34+r()*18,150+r()*95|0)}}
    const t=new T.CanvasTexture(c);t.anisotropy=4;return t})();
  function tree(seed,H,W,leaves,size){const r=rng(seed),B=[],tips=[],up=V(0,1,0);
    const limb=(a,b,r0,r1)=>{const d=b.clone().sub(a),g=new T.CylinderGeometry(r1,r0,d.length(),7,1,true);g.translate(0,d.length()/2,0);g.applyQuaternion(new T.Quaternion().setFromUnitVectors(up,d.normalize()));g.translate(a.x,a.y,a.z);B.push(g)};
    const grow=(p,dir,len,rad,k)=>{let a=p.clone(),d=dir.clone();const n=3;for(let i=0;i<n;i++){d.x+=(r()-.5)*.34;d.z+=(r()-.5)*.34;d.y+=.04;d.normalize();const b=a.clone().addScaledVector(d,len/n);limb(a,b,rad*(1-i/n*.38),rad*(1-(i+1)/n*.38));a=b;if(k<=1)tips.push(a.clone())}
      if(k<=0)return;const m=k>2?4:3;for(let i=0;i<m;i++){const an=i/m*6.28+r()*1.4,sp=.62+r()*.42;const e=d.clone().multiplyScalar(.75).add(V(Math.cos(an)*sp*W,.18*r(),Math.sin(an)*sp*W)).normalize();grow(a,e,len*(.66+r()*.16),rad*.58,k-1)}};
    grow(V(0,-.4,0),V(.05,1,.03).normalize(),H*.3,H*.034,3);
    const pos=[],uv=[],nor=[],sd=[],ix=[];const cen=V(0,H*.62,0);
    for(let i=0;i<leaves;i++){const p=tips[(r()*tips.length)|0].clone().add(V((r()-.5)*1.5,(r()-.5)*1.1,(r()-.5)*1.5).multiplyScalar(size*.95)),s=size*(.7+r()*.6),q=new T.Quaternion().setFromEuler(new T.Euler((r()-.5)*1.9,r()*6.28,(r()-.5)*1.6)),n=p.clone().sub(cen).normalize(),b=pos.length/3,e=r();
      for(const[x,y]of[[-.5,0],[.5,0],[-.5,1],[.5,1]]){const v=V(x*s,(y-.15)*s,0).applyQuaternion(q).add(p);pos.push(v.x,v.y,v.z);uv.push(x+.5,y);nor.push(n.x,n.y,n.z);sd.push(e)}ix.push(b,b+1,b+2,b+2,b+1,b+3)}
    const L=new T.BufferGeometry();L.setAttribute('position',new T.Float32BufferAttribute(pos,3));L.setAttribute('uv',new T.Float32BufferAttribute(uv,2));L.setAttribute('normal',new T.Float32BufferAttribute(nor,3));L.setAttribute('sd',new T.Float32BufferAttribute(sd,1));L.setIndex(ix);
    return{wood:mergeGeometries(B),leaf:L}}
  const leafM=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{...U,m:{value:sprig}},vertexShader:`attribute float sd;uniform float t;varying vec2 u;varying vec3 n,w;varying float s;
    void main(){u=uv;s=sd;mat4 M=modelMatrix;
    #ifdef USE_INSTANCING
    M=M*instanceMatrix;
    #endif
    vec4 p=M*vec4(position,1.);n=normalize(mat3(M)*normal);p.xyz+=vec3(sin(t*1.1+p.x*.5+sd*6.)*.05,sin(t*1.7+sd*9.)*.03,cos(t*.9+p.z*.5)*.04)*(1.+uv.y);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`,
    fragmentShader:`uniform sampler2D m;varying vec2 u;varying vec3 n,w;varying float s;uniform vec3 amb,sunC,sun;${FOG}${WARM}void main(){vec4 x=texture2D(m,u);if(x.a<.45)discard;vec3 c=mix(vec3(.075,.12,.04),vec3(.2,.2,.06),s)*x.r*1.5;float D=distance(w,cameraPosition);vec3 v=normalize(w-cameraPosition);
     float up=.35+.65*clamp(n.y*.5+.5,0.,1.);vec3 l=amb*up+sunC*(max(dot(n,sun),0.)*.9+pow(max(dot(v,sun),0.),5.)*1.6);gl_FragColor=vec4(fogit(c*(l+warm(w)*1.25*(.4+.6*max(0.,-n.y+.6))),D),1.);}`});
  const bark=new T.MeshStandardMaterial({color:0x4a382b,roughness:1});
  {const P=[tree(11,11,1,lo?420:900,1.7),tree(23,14,.85,lo?420:900,1.9),tree(37,9,1.25,lo?380:800,1.6)],r=rng(9),sp=[[],[],[]],M=new T.Matrix4(),want=lo?100:190;let k=0,G=0;
   while(k<want&&G++<9000){const z=-14-r()*490,x=(r()<.5?-1:1)*(wide(z)+7+Math.pow(r(),1.6)*105)+river(z);if(shore(x,z)<6||Math.hypot(x,z+400)<68||Math.hypot(x-TREE.x,z-TREE.z)<17||Math.hypot(x-HUT.x-3,z-HUT.z)<13||(x<-8&&x>-34&&z>-152&&z<-128)||(z<-440&&Math.abs(x)<50&&r()<.5))continue;const s=.75+r()*.65;M.compose(V(x,ground(x,z)-.1,z),new T.Quaternion().setFromEuler(new T.Euler(0,r()*6.28,0)),V(s,s*(.9+r()*.25),s));sp[(r()*3)|0].push(M.clone());k++}
   protos.trees=P;protos.sprig=sprig;P.forEach((p,i)=>{for(const[g,m]of[[p.wood,bark],[p.leaf,leafM]]){const I=new T.InstancedMesh(g,m,sp[i].length);sp[i].forEach((q,j)=>I.setMatrixAt(j,q));I.frustumCulled=false;S.add(I)}});
   const h=tree(4,15,1.25,lo?2600:6500,1.35);for(const[g,m]of[[h.wood,bark],[h.leaf,leafM]]){const x=new T.Mesh(g,m);x.position.set(TREE.x,ground(TREE.x,TREE.z)-.2,TREE.z);S.add(x)}}

  /* seat stone */
  {const g=mergeVertices((q=>(q.deleteAttribute('normal'),q.deleteAttribute('uv'),q))(new T.IcosahedronGeometry(1,24))),p=g.attributes.position;for(let i=0;i<p.count;i++){const v=V(p.getX(i),p.getY(i),p.getZ(i)),k=1+.22*(fbm(v.x*1.7+5,v.z*1.7+v.y)-.5);p.setXYZ(i,v.x*2.9*k,Math.min(v.y,.42)*1.25*k,v.z*1.7*k)}g.computeVertexNormals();
   const m=new T.Mesh(g,new T.MeshStandardMaterial({color:0x6e6155,roughness:.95}));m.position.set(SEAT.x,ground(SEAT.x,SEAT.z)+.1,SEAT.z);m.rotation.y=.7;S.add(m)}

  /* the village: mud walls, thatch, one lit doorway */
  {const wall=new T.MeshStandardMaterial({color:0xb08a63,roughness:1}),th=new T.MeshStandardMaterial({color:0x7a6138,roughness:1}),glow=new T.MeshBasicMaterial({color:C(0xff8a35).multiplyScalar(2.1)}),dim=new T.MeshBasicMaterial({color:C(0xff7a28).multiplyScalar(.7)}),wood=new T.MeshStandardMaterial({color:0x4a3524,roughness:1});
   const hut=(x,z,ry,s,lit)=>{const G=new T.Group(),W=6.4,D=4.6,H=2.3;const add=(g,m,a,b,c)=>{const k=new T.Mesh(g,m);k.position.set(a,b,c);G.add(k);return k};
     const bg=new T.BoxGeometry(W,H,D,14,6,10),p=bg.attributes.position;for(let i=0;i<p.count;i++){const n=(vn(p.getX(i)*1.4+x,p.getY(i)*1.6+p.getZ(i))-.5)*.16;p.setX(i,p.getX(i)*(1+n*.12));p.setZ(i,p.getZ(i)*(1+n*.2))}bg.computeVertexNormals();add(bg,wall,0,H/2,0);
     add(new T.BoxGeometry(W+1,.35,D+1.4),wall,0,.1,.3);
     // thatch: many thin overlapping bundles
     const B=[],r=rng((x*31|0)+97);for(const sd of[-1,1])for(let j=0;j<7;j++)for(let i=0;i<34;i++){const L=1.05+r()*.35,g=new T.ConeGeometry(.17+r()*.07,L,5,1);g.translate(0,-L/2,0);g.rotateX(-sd*(.92+r()*.08));const k=j/7;g.translate((i/33-.5)*(W+1.5)+(r()-.5)*.12,H+2.15-k*2.2+(r()-.5)*.06,sd*(k*2.9+.02));B.push(g)}
     add(mergeGeometries(B),th,0,0,0);const gb=new T.Shape([new T.Vector2(-D/2,0),new T.Vector2(D/2,0),new T.Vector2(0,1.9)]),gg=new T.ShapeGeometry(gb);for(const q of[-1,1]){const k=add(gg,wall,q*W/2,H,0);k.rotation.y=q*Math.PI/2;k.material=wall}
     add(new T.PlaneGeometry(1.05,1.75),lit?glow:dim,-.6,1.0,D/2+.06);add(new T.PlaneGeometry(.5,.5),lit?glow:dim,1.7,1.45,D/2+.06);
     for(const q of[-1.18,-.02])add(new T.BoxGeometry(.12,1.9,.14),wood,q,1.05,D/2+.08);add(new T.BoxGeometry(1.4,.14,.16),wood,-.6,1.98,D/2+.08);for(const q of[-2.9,2.9])add(new T.CylinderGeometry(.07,.09,2.2,6),wood,q,1.1,D/2+1.35);
     G.position.set(x,ground(x,z)-.05,z);G.rotation.y=ry;G.scale.setScalar(s);S.add(G)};
   hut(HUT.x,HUT.z,-.75,1,1);hut(HUT.x+9.5,HUT.z-6,-.35,.92,0);hut(HUT.x+3,HUT.z-14,-.95,.86,0);hut(HUT.x+13,HUT.z+6,-1.25,.9,0)}

  /* Jaitkham */
  const flagU={up:{value:0}};const tower=new T.Group();
  {const white=new T.MeshStandardMaterial({color:0xf3eee6,roughness:.72}),shade=new T.MeshStandardMaterial({color:0xcfc8bd,roughness:.85}),dark=new T.MeshStandardMaterial({color:0x1d2126,roughness:.25,metalness:.3}),lit=new T.MeshBasicMaterial({color:0xffffff});tower.userData.lit=lit;
   const add=(g,m,x=0,y=0,z=0)=>{const k=new T.Mesh(g,m);k.position.set(x,y,z);k.castShadow=k.receiveShadow=true;tower.add(k);return k};
   const K=[[0,31.5],[8,24.6],[16,18.7],[25,12.7],[36,8.4],[45,7.1],[52,7.5],[58,8.9],[63,11],[67,13.1],[70.5,15]],prof=y=>{let i=1;while(i<K.length-1&&y>K[i][0])i++;const[a,b]=K[i-1],[c,d]=K[i],p=K[i-2]||[a-(c-a),b+(b-d)],q=K[i+1]||[c+(c-a),d+(d-b)],t=(y-a)/(c-a),h=c-a,m0=(d-p[1])/(c-p[0])*h,m1=(q[1]-b)/(q[0]-a)*h;return(2*t**3-3*t*t+1)*b+(t**3-2*t*t+t)*m0+(-2*t**3+3*t*t)*d+(t**3-t*t)*m1};
   // eight sweeping fins
   const fin=()=>{const n=60,pos=[],ix=[];for(let i=0;i<=n;i++){const y=i/n*70.5,o=prof(y),end=ss(62,70.5,y),dep=mix(mix(4.6,1.9,ss(0,34,y)),.15,end*end),w=mix(1.15,.62,ss(0,40,y))*(1-.55*end);for(const[q,s]of[[o,-1],[o,1],[o-dep,1],[o-dep,-1]])pos.push(q,y+(q===o?0:-end*1.2),s*w/2)}
     for(let i=0;i<n;i++)for(let j=0;j<4;j++){const a=i*4+j,b=i*4+(j+1)%4;ix.push(a,a+4,b,b,a+4,b+4)}const t=n*4;ix.push(t,t+2,t+1,t,t+3,t+2);let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(ix);g=g.toNonIndexed();g.computeVertexNormals();return g};
   const F=fin();F.computeVertexNormals();for(let i=0;i<8;i++){const m=add(F,white);m.rotation.y=(i+.5)/8*Math.PI*2}
   const lathe=(pts,seg=72)=>new T.LatheGeometry(pts.map(p=>new T.Vector2(p[0],p[1])),seg);
   add(lathe([[5.5,0],[5.4,30],[5.2,46],[5.3,66]]),white);
   const ring=(y,r,h,over=.5)=>{add(lathe([[4.8,y-2.2],[r-.9,y-.35],[r,y],[r,y+h],[r-.28,y+h],[r-.28,y+.25],[4.8,y+.25]]),white);const rg=[];for(let i=0;i<48;i++){const a=i/48*6.283,g=new T.CylinderGeometry(.035,.035,.55,4);g.translate(Math.cos(a)*(r-.14),y+h+.27,Math.sin(a)*(r-.14));rg.push(g)}add(mergeGeometries(rg),shade);const tr=add(new T.TorusGeometry(r-.14,.05,5,72),shade,0,y+h+.55);tr.rotation.x=Math.PI/2;
     const l=new T.Mesh(lathe([[r-1.1,y-.5],[r-1.5,y-.62]],72),lit);tower.add(l)};
   ring(16.2,18.4,1.7);ring(25.4,12.3,1.5);ring(36.4,8.3,1.3);ring(57,7.3,1.4);
   add(lathe([[5.2,60],[6,63.6],[10.6,66],[11,66.4],[11,67.7],[10.6,67.7],[10.6,66.8],[0,66.8]]),white);{const l=new T.Mesh(lathe([[6.4,63.6],[10.1,65.6]]),lit);tower.add(l)}
   add(lathe([[1.9,66.8],[1.9,70.6],[2.25,70.7],[2.25,71],[1.6,71.4],[1.5,73],[1.05,74.2],[.4,75],[.22,76.2],[0,77]],32),white);
   // drum hall and entrance canopies
   add(lathe([[17,0],[17,14.2],[17.8,15.4]]),white);const win=[],wl=[];for(let i=0;i<56;i++){const a=i/56*6.283;if(i%7>4)continue;const g=new T.BoxGeometry(1,1.5,.2);g.rotateY(-a+Math.PI/2);g.translate(Math.cos(a)*17.03,11,Math.sin(a)*17.03);win.push(g)}{const l=new T.Mesh(mergeGeometries(win),lit);tower.add(l)}
   for(let i=0;i<8;i++){const a=i/8*6.283,s=14,G=new T.BufferGeometry(),n=12,p=[],ix=[];for(let u=0;u<=n;u++)for(let v=0;v<=6;v++){const x=(u/n-.5)*s*(.55+.45*v/6),k=Math.abs(u/n-.5)*2,z=16.5+v/6*9.5,y=7.6-k*3.6-(v/6)*1.0+Math.pow(k,3)*1.4;p.push(x,y,z)}for(let u=0;u<n;u++)for(let v=0;v<6;v++){const q=u*7+v;ix.push(q,q+1,q+7,q+7,q+1,q+8)}G.setAttribute('position',new T.Float32BufferAttribute(p,3));G.setIndex(ix);G.computeVertexNormals();const m=add(G,i%1?white:tower.userData.can||(tower.userData.can=new T.MeshStandardMaterial({color:0xe9e2d8,roughness:.8,side:T.DoubleSide})));m.rotation.y=a+Math.PI/2;
     const d=new T.Mesh(new T.PlaneGeometry(6.4,5),lit);d.position.set(Math.cos(a)*17.12,2.6,Math.sin(a)*17.12);d.rotation.y=-a+Math.PI/2;tower.add(d);const bars=[];for(let q=-3;q<=3;q++){const b=new T.BoxGeometry(.16,5,.16);b.translate(q*1.06,0,0);bars.push(b)}bars.push(new T.BoxGeometry(6.5,.16,.16));const b=add(mergeGeometries(bars),dark,Math.cos(a)*17.2,2.6,Math.sin(a)*17.2);b.rotation.y=-a+Math.PI/2}
   // lift shaft facing the water, round windows
   add(new T.BoxGeometry(2.3,66,.5),dark,0,33,5.35);for(const x of[-1.35,1.35])add(new T.BoxGeometry(.4,66,.8),white,x,33,5.4);for(let y=4;y<64;y+=2.6){const b=add(new T.BoxGeometry(2.3,.09,.56),shade,0,y,5.36)}
   {const o=[];for(const a of[.72,-.72,2.4,-2.4])for(let y=19;y<63;y+=4.2){const g=new T.CylinderGeometry(.36,.36,.12,14);g.rotateX(Math.PI/2);g.translate(0,y,5.36);g.rotateY(a);o.push(g)}const l=new T.Mesh(mergeGeometries(o),lit);tower.add(l)}
   // plinth, steps to the water, balustrade
   add(lathe([[40,-.4],[40,.0],[36.5,.0],[36.5,.55],[35.8,.55],[35.8,0],[0,0]],8*9),shade);for(let i=0;i<9;i++)add(new T.BoxGeometry(26-i*.2,.34,1.1),shade,0,-.1-i*.19,55.2+i*1.05);add(new T.BoxGeometry(24,.3,20),shade,0,-.12,45);
   // flag
   add(new T.CylinderGeometry(.09,.13,11,8),shade,0,82);const fg=new T.PlaneGeometry(9,5.4,40,18);fg.translate(4.5,0,0);
   const fm=new T.Mesh(fg,new T.ShaderMaterial({side:T.DoubleSide,uniforms:{...U,...flagU},vertexShader:`uniform float t,up;varying vec3 n,w;varying float k;void main(){vec3 p=position;float u=p.x/9.;p.y*=1.-u*.32;float a=u*.95;p.z+=(sin(u*7.-t*3.6+p.y*.35)*.95+sin(u*13.-t*5.3)*.3)*a;p.y+=sin(u*5.-t*2.9)*.35*a-u*u*.7;p.x*=.95;
     k=cos(u*7.-t*3.6+p.y*.35);p.xyz*=.35+.65*smoothstep(0.,.12,up);p.y+=mix(-7.2,2.6,up);vec4 q=modelMatrix*vec4(p,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}`,
     fragmentShader:`uniform vec3 amb,sunC;uniform float day,up;varying vec3 n,w;varying float k;${FOG}void main(){if(up<.01)discard;vec3 c=vec3(1.,.985,.96)*mix(.3,(.78+.13*k),smoothstep(.15,.75,day));gl_FragColor=vec4(fogit(c,distance(w,cameraPosition)*.6),1.);}`}));fm.position.set(.1,82,0);tower.add(fm);
   tower.position.copy(TOWER);tower.scale.setScalar(1);S.add(tower)}
  tw[0].position.set(0,24,-400+21);tw[1].position.set(0,36,-400+12);tw[2].position.set(0,62,-400+14);

  /* lamps: clay bowls with living flames */
  const LAMPS=8,bowl=(()=>{const g=new T.LatheGeometry([[0,-.02],[.13,0],[.24,.07],[.3,.17],[.31,.2],[.28,.2],[.24,.13],[0,.1]].map(p=>new T.Vector2(...p)),40),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),y=p.getY(i),a=Math.atan2(z,x),k=Math.pow(Math.max(0,Math.cos(a-Math.PI/2)),7)*ss(.05,.2,y);p.setXYZ(i,x*(1-k*.25),y+k*.035,z*(1+k*.42))}g.computeVertexNormals();return g})();
  const bowls=new T.InstancedMesh(bowl,new T.MeshStandardMaterial({color:0xa9532c,roughness:.8,emissive:0xff5a14,emissiveIntensity:0}),LAMPS);bowls.frustumCulled=false;S.add(bowls);
  const quad=new T.PlaneGeometry(1,1),mkI=(n,frag,extra={})=>{const g=new T.InstancedBufferGeometry();g.index=quad.index;g.attributes.position=quad.attributes.position;g.attributes.uv=quad.attributes.uv;g.setAttribute('o',new T.InstancedBufferAttribute(new Float32Array(n*4),4).setUsage(T.DynamicDrawUsage));g.setAttribute('l',new T.InstancedBufferAttribute(new Float32Array(n*2),2).setUsage(T.DynamicDrawUsage));g.instanceCount=n;
    const m=new T.Mesh(g,new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{...U,asp:{value:V(1,1,0)},...extra},vertexShader:`attribute vec4 o;attribute vec2 l;uniform vec3 asp;varying vec2 u;varying float L,s,D;void main(){u=uv*2.-1.;L=l.x;s=l.y;vec4 p=viewMatrix*vec4(o.xyz,1.);vec2 q=position.xy*asp.xy*o.w;q.y+=asp.z*o.w;p.xyz+=vec3(q,0.);p.z+=.05*o.w;D=-p.z;gl_Position=projectionMatrix*p;}`,fragmentShader:`varying vec2 u;varying float L,s,D;uniform float t,day;${NOISE}${frag}`}));m.frustumCulled=false;S.add(m);return m};
  const flames=mkI(LAMPS,`void main(){float y=u.y*.5+.5;float w=(vn(vec2(s*9.,y*2.2-t*2.6))-.5)*.55*y*y+(vn(vec2(s*5.+t*1.3,3.))-.5)*.25*y;float x=u.x-w;float g=clamp(L,0.,1.);float h=.86*(.45+.55*g)*(1.+.07*sin(t*9.+s*20.));float yy=y/h;float r=.62*pow(max(yy,0.),.42)*pow(max(1.-yy,0.),.85)*1.5;float d=abs(x)/max(r,.001);float a=smoothstep(1.,.35,d)*step(yy,1.)*smoothstep(0.,.05,yy);
     vec3 c=mix(vec3(2.6,.75,.12),vec3(4.2,2.7,1.15),smoothstep(.95,.1,d)*smoothstep(1.,.25,yy));c=mix(c,vec3(.25,.4,1.3),smoothstep(.16,.02,yy)*.7);gl_FragColor=vec4(c*a*smoothstep(.02,.35,L),1.);}`);flames.material.uniforms.asp.value.set(.34,.62,.24);
  const halos=mkI(LAMPS,`void main(){float d=length(u);float a=pow(max(0.,1.-d),2.6)*(.85+.1*sin(t*7.+s*30.)+.05*sin(t*13.+s*9.));gl_FragColor=vec4(vec3(1.,.44,.12)*a*L*.5,1.);}`);halos.material.uniforms.asp.value.set(4.2,4.2,.2);halos.material.depthTest=false;

  /* equal lights */
  const NE=lo?420:900,eq=mkI(NE,`void main(){float d=length(u);float c=smoothstep(.2,.0,d),a=pow(max(0.,1.-d),3.);float f=.82+.18*sin(t*(2.+s*3.)+s*40.);float fog=exp(-D*D*.000022);gl_FragColor=vec4((vec3(4.2,2.5,1.)*c+vec3(1.,.42,.12)*a*.75)*f*L*fog,1.);}`);eq.material.uniforms.asp.value.set(1.5,1.5,0);
  const E=[];{const r=rng(31),n=NE*1.0;for(let i=0;i<NE;i++){const a=i*2.39996,q=Math.sqrt((i+.5)/n)*47;E.push({x:Math.cos(a)*q*1.05,z:-287+Math.sin(a)*q*.86,h:.7+Math.pow(r(),1.25)*19,s:r(),d:0,v:0})}}

  /* fireflies and drifting sparks */
  const NF=lo?220:520,ff=mkI(NF,`void main(){float d=length(u);float b=pow(.5+.5*sin(t*(1.+s*1.6)+s*80.),3.);gl_FragColor=vec4((vec3(2.6,2.,.7)*smoothstep(.3,0.,d)+vec3(.7,.5,.12)*pow(max(0.,1.-d),3.))*b*L,1.);}`);ff.material.uniforms.asp.value.set(.22,.22,0);
  const FF=[];{const r=rng(51);let G=0;while(FF.length<NF&&G++<9999){const z=-6-r()*235,s=r()<.5?-1:1,x=river(z)+s*(wide(z)*.72+Math.pow(r(),1.5)*22);FF.push([x,Math.max(0,ground(x,z))+.4+r()*3.6,z,r()])}}

  /* mist */
  const NM=lo?16:30,mist=mkI(NM,`void main(){float d=length(u*vec2(1.,1.));float n=fbm(u*vec2(2.2,1.6)+vec2(s*50.+t*.03,s*20.));float a=smoothstep(1.,.1,d)*smoothstep(.25,.8,n)*L*smoothstep(2.,14.,D);vec3 c=mix(vec3(.1,.14,.24),vec3(1.,.62,.42),smoothstep(.15,.7,day));gl_FragColor=vec4(c*a*.2,1.);}`);mist.material.uniforms.asp.value.set(3.6,.62,.1);
  const MS=[];{const r=rng(71);for(let i=0;i<NM;i++){const z=-26-i/NM*330;MS.push([river(z)+(r()-.5)*wide(z)*1.7,.9+r()*1.2,z,9+r()*9,r()])}}

  /* Baba Ji: the devotional picture itself. Sparks carry its own colours to their own places, then the untouched picture takes over. */
  const PH=4.4,pic={ready:null,mesh:null,pts:null,halo:null},pU={form:{value:0},show:{value:0},fade:{value:0}},pc=V(SEAT.x,ground(SEAT.x,SEAT.z)+.55+PH/2,SEAT.z);
  const picG=new T.Group();picG.position.copy(pc);S.add(picG);
  pic.halo=new T.Mesh(new T.PlaneGeometry(15,15),new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{...U,...pU},vertexShader:`varying vec2 u;void main(){u=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`varying vec2 u;uniform float t,form,show,fade;${NOISE}void main(){vec2 p=u-vec2(0.,.12);float d=length(p),a=atan(p.y,p.x);float r=.55*vn(vec2(a*7.,t*.12))+.45*vn(vec2(a*17.+4.,t*.2+7.));float ray=pow(r,2.2)*smoothstep(1.,.12,d)*smoothstep(.05,.3,d);float disc=smoothstep(.31,.295,d)*.35+smoothstep(.02,.0,abs(d-.305))*.9;float g=pow(max(0.,1.-d),2.4);
      vec3 c=vec3(1.,.56,.2)*g*.75+vec3(1.,.66,.3)*ray*.9+vec3(1.,.72,.36)*disc*show;gl_FragColor=vec4(c*(.35*form+.4*show)*fade,1.);}`}));pic.halo.position.z=-.25;picG.add(pic.halo);
  pic.ready=new Promise((ok,no)=>new T.TextureLoader().load(portraitURL,tx=>{tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=8;const I=tx.image,ar=I.width/I.height;
    pic.mesh=new T.Mesh(new T.PlaneGeometry(PH*ar,PH),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{m:{value:tx},...pU},vertexShader:`varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`varying vec2 u;uniform sampler2D m;uniform float show,fade;void main(){vec4 c=texture2D(m,u);gl_FragColor=vec4(c.rgb*.86,c.a*show*fade);}`}));picG.add(pic.mesh);
    const N=lo?9000:22000,w=150,h=Math.round(w/ar),c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(I,0,0,w,h);const D=x.getImageData(0,0,w,h).data,L=[];for(let i=0;i<w*h;i++)if(D[i*4+3]>200)L.push(i);
    const r=rng(3),pos=[],col=[],sd=[],k=C(0);for(let i=0;i<N;i++){const q=L[(r()*L.length)|0],px=(q%w+r())/w-.5,py=.5-(((q/w)|0)+r())/h;pos.push(px*PH*ar,py*PH,0);k.setRGB(D[q*4]/255,D[q*4+1]/255,D[q*4+2]/255,T.SRGBColorSpace);col.push(k.r,k.g,k.b);sd.push(r(),r(),r())}
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('col',new T.Float32BufferAttribute(col,3));g.setAttribute('sd',new T.Float32BufferAttribute(sd,3));
    pic.pts=new T.Points(g,new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{...U,...pU,px:{value:1}},vertexShader:`attribute vec3 col,sd;uniform float t,form,show,fade,px;varying vec3 c;varying float a;void main(){float f=smoothstep(0.,1.,clamp(form*1.55-sd.x*.35-(position.y/4.4+.5)*.2,0.,1.));
      float an=sd.y*6.283+t*(.12+.2*sd.z)+(1.-f)*2.6,R=2.6+7.*sd.x;vec3 far=vec3(cos(an)*R,-1.6+sd.z*8.+sin(t*.5+sd.y*30.)*.5,sin(an)*R*.55);vec3 p=mix(far,position+vec3(0.,0.,.03),f);p+=vec3(sin(t*1.7+sd.y*40.),cos(t*1.3+sd.x*40.),0.)*.012*f;
      float out_=1.-fade;p.y+=out_*(1.+sd.x*4.)*step(.5,form);c=mix(vec3(1.,.55,.18)*1.4,col*1.0+vec3(.05,.025,.0),f);a=(.25+.75*f)*smoothstep(0.,.08,form)*(1.-show*.96)*(1.-out_*out_);a*=mix(.4+.6*sin(t*2.+sd.z*50.)*sin(t*2.+sd.z*50.),1.,f);vec4 q=modelViewMatrix*vec4(p,1.);gl_PointSize=px*mix(.05,.042,f)*(.7+.6*sd.z)/-q.z;gl_Position=projectionMatrix*q;}`,
      fragmentShader:`varying vec3 c;varying float a;void main(){float d=length(gl_PointCoord*2.-1.);gl_FragColor=vec4(c*smoothstep(1.,.2,d)*a,1.);}`}));pic.pts.frustumCulled=false;picG.add(pic.pts);ok()},undefined,no));

  /* birds */
  const NB=13,bg=new T.InstancedBufferGeometry();bg.setAttribute('position',new T.Float32BufferAttribute([0,0,-.35,0,0,.35,1.5,0,.1, 0,0,-.35,0,0,.35,-1.5,0,.1],3));{const r=rng(91),o=[];for(let i=0;i<NB;i++)o.push(r()*60-30,r()*18,r()*40,r());bg.setAttribute('o',new T.InstancedBufferAttribute(new Float32Array(o),4))}bg.instanceCount=NB;
  const birds=new T.Mesh(bg,new T.ShaderMaterial({side:T.DoubleSide,transparent:true,uniforms:{...U,go:{value:0}},vertexShader:`attribute vec4 o;uniform float t,go;void main(){float x=-120.+go*230.;float f=sin(t*7.+o.w*20.);vec3 p=position;p.y+=abs(p.x)*f*.55;p.x*=1.-abs(f)*.15;p=vec3(p.z,p.y,p.x);gl_Position=projectionMatrix*viewMatrix*vec4(p*.75+o.xyz+vec3(x,56.+sin(t*.4+o.w*9.)*2.,-385.),1.);}`,fragmentShader:`uniform float day;void main(){gl_FragColor=vec4(vec3(.06,.035,.05),smoothstep(.35,.55,day));}`}));birds.frustumCulled=false;S.add(birds);

  /* camera path */
  const KEYS=[[0,[0,1.2,2.4],[0,.34,0]],[.45,[0,1.1,2.1],[0,.5,-1.5]],[1,[0,2,-13],[9,2.6,-60]],[1.5,[3,2.3,-32],[17,3.1,-59]],[1.85,[1,2.5,-60],[6,3.4,-100]],[2.1,[-3,2.7,-108],[-19,4.4,-149]],[2.45,[-13.2,3.3,-140.4],[pc.x,pc.y-.1,pc.z],1],[2.86,[-13.9,3.5,-141.4],[pc.x,pc.y-.1,pc.z],1],[3.08,[-1,5,-180],[0,.6,-199]],[3.9,[0,4.7,-183],[0,.6,-200]],[4.2,[0,3.6,-221],[0,4.4,-290]],[4.75,[0,4,-232],[0,6,-300]],[5.15,[-7,3,-244],[0,33,-400]],[5.8,[7,2.6,-258],[0,37,-400]],[6.25,[0,4,-256],[0,36,-400]],[7,[0,7,-246],[0,35,-400]]];
  const path=s=>{let i=1;while(i<KEYS.length-1&&s>KEYS[i][0])i++;const a=KEYS[i-1],b=KEYS[i],p=KEYS[i-2]||a,q=KEYS[i+1]||b,h=b[0]-a[0],t=clamp((s-a[0])/h),o=[];for(const w of[1,2])for(let k=0;k<3;k++){const m0=a[3]?0:(b[w][k]-p[w][k])/Math.max(.001,b[0]-p[0])*h*.72,m1=b[3]?0:(q[w][k]-a[w][k])/Math.max(.001,q[0]-a[0])*h*.72;o.push((2*t**3-3*t*t+1)*a[w][k]+(t**3-2*t*t+t)*m0+(-2*t**3+3*t*t)*b[w][k]+(t**3-t*t)*m1)}return o};
  const guide=s=>{ // the one small lamp that leads the way
    const K=[[0,0,0],[.45,0,0],[1,1.2,-20],[1.5,7,-42],[1.85,1,-72],[2.1,-8,-122],[2.45,-15.6,-142.6],[2.85,-15.6,-142.6],[3.08,0,-186],[4.2,0,-229],[4.75,0,-240],[5.15,-3,-253],[5.8,3.4,-266],[7,1,-262]];let i=1;while(i<K.length-1&&s>K[i][0])i++;const a=K[i-1],b=K[i],t=ss(a[0],b[0],s);return[mix(a[1],b[1],t),mix(a[2],b[2],t)]};

  let W=1,H=1,tall=false;const seven=[];
  function place(){for(let i=0;i<7;i++){const x=tall?2.05*Math.sin(i*1.12+.35):(i-3)*1.72,z=tall?-190.6-i*2.35:-196.4-3.2*Math.cos((i-3)*.48);seven[i]=V(x,0,z)}}
  const comp=new EffectComposer(R,new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,samples:lo?2:4}));comp.addPass(new RenderPass(S,cam));
  const bloom=new UnrealBloomPass(new T.Vector2(1,1),.42,.72,.92);comp.addPass(bloom);comp.addPass(new OutputPass());
  const grade=new ShaderPass({uniforms:{tDiffuse:{value:null},t:U.t,day:U.day,asp:{value:1}},vertexShader:`varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`,fragmentShader:`varying vec2 u;uniform sampler2D tDiffuse;uniform float t,day,asp;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
    void main(){vec3 c=texture2D(tDiffuse,u).rgb;vec2 p=(u-.5)*vec2(min(asp,1.4),1.);c*=1.-smoothstep(.35,.95,length(p))*.5;c+=(h(gl_FragCoord.xy+fract(t)*91.)-.5)*.022;gl_FragColor=vec4(c,1.);}`});comp.addPass(grade);
  function size(w,h,dpr){W=w;H=h;tall=w/h<.86;R.setPixelRatio(dpr);R.setSize(w,h,false);comp.setPixelRatio(dpr);comp.setSize(w,h);cam.aspect=w/h;cam.fov=tall?56:mix(50,38,ss(.9,1.6,w/h));cam.updateProjectionMatrix();grade.uniforms.asp.value=w/h;const k=lo?.5:.75;water.getRenderTarget().setSize(Math.min(1400,w*dpr*k)|0,Math.min(1400,h*dpr*k)|0);place();if(pic.pts)pic.pts.material.uniforms.px.value=h*dpr/(2*Math.tan(cam.fov*Math.PI/360))}
  pic.ready.then(()=>size(W,H,R.getPixelRatio()),()=>{});

  const M=new T.Matrix4(),q0=new T.Quaternion(),tmp=C(0);let lastSh=-1;
  const lerp3=(o,a,b,c,k)=>{o.set(a);k<.5?o.lerp(tmp.set(b),k*2):o.set(b).lerp(tmp.set(c),k*2-1);return o};
  function setI(m,i,x,y,z,s,l,sd){const o=m.geometry.attributes.o.array,b=m.geometry.attributes.l.array;o[i*4]=x;o[i*4+1]=y;o[i*4+2]=z;o[i*4+3]=s;b[i*2]=l;b[i*2+1]=sd}
  const done=m=>{m.geometry.attributes.o.needsUpdate=m.geometry.attributes.l.needsUpdate=true};

  /* state: t seconds, s place on the journey 0..7, lit 0..1 first flame, lamps[7] 0..1, form/show/fade the picture, equal 0..1, settle 0..1, flag 0..1, day 0..1, sway [x,y] */
  function draw(st){const t=st.t,s=st.s,day=st.day;U.t.value=t;U.day.value=day;
    const el=mix(-.05,.115,ss(.3,1,day)),az=tall?.085:.2;U.sun.value.set(az,el,-1).normalize();
    lerp3(U.fogC.value,0x080f1f,0x3d2234,0xc98a63,day);U.fogD.value=mix(.0062,.0021,ss(0,1,day));S.fog.color.copy(U.fogC.value);S.fog.density=U.fogD.value;
    lerp3(U.amb.value,0x2a3b63,0x5a4a68,0xc3a99a,day);U.sunC.value.set(0xffa860).multiplyScalar(ss(.4,1,day)*1.9);
    lerp3(hemi.color,0x5574b8,0x8a6fa0,0xffd9bd,day);hemi.intensity=mix(.42,1.15,day);hemi.groundColor.set(0x1c140f).lerp(tmp.set(0x7a5a44),day);
    sun.position.copy(U.sun.value).multiplyScalar(300);sun.position.y+=22;sun.position.z-=0;sun.target.position.set(0,20,-200);sun.intensity=ss(.4,1,day)*2.6;
    lerp3(fill.color,0x8fa8e6,0xb59ac8,0xffd2a8,day);fill.intensity=mix(.4,1.25,day);
    const p=path(s),dr=film?1:.7;cam.position.set(p[0]+Math.sin(t*.23)*.05*dr+st.sway[0]*.5,p[1]+Math.sin(t*.31)*.03*dr-st.sway[1]*.2,p[2]);let ly=p[4],lx=p[3],lz=p[5];const hb=ss(2.12,2.4,s)*(1-ss(2.88,3.02,s));if(tall)ly-=1.05*hb;else{lx-=1.55*hb;lz+=1.7*hb}
    
    cam.lookAt(lx+st.sway[0]*.2,ly,lz);sky.position.copy(cam.position);
    const [gx,gz]=guide(s),bob=Math.sin(t*.9)*.018,gs=mix(1,1.5,ss(.5,1.2,s)),gf=1-ss(3.02,3.12,s)*(1-ss(4.0,4.15,s));
    const fl=.9+.06*Math.sin(t*8.1)+.05*Math.sin(t*13.7);
    U.g.value.set(gx,.5*gs,gz);U.gl.value=st.lit*fl*gf;gL.position.set(gx,.95*gs,gz+.25);gL.intensity=st.lit*5*fl*gf*gs;
    U.hl.value=(st.form*.35+st.show*.65)*st.fade;seatL.position.set(pc.x+1.6,pc.y+.9,pc.z+2);seatL.intensity=U.hl.value*60;hutL.intensity=26*(1-day)*fl*ss(.6,1.1,s)*(1-ss(2,2.3,s));
    const S7=ss(2.92,3.08,s)*(1-ss(4.05,4.3,s));let sum=0;
    for(let i=0;i<LAMPS;i++){const g=i===7,a=g?0:seven[i],x=g?gx:a.x+Math.sin(t*.35+i)*.05,z=g?gz:a.z,y=(g?bob:Math.sin(t*.8+i*1.7)*.02)-.03,k=g?gs*Math.max(.001,gf):1.75*Math.max(.001,S7),l=g?st.lit*gf:st.lamps[i]*S7;sum+=g?0:l;
      M.compose(V(x,y,z),q0.setFromEuler(new T.Euler(Math.sin(t*.7+i)*.02,g?.55:i*1.3+.4,Math.cos(t*.6+i)*.02)),V(k,k,k));bowls.setMatrixAt(i,M);setI(flames,i,x,y+.17*k,z,k,l,(i*.37+.11)%1);setI(halos,i,x,y+.3*k,z,k*(.9+.25*l),l*(1-day*.6),i*.13)}
    bowls.instanceMatrix.needsUpdate=true;done(flames);done(halos);if(S7>.01){U.g.value.set(0,.8,seven[3].z);U.gl.value=sum*.55;gL.position.set(0,2.2,seven[3].z+1);gL.intensity=sum*7}
    const eL=ss(3.9,4.25,s);if(eq.visible=eL>.001){const lev=mix(2.1,.32,st.settle);for(let i=0;i<NE;i++){const e=E[i],k=ss(0,1,clamp(st.equal*1.5-e.s*.5)),y=mix(e.h+Math.sin(t*.5+e.s*30)*.35,lev+Math.sin(t*.8+e.x*.3+e.z*.2)*.05,k)+e.d;setI(eq,i,e.x,Math.max(.25,y),e.z,mix(.8,1,k)*(1-.25*st.settle),eL*(1-.45*day),e.s)}done(eq)}
    const fL=(1-ss(.1,.45,day));if(ff.visible=fL>.01&&s<4.3){for(let i=0;i<NF;i++){const f=FF[i];setI(ff,i,f[0]+Math.sin(t*.4+f[3]*50)*1.1,f[1]+Math.sin(t*.7+f[3]*90)*.45,f[2]+Math.cos(t*.33+f[3]*70)*1.1,1,fL*ss(0,.5,st.lit),f[3])}done(ff)}
    for(let i=0;i<NM;i++){const m=MS[i];setI(mist,i,m[0]+Math.sin(t*.05+m[4]*9)*3,m[1],m[2],m[3],mix(.75,1.25,day)*ss(0,.7,st.lit),m[4])}done(mist);
    pU.form.value=st.form;pU.show.value=st.show;pU.fade.value=st.fade;picG.visible=st.form>.001&&st.fade>.001&&s>1.7&&s<3.1;picG.rotation.y=Math.atan2(cam.position.x-pc.x,cam.position.z-pc.z);
    tower.visible=s>2.95;const nl=(1-ss(.45,.95,day))*ss(4.6,5.3,s)*.85+.06;tower.userData.lit.color.setRGB(2.4*nl,1.35*nl,.55*nl);tw[0].intensity=nl*620;tw[1].intensity=nl*300;tw[2].intensity=nl*330;
    flagU.up.value=st.flag;birds.visible=s>4.6&&day>.35;birds.material.uniforms.go.value=st.birds??((t*.035)%1);
    if(!lo&&lastSh<0){R.shadowMap.needsUpdate=true;if(tower.visible)lastSh=1}
    comp.render()}
  const v3=V(0,0,0);
  const lampAt=i=>{v3.copy(seven[i]);v3.y=.55;v3.project(cam);return[(v3.x*.5+.5)*W,(.5-v3.y*.5)*H]};
  /* touch: lift lights under the pointer; springs bring every one back to the same level */
  function push(nx,ny,f,dt){const on=f>0;for(const e of E){if(on){v3.set(e.x,2+e.d,e.z).project(cam);const d=Math.hypot((v3.x-nx)*cam.aspect,(v3.y-ny)*1.2);if(d<.34)e.v+=f*(1-d/.34)*dt*95}e.v+=(-e.d*9-e.v*2.4)*dt;e.d+=e.v*dt}}
  return{protos,tower,T,draw,size,lampAt,push,ready:pic.ready,cam,renderer:R}}
