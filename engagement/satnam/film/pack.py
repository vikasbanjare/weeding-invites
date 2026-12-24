"""Turns key views into small web textures: colour, and a half size map of inverse depth (R), lamp share (G), water (B).
python pack.py <scratch> <web dir> <v|h> [scene ...]"""
import sys,os,json,glob,numpy as np,cv2; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from air import air,depth
SP,W,V=sys.argv[1:4]; SC=sys.argv[4:] or ['river','baba','seven','jnight','jait','mahal','card']; os.makedirs(f'{W}/{V}',exist_ok=True); mp=f'{W}/{V}/scenes.json'; J=json.load(open(mp)) if os.path.exists(mp) else {}
WAT=dict(jait=(-.72,-16.,11,-150,-62),jnight=(-.72,-16.,11,-150,-62),mahal=(-.10,-1.6,3.4,-34,-7.4),river=(0.,12.5,99,-16,7.4),seven=(0.,12.5,99,-16,7.4)); STEP=dict(river=30,baba=48,seven=24,jnight=24,jait=42,mahal=42,card=42); NF=dict(river=120,baba=240,seven=24,jnight=48,jait=210,mahal=210,card=210)
KEYS=dict(river=[0,10,20,30,45,60,90,120]); S=(900,1600) if V=='v' else (1760,990); D=(S[0]//2,S[1]//2); Q=dict(river=80,seven=80,jnight=78).get
r=lambda a,n=5:[round(float(x),n) for x in np.ravel(a)]
for s in SC:
    ks=[]; d0=f'{SP}/k/{s}-{V}'
    for n in KEYS.get(s) or range(0,NF[s]+1,STEP[s]):
        z=np.load(f'{d0}/{n:04d}.npz'); c=cv2.imread(f'{d0}/{n:04d}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/257; H,Wd=c.shape[:2]; c=air(c/255,z['z'],s)*255; M,F=z['M'],float(z['F'])
        rs=np.random.default_rng(n); c=cv2.resize(c,S,interpolation=cv2.INTER_AREA); c=c+rs.normal(0,.7,c.shape[:2])[...,None]; cv2.imwrite(f'{W}/{V}/{s}{n}.webp',np.clip(c,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,Q(s,76)])
        Z=depth(z['z'],s); zd=cv2.resize(Z,D,interpolation=cv2.INTER_NEAREST); zr=cv2.resize(np.minimum(z['z'],3000.).astype(np.float32),D,interpolation=cv2.INTER_NEAREST); i=1/zd; a,b=float(i.min()),float(np.percentile(i,99.95)); R_=np.clip((i-a)/(b-a),0,1)**.5*255
        l0=z['l'].astype(np.float32); l=cv2.resize(np.maximum(cv2.GaussianBlur(l0,(0,0),6),cv2.GaussianBlur(l0,(0,0),1.5)),D,interpolation=cv2.INTER_AREA); wm=np.zeros(D[::-1],np.float32)
        if s in WAT:
            zw,yp,px,y0,y1=WAT[s]; R,t=M[:3,:3],M[:3,3]; C=-R.T@t; yy,xx=np.mgrid[0:D[1],0:D[0]].astype(np.float32); f=F*D[1]/H; dx=(xx+.5-D[0]/2)/f; dy=-(yy+.5-D[1]/2)/f; w=dx[...,None]*R[0]+dy[...,None]*R[1]-R[2]; P=C+w*zr[...,None]; wm=((np.abs(P[...,2]-zw)<.012+.0010*zr)&(np.abs(P[...,0])<px)&(P[...,1]>y0)&(P[...,1]<y1)).astype(np.float32); wm=cv2.erode(wm,np.ones((2,2)))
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
    d0=f'{SP}/k/cardhi-{V}'
    if 'card' in SC and os.path.exists(f'{d0}/{n:04d}.png'): z=np.load(f'{d0}/{n:04d}.npz'); c=cv2.imread(f'{d0}/{n:04d}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/65535; c=cv2.resize(air(c,z['z'],'card')*255,S,interpolation=cv2.INTER_AREA); c=c+np.random.default_rng(n).normal(0,.7,c.shape[:2])[...,None]; cv2.imwrite(f'{W}/{V}/card{n}hi.webp',np.clip(c,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,76])
