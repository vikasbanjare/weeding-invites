"""Turns key views into small web textures: colour, a half size map of inverse depth (R), lamp share (G), water (B), and for the
open air scenes an outline (NNa) so the sky can be a picture of its own, far behind (sky_*.webp, a map of directions).
python pack.py <scratch> <web dir> <v|h> [scene ...]"""
import sys,os,json,glob,numpy as np,cv2; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from air import air,depth
SP,W,V=sys.argv[1:4]; SC=sys.argv[4:] or ['river','baba','seven','jnight','jait','mahal','card']; os.makedirs(f'{W}/{V}',exist_ok=True); mp=f'{W}/{V}/scenes.json'; J=json.load(open(mp)) if os.path.exists(mp) else {}
WAT=dict(jait=(-.72,-16.,11,-150,-62),jnight=(-.72,-16.,11,-150,-62),mahal=(-.10,-1.6,3.4,-34,-7.4),river=(0.,12.5,99,-16,7.4),seven=(0.,12.5,99,-16,7.4)); SKY=('jnight','jait','mahal'); STEP=dict(river=30,baba=48,seven=24,jnight=12,jait=42,mahal=42,card=42); NF=dict(river=120,baba=240,seven=24,jnight=48,jait=210,mahal=210,card=210)
KEYS=dict(river=[0,10,20,30,45,60,90,120]); SIZE=lambda s:(960,1706) if V=='v' and s in SKY else (900,1600) if V=='v' else (2304,1296) if s in SKY else (1920,1080); Q=dict(river=80,seven=80,jnight=88,jait=84,mahal=84).get
r=lambda a,n=5:[round(float(x),n) for x in np.ravel(a)]
def heal(img,w):
    """spread what is known (w=1) softly over what is not"""
    w=w.astype(np.float32); two=img.ndim==2; pyr=[((img[...,None] if two else img)*w[...,None],w)]
    while min(pyr[-1][1].shape)>8: a,b=pyr[-1]; a=cv2.pyrDown(a); pyr.append((a if a.ndim==3 else a[...,None],cv2.pyrDown(b)))
    a,b=pyr[-1]; cur=a/np.maximum(b,1e-4)[...,None]
    for a,b in pyr[-2::-1]: up=cv2.resize(cur,(b.shape[1],b.shape[0]),interpolation=cv2.INTER_LINEAR); up=up if up.ndim==3 else up[...,None]; cur=a+up*(1-np.clip(b,0,1))[...,None]
    return cur[...,0] if two else cur
def pillars(c,z,M,f):
    """the two pillars beside the middle arch stand between the wall lamps: give them, and their reflections, the lamp light the others have"""
    R=M[:3,:3]; C=-R.T@M[:3,3]; H,W_=z.shape; yy,xx=np.mgrid[0:H,0:W_].astype(np.float32); d=((xx+.5-W_/2)/f)[...,None]*R[0]-((yy+.5-H/2)/f)[...,None]*R[1]-R[2]; on=lambda P:(np.abs(np.abs(P[...,0])-2.02)<.36)&(P[...,2]>.56)&(P[...,2]<4.9)
    P=C+d*np.minimum(z,3000)[...,None]; m=on(P)&(P[...,1]<-1.53)&(P[...,1]>-2.6); w=(np.abs(P[...,2]+.10)<.0045+.00065*z)&(np.abs(P[...,0])<3.4)&(P[...,1]>-34)&(P[...,1]<-7.4); t=(-1.8-C[1])/np.maximum(d[...,1],1e-3); Q=C+d*t[...,None]; Q[...,2]=-.2-Q[...,2]; Q[...,0]=np.where(w,Q[...,0],99); m2=on(Q)&(np.abs(np.abs(Q[...,0])-2.02)<.25)
    e=cv2.GaussianBlur(np.maximum(m,m2*.8).astype(np.float32),(0,0),.8)[...,None]; g=c*np.array([2.5,2.9,2.75],np.float32); return c*(1-e)+(g/(1+np.maximum(g-.45,0)*.9))*e
for s in SC:
    S=SIZE(s); D=(S[0]//2,S[1]//2); ks=[]; d0=f'{SP}/k/{s}{"w" if s in SKY else ""}-{V}'
    for n in KEYS.get(s) or range(0,NF[s]+1,STEP[s]):
        z=np.load(f'{d0}/{n:04d}.npz'); c=cv2.imread(f'{d0}/{n:04d}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/257; H,Wd=c.shape[:2]; M,F=z['M'],float(z['F']); zz=z['z']
        if s in SKY: # colour and depth run on past the outline, the outline itself is kept apart
            al=c[...,3]/255; known=((zz<2400)&(al>.92)).astype(np.float32); zz=np.where((zz<2400)&(al>.5),zz,1/np.maximum(heal(1/np.minimum(zz,3000.),known),1/2300.)).astype(np.float32); c=c[...,:3]/255; c=pillars(c,zz,M,F) if s=='mahal' else c; c=heal(air(c,zz,s).astype(np.float32),al*(al>.35))*255; cv2.imwrite(f'{W}/{V}/{s}{n}a.webp',(cv2.resize(al,S,interpolation=cv2.INTER_AREA)*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86])
        else: c=air(c/255,zz,s)*255
        rs=np.random.default_rng(n); c=cv2.resize(c,S,interpolation=cv2.INTER_AREA); c=c+rs.normal(0,.7,c.shape[:2])[...,None]; cv2.imwrite(f'{W}/{V}/{s}{n}.webp',np.clip(c,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,Q(s,76)])
        Z=depth(zz,s); iz=cv2.GaussianBlur(1/Z,(0,0),2.2) if s!='river' else 1/Z; zd=1/cv2.resize(iz,D,interpolation=cv2.INTER_AREA if s!='river' else cv2.INTER_NEAREST); zr=cv2.resize(np.minimum(zz,3000.).astype(np.float32),D,interpolation=cv2.INTER_NEAREST); i=1/zd; a,b=float(i.min()),float(np.percentile(i,99.95)); R_=np.clip((i-a)/(b-a),0,1)**.5*255
        l0=z['l'].astype(np.float32); l=cv2.resize(np.maximum(cv2.GaussianBlur(l0,(0,0),6),cv2.GaussianBlur(l0,(0,0),1.5)),D,interpolation=cv2.INTER_AREA); wm=np.zeros(D[::-1],np.float32)
        if s in WAT:
            zw,yp,px,y0,y1=WAT[s]; R,t=M[:3,:3],M[:3,3]; C=-R.T@t; yy,xx=np.mgrid[0:D[1],0:D[0]].astype(np.float32); f=F*D[1]/H; dx=(xx+.5-D[0]/2)/f; dy=-(yy+.5-D[1]/2)/f; w=dx[...,None]*R[0]+dy[...,None]*R[1]-R[2]; P=C+w*zr[...,None]; wm=((np.abs(P[...,2]-zw)<.012+.0010*zr)&(np.abs(P[...,0])<px)&(P[...,1]>y0)&(P[...,1]<y1)).astype(np.float32); wm=cv2.erode(wm,np.ones((2,2)))
            if s in SKY: # a lamp's own reflection stays with its lamp; only far things slide in the mirror
                far=np.zeros(D[::-1],np.float32)
                for x_,y_,z_,h_ in json.load(open(f'{d0}/flames_{s}.json')):
                    s_=h_/.066; q=R@(np.array([x_,y_,2*zw-z_+.02*s_])-C); k=f*s_/max(-q[2],.1)
                    if q[2]<-.3 and k<4000: u_,v_=q[0]/-q[2]*f+D[0]/2,-q[1]/-q[2]*f+D[1]/2; cv2.ellipse(far,(int(u_*16),int(v_*16)),(int(max(1.5,.086*k)*16),int(max(2.,.105*k)*16)),0,0,360,1.,-1,cv2.LINE_AA,4)
                wm=wm*(1-cv2.GaussianBlur(far,(0,0),2.5 if s=='mahal' else 1.2))
            mi=f'{d0}/{n:04d}_i.npz'
            if s in SKY and os.path.exists(mi): wm=cv2.GaussianBlur(wm*(1-cv2.dilate(cv2.resize(np.load(mi)['i'].astype(np.float32),D,interpolation=cv2.INTER_AREA),np.ones((3,3))).clip(0,1)),(0,0),1.)
        g=[cv2.resize(cv2.GaussianBlur(q.astype(np.float32),(0,0),6),D,interpolation=cv2.INTER_AREA) for q in z['g']] if 'g' in z and len(z['g']) else None
        if s in('river','seven'): # a flame mirrored in water must vanish with its lamp, so its share there is taken as whole
            br=cv2.dilate(cv2.imread(f'{d0}/{n:04d}.png').max(2),np.ones((3,3))); br=cv2.resize(br,D,interpolation=cv2.INTER_AREA)>120; open_=cv2.erode(wm,np.ones((3,3)))>0
            whole=lambda q:np.maximum(q,cv2.GaussianBlur(cv2.dilate((br&open_&(q>.45)).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))),(0,0),1.5)*(cv2.dilate(wm,np.ones((3,3)))>0))
            l=whole(l); g=g and [whole(q) for q in g]
            if g is not None: l=g[6]
        if g is not None: [cv2.imwrite(f'{W}/{V}/{s}{n}{x}.webp',(np.dstack([g[k+2],g[k+1],g[k]])*255).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,82]) for x,k in(('p',0),('q',3))]
        l8=(np.round(l*42)*6).clip(0,255); cv2.imwrite(f'{W}/{V}/{s}{n}d.webp',np.dstack([wm*255,l8,R_]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,101])
        ks.append(dict(n=n,M=r(M[:3]),a=round(a,7),b=round(b,6)))
    J[s]=dict(nf=NF[s],F=round(F/H,5),A=round(Wd/H,5),k=ks,fl=[r(x,3) for x in json.load(open(f'{d0}/flames_{s}.json'))],w=WAT.get(s)); print(s,sum(os.path.getsize(p) for p in glob.glob(f'{W}/{V}/{s}[0-9]*'))//1024,'KB')
json.dump(J,open(mp,'w'),separators=(',',':'))

# the card's Hindi face, for the two views the page uses; depth is shared with the English card
for n in(168,210):
    S=SIZE('card'); d0=f'{SP}/k/cardhi-{V}'
    if 'card' in SC and os.path.exists(f'{d0}/{n:04d}.png'): z=np.load(f'{d0}/{n:04d}.npz'); c=cv2.imread(f'{d0}/{n:04d}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/65535; c=cv2.resize(air(c,z['z'],'card')*255,S,interpolation=cv2.INTER_AREA); c=c+np.random.default_rng(n).normal(0,.7,c.shape[:2])[...,None]; cv2.imwrite(f'{W}/{V}/card{n}hi.webp',np.clip(c,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,76])

def skies():
    if os.path.exists(f'{SP}/k/tw/sky_jait.png'):
        for s in('jait','mahal'):
            c=cv2.imread(f'{SP}/k/tw/sky_{s}.png',cv2.IMREAD_UNCHANGED)[...,:3].astype(np.float32)/257; h=c.shape[0]; e=int(h*(78-1.2)/84); c[e:]=cv2.GaussianBlur(c[e-6:e].mean(0,keepdims=True),(61,1),0); cv2.imwrite(f'{W}/sky_{s}.webp',np.clip(cv2.resize(c,(2400,1440),interpolation=cv2.INTER_AREA),0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84])
    # the night: stars of many sizes and colours, and the pale river of the Milky Way
    w,h=2800,1680; R=np.random.default_rng(18); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); el=78-yy/h*84; az=xx/w*140-70; k=np.clip(el/62,0,1)**.62; c=(np.array([92,58,36],np.float32)*(1-k)[...,None]+np.array([42,20,8],np.float32)*k[...,None]); hz=np.exp(-np.clip(el,0,90)/7)[...,None]; c=c+hz*np.array([24,26,30],np.float32)
    def cloud(sx,sy,o=6):
        q=np.zeros((h,w),np.float32); a=1.
        for i in range(o): q+=a*cv2.resize(R.normal(0,1,(int(sy*2**i)+3,int(sx*2**i)+3)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); a*=.56
        return q
    u=(az*.52+(el-44)*.86); v=(-az*.86+(el-44)*.52); n1=cloud(7,5); n2=cloud(9,6); band=np.exp(-((u+5*np.sin(v*.05)+n1*1.6)/10.5)**2); dust=1/(1+np.exp((n2-.35+.05*u*u*.12)*2.2)); mw=band*(.35+.65*dust)*np.clip((el-6)/26,0,1); c=c+mw[...,None]*np.array([34,27,25],np.float32)
    st=np.zeros((h,w,3),np.float32); N_=9500
    for i in range(N_):
        x,y=R.uniform(3,w-4),R.uniform(3,h*.93); d=mw[int(y),int(x)]
        if R.random()>.42+.9*d: continue
        m=min(9.,.16*R.pareto(1.15)+.10); e=78-y/h*84; m*=np.clip((e+1)/16,.0,1); t=R.random(); col=np.array([1.,.93,.86]) if t<.5 else np.array([.78,.92,1.]) if t<.8 else np.array([1.,1.,1.]); r=.50+.13*min(m,3); a,b=int(x),int(y); g=np.exp(-((xx[b-3:b+4,a-3:a+4]-x)**2+(yy[b-3:b+4,a-3:a+4]-y)**2)/(2*r*r)); q=st[b-3:b+4,a-3:a+4]
        if q.shape[:2]==g.shape: q+=g[...,None]*col*m*150
    c=255*(1-(1-np.clip(c,0,255)/255)*np.exp(-st/210)); cv2.imwrite(f'{W}/sky_jnight.webp',np.clip(c+R.normal(0,.6,(h,w,1)),0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
if not sys.argv[4:] or 'sky' in os.environ.get('SKIES','sky'): skies()
