"""Rebuilds every film frame from path traced key views: exact depth moves the pixels, mirrored water keeps its own virtual depth,
flames, flicker, ripples and the flag are live.   python rebuild.py <keydir> <scene> <v|h> <out.mp4> [frames|a,b,c] """
import sys,os,glob,json,math,subprocess,numpy as np,cv2
from numba import njit,prange; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from air import air,depth
K,SC,VW,OUT=sys.argv[1:5]; FPS=30; NF={'baba':240,'jait':210,'mahal':210,'card':210}[SC]; cv2.setNumThreads(2)
KF=K; ls=lambda d:sorted(int(os.path.basename(p)[:-4]) for p in glob.glob(f'{d}/[0-9][0-9][0-9][0-9].npz')); fs=ks=ls(K); D={}
EDGE=int(os.environ.get('EDGE','5')) # the soft rim of a thing travels with the thing, not with what lies behind it
PL=SC=='card' and os.path.isdir(K.replace('card-','cardp-')) # the card scene also exists without its card: a true background every six frames
DENSE=SC in('jait','mahal','baba') and not os.environ.get('WARP') # real views so close together that the measured motion between them is enough
FL=json.load(open(f'{K}/flames_{SC}.json')); WAT={'jait':(-.72,-16.,11,-150,-62),'mahal':(-.10,-1.6,3.4,-34,-7.4)}.get(SC)
if PL: K=K.replace('card-','cardp-'); ks=ls(K)
LENS=dict(baba=(42,33,3.2),jait=(27,25,11),mahal=(30,27,8),card=(48,46,.75))[SC]; FOCUS=lambda M:{'baba':None,'jait':62,'mahal':26,'card':None}[SC]
def rays(H,W,f,R):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); dx=(xx+.5-W/2)/f; dy=-(yy+.5-H/2)/f; return dx,dy,dx[...,None]*R[0]+dy[...,None]*R[1]-R[2]
def water(z,M,f,extra=0):
    if not WAT: return np.zeros(z.shape,bool)
    zw,yp,px,y0,y1=WAT; R=M[:3,:3]; C=-R.T@M[:3,3]; dx,dy,d=rays(*z.shape,f,R); P=C+d*z[...,None]; return (np.abs(P[...,2]-zw)<.0045+.00065*z)&(np.abs(P[...,0])<px)&(P[...,1]>y0)&(P[...,1]<y1)
def pillars(c,z,M,f):
    """the two pillars beside the middle arch stand between the wall lamps: give them, and their reflections, the lamp light the others have"""
    R=M[:3,:3]; C=-R.T@M[:3,3]; H,W=z.shape; _,_,d=rays(H,W,f,R); on=lambda P:(np.abs(np.abs(P[...,0])-2.02)<.36)&(P[...,2]>.56)&(P[...,2]<4.9)
    P=C+d*z[...,None]; m=on(P)&(P[...,1]<-1.53)&(P[...,1]>-2.6); w=water(z,M,f); t=(-1.8-C[1])/np.maximum(d[...,1],1e-3); Q=C+d*t[...,None]; Q[...,2]=2*WAT[0]-Q[...,2]; Q[...,0]=np.where(w,Q[...,0],99); m2=on(Q)&(np.abs(np.abs(Q[...,0])-2.02)<.25)
    e=cv2.GaussianBlur(np.maximum(m,m2*.8).astype(np.float32),(0,0),.8)[...,None]; g=c*np.array([2.5,2.9,2.75],np.float32); return c*(1-e)+(g/(1+np.maximum(g-.45,0)*.9))*e
def mirrors(R,C,f,H,W,grow=1.):
    """which lamp's own reflection covers each water pixel (0 = none)"""
    m=np.zeros((H,W),np.float32)
    if not WAT: return m
    zw=WAT[0]; L=[]
    for i,(x,y,z,h) in enumerate(FL):
        s_=h/.066; 
        if z>zw+.13*s_+.05: continue
        q=R@(np.array([x,y,2*zw-z-.012*s_])-C)
        if q[2]<-.3: L.append((-q[2],i+1,q[0]/-q[2]*f+W/2,-q[1]/-q[2]*f+H/2,s_*f/-q[2]))
    for d,i,u,v,k in sorted(L,reverse=True):
        if -200<u<W+200 and -200<v<H+200: v0=v-.045*k; [cv2.ellipse(m,(int(u*16),int(a*16)),(max(8,int(b*k*grow*16)),max(8,int(e*k*grow*16))),0,0,360,float(i),-1,cv2.LINE_8,4) for a,b,e in((v-.050*k,.073,.040),(v0+.062*k,.017,.052))]
    return m
def heal(img,bad):
    """replace marked pixels with what surrounds them, coarse to fine"""
    w=(~bad).astype(np.float32); out=img*w[...,None] if img.ndim==3 else img*w; pyr=[(out,w)]
    while min(pyr[-1][1].shape)>12: a,b=pyr[-1]; pyr.append((cv2.pyrDown(a),cv2.pyrDown(b)))
    a,b=pyr[-1]; cur=a/np.maximum(b,1e-4)[...,None] if a.ndim==3 else a/np.maximum(b,1e-4)
    for a,b in pyr[-2::-1]: up=cv2.resize(cur,(b.shape[1],b.shape[0]),interpolation=cv2.INTER_LINEAR); k=np.clip(b,0,1); k=k[...,None] if a.ndim==3 else k; cur=a+up*(1-k)
    return cur
TL=math.radians(74); CARD=[(x,y*math.cos(TL),.012+y*math.sin(TL)) for x,y in((-.351,-.001),(.351,-.001),(.351,1.001),(-.351,1.001))]
def cardplane(C,R,f,H,W):
    n=np.array([0,-math.sin(TL),math.cos(TL)]); p0=np.array([0,0,.012]); dx,dy,d=rays(H,W,f,R); return (n@(p0-C))/(d@n)
def cardmask(C,R,f,H,W,grow=0):
    S=8; m=np.zeros((H,W),np.float32); q=[]
    for p in CARD: a=R@(np.array(p)-C); q.append((a[0]/-a[2]*f+W/2-.5,-a[1]/-a[2]*f+H/2-.5))
    big=np.zeros((H*2,W*2),np.uint8); cv2.fillConvexPoly(big,np.round((np.array(q)*2+.5)*64).astype(np.int32),255,cv2.LINE_AA,6); m=cv2.resize(big,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    return cv2.dilate(m,np.ones((grow,grow))) if grow else m
FACE={}; FLOW={}
def face(k):
    if k not in FACE:
        z=np.load(f'{KF}/{k:04d}.npz'); c=cv2.imread(f'{KF}/{k:04d}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/65535; FACE[k]=(air(c,z['z'],SC).astype(np.float32),None,None,z['M'],float(z['F']))
    return FACE[k]
def truemotion(p,q):
    """how every pixel of a solid scene moves from one view to the next, from its depth"""
    H,W=p[1].shape; Rp,Rq=p[3][:3,:3],q[3][:3,:3]; Cp,Cq=[-m[:3,:3].T@m[:3,3] for m in(p[3],q[3])]; _,_,d=rays(H,W,p[4],Rp); X=(Cp+d*p[1][...,None]-Cq)@Rq.T; Z=np.maximum(-X[...,2],.01); yy,xx=np.mgrid[0:H,0:W]; return np.dstack([X[...,0]/Z*q[4]+W/2-.5-xx,-X[...,1]/Z*q[4]+H/2-.5-yy]).astype(np.float32)
def between(ka,kb,T,f,g,ox=0,oy=0):
    """the real background at an in-between moment: two neighbouring renders follow their measured motion"""
    a,b=key(ka)[0],key(kb)[0]; H,W=a.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); s=f/g; X=((xx+.5-W/2)*s+W/2-.5+ox).astype(np.float32); Y=((yy+.5-H/2)*s+H/2-.5+oy).astype(np.float32)
    if (ka,kb) not in FLOW:
        FLOW.clear(); G=lambda c:(np.clip(c,0,1).mean(-1)**.45*255).astype(np.uint8); d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1); FLOW[ka,kb]=[cv2.GaussianBlur(d.calc(p,q,None),(0,0),3) for p,q in((G(a),G(b)),(G(b),G(a)))]
        if DENSE: # repeating ornaments fool the measurement, so it may only refine the true motion, never leave it
            for i,(p,q) in enumerate(((key(ka),key(kb)),(key(kb),key(ka)))):
                t=truemotion(p,q); m=FLOW[ka,kb][i]; w=np.hypot(*np.moveaxis(m-t,-1,0))>1.2; n=9
                if SC!='baba': # leaves and water: only solid things whose true motion clearly fits the picture better
                    G=lambda c:np.clip(c,0,1).mean(-1).astype(np.float32); at=lambda v:np.abs(cv2.remap(G(q[0]),(xx+v[...,0]).astype(np.float32),(yy+v[...,1]).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-G(p[0])); w=cv2.morphologyEx((w&(p[7]==0)&(p[1]<2400)&(at(m)>at(t)+.04)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))); n=13
                e=cv2.GaussianBlur(cv2.dilate(w.astype(np.float32),np.ones((n,n))),(0,0),3)[...,None]; FLOW[ka,kb][i]=m*(1-e)+t*e
    seen=lambda u,v:np.clip(np.minimum(np.minimum(u,W-1-u),np.minimum(v,H-1-v))/4+1,0,1) # a view counts only for what is still inside it
    def origin(F,t):
        # where was this pixel in that view? follow the motion back from there; what no motion explains was hidden, and that view then does not count
        u,v=X,Y
        for _ in range(6): m=cv2.remap(F,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); u0,v0=u,v; u,v=X-t*m[...,0],Y-t*m[...,1]
        return u,v,seen(u,v)*np.exp(-np.minimum(np.hypot(u-u0,v-v0)/1.2,6)**2)
    u1,v1,g1=origin(FLOW[ka,kb][0],T); u2,v2,g2=origin(FLOW[ka,kb][1],1-T)
    wa,wb=[cv2.GaussianBlur(q.astype(np.float32),(3,3),0) for q in((1-T)*g1+1e-3*(1-T),T*g2+1e-3*T)]; wa,wb=[(q/(wa+wb))[...,None].astype(np.float32) for q in(wa,wb)]
    return cv2.remap(a,u1,v1,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*wa+cv2.remap(b,u2,v2,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*wb
def key(k):
    if k not in D:
        z=np.load(f'{K}/{k:04d}.npz'); c=cv2.imread(f'{K}/{k:04d}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/65535; c=pillars(c,z['z'],z['M'],float(z['F'])) if SC=='mahal' else c; c=air(c,z['z'],SC).astype(np.float32); l=z['l'].astype(np.float32); l=cv2.GaussianBlur(l,(0,0),5); M_,F_=z['M'],float(z['F']); w_=water(z['z'],M_,F_); mi=f'{K}/{k:04d}_i.npz'; w_=w_&(cv2.dilate(np.load(mi)['i'].astype(np.uint8),np.ones((3,3)))==0) if os.path.exists(mi) else w_; Z_=np.where(cv2.dilate(w_.astype(np.uint8),np.ones((3,3)))>0,np.minimum(z['z'],3000),depth(z['z'],SC)).astype(np.float32); R_=M_[:3,:3]; near=cv2.erode(Z_,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(EDGE,EDGE))) if EDGE else Z_; Z_=np.where((w_>0)|(near>Z_*.97),Z_,near).astype(np.float32); D[k]=(c,Z_,l,M_,F_,cv2.erode(w_.astype(np.uint8),np.ones((5,5))).astype(np.float32),mirrors(R_,-R_.T@M_[:3,3],F_,*c.shape[:2],1.2),w_.astype(np.uint8),None,None)
        for q in list(D):
            if q<k and ks.index(k)-ks.index(q)>2: del D[q]
    return D[k]
def lerpcam(Ma,Mb,t):
    Ra,Rb=Ma[:3,:3],Mb[:3,:3]; Ca,Cb=-Ra.T@Ma[:3,3],-Rb.T@Mb[:3,3]; v,_=cv2.Rodrigues((Rb@Ra.T).astype(np.float64)); R=cv2.Rodrigues(v*t)[0]@Ra; return R,Ca,Cb
def poses():
    P={}; R=[key(k)[3] for k in ks]; C=np.array([-m[:3,:3].T@m[:3,3] for m in R]); return C
@njit(parallel=False,fastmath=True)
def splat(z,lab,fx,gx,cx,cy,R,t,H,W,out,ol):
    for y in range(0,H):
        for x in range(0,W):
            d=z[y,x]
            if d>2500: d=2500.
            a=(x+.5-cx)/fx*d; b=-(y+.5-cy)/fx*d; c=-d
            X=R[0,0]*a+R[0,1]*b+R[0,2]*c+t[0]; Y=R[1,0]*a+R[1,1]*b+R[1,2]*c+t[1]; Z=-(R[2,0]*a+R[2,1]*b+R[2,2]*c+t[2])
            if Z<=.01: continue
            u=X/Z*gx+cx-.5; v=-Y/Z*gx+cy-.5; i=int(math.floor(u)); j=int(math.floor(v))
            for q in range(2):
                for p in range(2):
                    ii=i+p; jj=j+q
                    if 0<=ii<W and 0<=jj<H and Z<out[jj,ii]*(1. if ol[jj,ii]==lab[y,x] else .9985): out[jj,ii]=Z; ol[jj,ii]=lab[y,x]
def noise1(t,s): return math.sin(t*7.3+s*3.1)*.45+math.sin(t*12.9+s*5.7)*.3+math.sin(t*3.1+s*1.3)*.25
def flame_sprite(h,t,s):
    n=max(8,int(h*2.7)); w=max(8,int(h*1.7)); y,x=np.mgrid[0:n,0:w].astype(np.float32); y=1-(y+.5)/n; x=(x+.5)/w*2-1; hh=.80*(1+.10*noise1(t,s)); yy=y/hh; sway=(.20*noise1(t*.6,s+4)+.12*np.sin(y*5-t*9+s))*y*y; Y=np.clip(yy,1e-4,1); r=.50*Y**.5*(1-Y)**.72*1.75+1e-4; q=np.abs(x-sway)/r; body=np.exp(-(q**2.6)*1.25)*(yy<1)*np.clip((1-yy)/.12,0,1)*np.clip(yy/.05,0,1); core=np.exp(-(q/.62)**2.2)*np.clip((.86-yy)/.35,0,1)*np.clip((yy-.10)/.2,0,1); base=np.exp(-(q/1.1)**2)*np.exp(-((yy-.07)/.075)**2)
    c=body[...,None]*np.array([.16,.56,1.25],np.float32)+core[...,None]*np.array([.72,.78,.55],np.float32)+base[...,None]*np.array([.42,.10,-.25],np.float32); return np.maximum(c,0),np.clip(body*.85+core*.4,0,1)
def put(img,sp,al,x,y,zv,Z,glow):
    n,w=al.shape; x0=int(round(x-w/2)); y0=int(round(y-n)); H,W=img.shape[:2]; a,b=max(0,x0),max(0,y0); c,d=min(W,x0+w),min(H,y0+n)
    if a>=c or b>=d: return
    ok=(Z[b:d,a:c]>zv*.985)[...,None]; s=sp[b-y0:d-y0,a-x0:c-x0]*ok; m=al[b-y0:d-y0,a-x0:c-x0][...,None]*ok
    img[b:d,a:c]=1-(1-np.clip(img[b:d,a:c]*(1-m*.55),0,1))*(1-np.clip(s,0,1)); glow[b:d,a:c]+=s
def proj(R,C,f,W,H,p): q=R@(np.asarray(p,float)-C); Z=-q[2]; return q[0]/Z*f+W/2,-q[1]/Z*f+H/2,Z
def flag(img,R,C,f,W,H,t,glow):
    nu,nv=44,20; u=np.linspace(0,1,nu)[None]; v=np.linspace(0,1,nv)[:,None]; L,Hh=9.,5.4; yv=(v-.5)*Hh*(1-u*.30); a=u*.95; ph=u*7-t*3.4+yv*.35
    x=u*L*.94+.1+0*v; dep=(np.sin(ph)*.95+np.sin(u*13-t*5.1)*.3)*a+0*v; z=82+2.6+yv+np.sin(u*5-t*2.7)*.35*a-u*u*.8; P=np.stack([x,dep,z],-1); Q=(P-C)@R.T; Zc=-Q[...,2]; S=4; X=(Q[...,0]/Zc*f+W/2); Y=(-Q[...,1]/Zc*f+H/2)
    x0,y0=int(X.min())-2,int(Y.min())-2; w,h=int(X.max())-x0+3,int(Y.max())-y0+3
    if x0<0 or y0<0 or x0+w>W or y0+h>H: return
    pc=np.zeros((h*S,w*S,3),np.float32); pa=np.zeros((h*S,w*S),np.float32); du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0); N=np.cross(du,dv); N/=np.linalg.norm(N,axis=-1,keepdims=True); sun=np.array([.95,-.30,.10]); view=(C-P); N*=np.sign((N*view).sum(-1,keepdims=True)); li=(N*sun).sum(-1); lit=np.clip(li,0,1); back=np.clip(-li,0,1)
    for j in range(nv-1):
        for i in range(nu-1):
            q=np.array([[X[j,i],Y[j,i]],[X[j,i+1],Y[j,i+1]],[X[j+1,i+1],Y[j+1,i+1]],[X[j+1,i],Y[j+1,i]]]); q=((q-[x0,y0])*S*16).astype(np.int32); l=lit[j,i]; b=back[j,i]; c=np.array([.66,.60,.58])*(1-.25*b)+np.array([.20,.34,.42])*l+np.array([.02,.10,.18])*b; cv2.fillConvexPoly(pc,q,tuple(float(k) for k in c.clip(0,1)),cv2.LINE_AA,4); cv2.fillConvexPoly(pa,q,1.,cv2.LINE_AA,4)
    pc=cv2.resize(pc,(w,h),interpolation=cv2.INTER_AREA); pa=cv2.resize(pa,(w,h),interpolation=cv2.INTER_AREA)[...,None]; img[y0:y0+h,x0:x0+w]=img[y0:y0+h,x0:x0+w]*(1-pa)+pc
def frame(n):
    i=max(0,min(len(ks)-2,int(np.searchsorted(ks,n,side='right'))-1)); ka,kb=ks[i],ks[i+1]; T=(n-ka)/(kb-ka); A,B=key(ka),key(kb); H,W=A[1].shape; f=A[4]+(B[4]-A[4])*T; t=n/FPS
    R,_,_=lerpcam(A[3],B[3],T); R=R.astype(np.float64)
    # smooth camera path through all keys
    Cs=frame.C; tt=np.array(ks,float); C=np.array([np.interp(n,tt,Cs[:,q]) for q in range(3)]); 
    j=i; p0,p1,p2,p3=Cs[max(j-1,0)],Cs[j],Cs[j+1],Cs[min(j+2,len(ks)-1)]; m0=(p2-p0)/(2 if j>0 else 1); m1=(p3-p1)/(2 if j+2<len(ks) else 1); h=T; C=(2*h**3-3*h*h+1)*p1+(h**3-2*h*h+h)*m0+(-2*h**3+3*h*h)*p2+(h**3-h*h)*m1
    if T==0: C=p1
    cx,cy=W/2,H/2; Z=np.full((H,W),1e9,np.float32); lb=np.zeros((H,W),np.uint8)
    g=f*1.03
    for q in(A,B): Rq,tq=q[3][:3,:3],q[3][:3,3]; Cq=-Rq.T@tq; Rr=R@Rq.T; tr=R@(Cq-C); splat(q[1],q[7],f,g,cx,cy,Rr,tr,H,W,Z,lb)
    hole=Z>1e8
    if hole.any(): Zf=np.where(hole,0,Z); fill=cv2.dilate(Zf,np.ones((9,9))); fill[fill==0]=2500; Z=np.where(hole,fill,Z)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); dx=(xx+.5-cx)/g; dy=-(yy+.5-cy)/g; Zu=Z; ox=oy=0.; wm=None
    if WAT:
        zw,yp,px,y0,y1=WAT; dw=dx[...,None]*R[0]+dy[...,None]*R[1]-R[2]; wz=C[2]+dw[...,2]*Z; wx=C[0]+dw[...,0]*Z; wy=C[1]+dw[...,1]*Z; lw=cv2.medianBlur(lb,3)>0; wm=(lw|((np.abs(wz-zw)<.02+.0020*Z)&hole))&(np.abs(wz-zw)<.06+.004*Z)&(np.abs(wx)<px)&(wy>y0)&(wy<y1); mt=np.where(wm,mirrors(R,C,g,H,W),0); ly=np.array([yp]+[q[1] for q in FL],np.float32)[mt.astype(int)]; vd=(ly-C[1])/np.maximum(dw[...,1],1e-3); Z=np.where(wm,(zw-C[2])/np.minimum(dw[...,2],-1e-4),Z).astype(np.float32); Zu=np.where(wm,vd,Z).astype(np.float32); sc=(3. if SC=='mahal' else 1.1); gn=np.sin(wx*sc*1.7+wy*sc*.9+t*1.7)*.5+np.sin(wx*sc*-2.3+wy*sc*2.1-t*2.3)*.35+np.sin(wy*sc*4.1+wx*sc*.6+t*3.1)*.25; am=np.where(wm,(26. if SC=='mahal' else 60.)/Z,0)*(H/1920 if VW=='v' else H/1080); wmb=cv2.erode(wm.astype(np.uint8),np.ones((3,3)))>0; ox=(gn*am*.55*wmb).astype(np.float32); oy=(np.cos(wy*sc*3.3-t*2.1+wx*.7)*am*.9*wmb).astype(np.float32)
    acc=0;ws=0;lm=0; two=[]; good=np.zeros((H,W),bool)
    def warp(q,Zx,ox,oy):
        Rq,tq=q[3][:3,:3],q[3][:3,3]; Rr=Rq@R.T; tr=Rq@C+tq; a,b,c=dx*Zx,dy*Zx,-Zx; X=Rr[0,0]*a+Rr[0,1]*b+Rr[0,2]*c+tr[0]; Y=Rr[1,0]*a+Rr[1,1]*b+Rr[1,2]*c+tr[1]; Q=np.maximum(-(Rr[2,0]*a+Rr[2,1]*b+Rr[2,2]*c+tr[2]),.01); return (X/Q*f+cx-.5+ox).astype(np.float32),(-Y/Q*f+cy-.5+oy).astype(np.float32),Q
    vir={}; anyuse=np.zeros((H,W),bool)
    if wm is not None:
        for q,w0 in((A,1-T),(B,T)):
            if w0<=0: continue
            u2,v2,_=warp(q,Zu,ox,oy); kw=cv2.remap(q[5],u2,v2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)>.98; mk=cv2.remap(q[6],u2,v2,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE); use=wm&kw&np.where(mt>0,(mk==mt)|(mk==0),mk==0); use&=(u2>1)&(v2>1)&(u2<W-2)&(v2<H-2); vir[id(q)]=(u2,v2,use); anyuse|=use
    for q,w0 in((A,1-T),(B,T)):
        if w0<=0: continue
        u,v,Q=warp(q,Z,0,0); zs=cv2.remap(q[1],u,v,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE); ok=np.abs(np.minimum(zs,2500)-np.minimum(Q,2500))<.03*Q+.03
        if wm is not None: # mirrored things: only where the key view really shows open water, otherwise the surface itself
            u2,v2,use=vir[id(q)]; u=np.where(use,u2,u); v=np.where(use,v2,v); ok=np.where(wm,use|(ok&~anyuse&(cv2.remap(q[5],u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)>.5)),ok)
        inb=(u>0)&(v>0)&(u<W-1)&(v<H-1); ok=ok&inb; good|=ok; col=cv2.remap(q[0],u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); two.append((col,cv2.erode(ok.astype(np.uint8),np.ones((3,3))),w0)); w=w0*(ok*1.+.0005); w=cv2.GaussianBlur(w.astype(np.float32),(3,3),0)+1e-6; ws=ws+w; lm=lm+cv2.remap(q[2],u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*w
    bad=cv2.dilate((~good).astype(np.uint8),np.ones((3,3)))>0
    lm=lm/ws
    if len(two)==2:
        # where one view cannot see, the other stands in, brought to the same brightness first
        (a,ma,wa),(b,mb,wb)=two; bo=(ma&mb).astype(np.float32); sm=lambda x:cv2.resize(cv2.GaussianBlur(cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),9),(W,H),interpolation=cv2.INTER_LINEAR); ra=sm(np.clip(a,0,1)*bo[...,None])+.004; rb=sm(np.clip(b,0,1)*bo[...,None])+.004; rt=np.clip(ra/rb,.55,1.8); soft=lambda p,o:np.where(o==0,p,cv2.GaussianBlur(cv2.erode(p,np.ones((5,5))).astype(np.float32),(5,5),0)*p)[...,None].astype(np.float32); fa=soft(ma,mb); fb=soft(mb,ma); na=((ma==0)&(mb==0))[...,None]
        A2=a*fa+b*rt*(1-fa); B2=b*fb+a/rt*(1-fb); A2=np.where(na,a,A2); B2=np.where(na,b,B2); img=A2*wa+B2*wb
    else: img=two[0][0]
    if DENSE and kb-ka<=12:
        e=0. if wm is None else cv2.GaussianBlur(cv2.erode(wm.astype(np.uint8),np.ones((7,7))).astype(np.float32),(0,0),2); img=between(ka,kb,T,f,g,ox*e,oy*e)
    elif SC=='card':
        # three layers: surroundings, the flat card (exact plane), and petals or lamps in front of it
        pd=cardplane(C,R,g,H,W).astype(np.float32); cm=cardmask(C,R,g,H,W); front=(Z<pd-.03)&(Z<2.6); front=cv2.morphologyEx(front.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))
        grown=cv2.dilate((cm>0).astype(np.uint8),np.ones((25,25)))>0; ring=grown&~(front>0)&(Z>pd-.05); tb=(np.abs(C[2]+rays(H,W,g,R)[2][...,2]*Z)<.02); ca=0; cw=0
        if PL: img=bg=between(ka,kb,T,f,g)
        else: bg=heal(img.astype(np.float32),(ring&~tb)|bad|((cm>0)&~(front>0)))
        e=max(0,min(len(fs)-2,int(np.searchsorted(fs,n,side='right'))-1)); tf=(n-fs[e])/(fs[e+1]-fs[e])
        for q,w0 in((face(fs[e]),1-tf),(face(fs[e+1]),tf)):
            if w0<=0: continue
            u,v,Q=warp(q,pd,0,0); ca=ca+cv2.remap(q[0],u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*w0; cw+=w0
        fr=cv2.GaussianBlur(front.astype(np.float32),(3,3),0)[...,None]; m_=cm[...,None]; img=(bg*(1-m_)+ca/cw*m_)*(1-fr)+img*fr
    elif bad.any(): img=heal(img.astype(np.float32),bad)
    k=0.; k=.085*noise1(t,0)+.07*noise1(t,3)*np.cos(xx/W*4.4+1)+.05*noise1(t,7)*np.sin(xx/W*7); img=img*(1+(lm*k)[...,None])
    if SC=='jait': flag(img,R,C,g,W,H,t,None)
    img=img.astype(np.float32); glow=np.zeros_like(img); Fm=LENS[VW=='h']; N=LENS[2]; fd=FOCUS(None)
    if fd is None: fd=float(np.linalg.norm(C-(np.array([0,-.1,1.75]) if SC=='baba' else np.array([0,.12,.5]))))-.03
    for s_,(x,y,z,h) in enumerate(FL):
        u,v,Zv=proj(R,C,g,W,H,(x,y,z))
        if Zv<.1: continue
        px=h*g/Zv
        if not(-60-px<u<W+60+px and -60<v<H+90+px*1.6): continue
        if px<2.2: 
            if 0<=int(u)<W and 0<=int(v-1)<H and Z[int(v-1),int(u)]>Zv*.985: cv2.circle(img,(int(u*8),int((v-px/2)*8)),int(px*4),(.35,.72,1.),-1,cv2.LINE_AA,3); cv2.circle(glow,(int(u),int(v-px/2)),1,(.3,.6,1.),-1)
            continue
        sp,al=flame_sprite(px,t,s_*1.7); coc=(Fm/1000)**2/(N*max(fd-Fm/1000,.01))*abs(Zv-fd)/Zv*1000*(f/Fm)
        if coc>1.5: pad=int(coc*1.5)+2; sp=cv2.copyMakeBorder(sp,pad,pad,pad,pad,cv2.BORDER_CONSTANT); al=cv2.copyMakeBorder(al,pad,pad,pad,pad,cv2.BORDER_CONSTANT); sp=cv2.GaussianBlur(sp,(0,0),coc*.32); al=cv2.GaussianBlur(al,(0,0),coc*.32); v+=pad
        put(img,sp,al,u,v+px*.10,Zv,Z,glow)
    S=min(H,W)/1080; hi=np.maximum(img-.80,0)*1.3; g4=cv2.resize(hi+glow*1.5,(W//4,H//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(g4,(0,0),3*S)*.30+cv2.GaussianBlur(g4,(0,0),11*S)*.55+cv2.GaussianBlur(g4,(0,0),34*S)*1.5; b=cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)*np.array([.55,.80,1.],np.float32); img=1-(1-np.clip(img,0,1))*(1-np.clip(b,0,.95))
    r=np.hypot((xx/W-.5)*min(1.3,W/H*1.2),(yy/H-.5)); vg=1-.42*np.clip((r-.30)/.45,0,1)**2; img=img*vg[...,None]; rs=np.random.default_rng(n); gr=rs.normal(0,1,(H,W)).astype(np.float32); gr=cv2.GaussianBlur(gr,(0,0),.7)*1.6; img=img+(gr*.0085)[...,None]
    return (np.clip(img,0,1)*255+.5).astype(np.uint8)
frame.C=poses()
arg=sys.argv[5] if len(sys.argv)>5 else 'all'
if arg!='all' and not arg.startswith('part'):
    for n in map(int,arg.split(',')): cv2.imwrite(f'{OUT}_{n:04d}.png',frame(n))
else:
    a,b=(0,NF) if arg=='all' else [NF*(int(arg[4:].split('/')[0])+q)//int(arg.split('/')[1]) for q in(0,1)]
    H,W=key(ks[0])[1].shape; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv444p',OUT],stdin=subprocess.PIPE)
    for n in range(a,b): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait()
