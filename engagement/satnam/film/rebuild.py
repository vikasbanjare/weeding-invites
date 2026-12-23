"""Rebuilds every film frame from path traced key views: exact depth moves the pixels, mirrored water keeps its own virtual depth,
flames, flicker, ripples and the flag are live.   python rebuild.py <keydir> <scene> <v|h> <out.mp4> [frames|a,b,c] """
import sys,os,glob,json,math,subprocess,numpy as np,cv2
from numba import njit,prange; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from air import air
K,SC,VW,OUT=sys.argv[1:5]; FPS=30; NF={'baba':240,'jait':210,'mahal':210,'card':210}[SC]; cv2.setNumThreads(2)
ks=sorted(int(os.path.basename(p)[:-4]) for p in glob.glob(f'{K}/[0-9]*.npz')); D={}
FL=json.load(open(f'{K}/flames_{SC}.json')); WAT={'jait':(-.72,-16.,11,-150,-62),'mahal':(-.10,-1.6,3.4,-34,-7.4)}.get(SC)
LENS=dict(baba=(42,33,3.2),jait=(27,25,11),mahal=(30,27,8),card=(48,46,.75))[SC]; FOCUS=lambda M:{'baba':None,'jait':62,'mahal':26,'card':None}[SC]
def key(k):
    if k not in D:
        z=np.load(f'{K}/{k:04d}.npz'); c=cv2.imread(f'{K}/{k:04d}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/65535; c=air(c,z['z'],SC).astype(np.float32); l=z['l'].astype(np.float32); l=cv2.GaussianBlur(l,(0,0),5); D[k]=(c,z['z'].astype(np.float32),l,z['M'],float(z['F']))
        for q in list(D):
            if q<k-110: del D[q]
    return D[k]
def lerpcam(Ma,Mb,t):
    Ra,Rb=Ma[:3,:3],Mb[:3,:3]; Ca,Cb=-Ra.T@Ma[:3,3],-Rb.T@Mb[:3,3]; v,_=cv2.Rodrigues((Rb@Ra.T).astype(np.float64)); R=cv2.Rodrigues(v*t)[0]@Ra; return R,Ca,Cb
def poses():
    P={}; R=[key(k)[3] for k in ks]; C=np.array([-m[:3,:3].T@m[:3,3] for m in R]); return C
@njit(parallel=False,fastmath=True)
def splat(z,fx,cx,cy,R,t,H,W,out):
    for y in range(0,H):
        for x in range(0,W):
            d=z[y,x]
            if d>2500: d=2500.
            a=(x+.5-cx)/fx*d; b=-(y+.5-cy)/fx*d; c=-d
            X=R[0,0]*a+R[0,1]*b+R[0,2]*c+t[0]; Y=R[1,0]*a+R[1,1]*b+R[1,2]*c+t[1]; Z=-(R[2,0]*a+R[2,1]*b+R[2,2]*c+t[2])
            if Z<=.01: continue
            u=X/Z*fx+cx-.5; v=-Y/Z*fx+cy-.5; i=int(math.floor(u)); j=int(math.floor(v))
            for q in range(2):
                for p in range(2):
                    ii=i+p; jj=j+q
                    if 0<=ii<W and 0<=jj<H and Z<out[jj,ii]: out[jj,ii]=Z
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
    cx,cy=W/2,H/2; Z=np.full((H,W),1e9,np.float32)
    for q in(A,B): Rq,tq=q[3][:3,:3],q[3][:3,3]; Cq=-Rq.T@tq; Rr=R@Rq.T; tr=R@(Cq-C); splat(q[1],f,cx,cy,Rr,tr,H,W,Z)
    hole=Z>1e8
    if hole.any(): Zf=np.where(hole,0,Z); fill=cv2.dilate(Zf,np.ones((9,9))); fill[fill==0]=2500; Z=np.where(hole,fill,Z)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); dx=(xx+.5-cx)/f; dy=-(yy+.5-cy)/f; Zu=Z; ox=oy=0.; wm=None
    if WAT:
        zw,yp,px,y0,y1=WAT; dw=dx[...,None]*R[0]+dy[...,None]*R[1]-R[2]; wz=C[2]+dw[...,2]*Z; wx=C[0]+dw[...,0]*Z; wy=C[1]+dw[...,1]*Z; wm=(np.abs(wz-zw)<.012+.0006*Z)&(np.abs(wx)<px)&(wy>y0)&(wy<y1); vd=(yp-C[1])/np.maximum(dw[...,1],1e-3); Zu=np.where(wm,vd,Z).astype(np.float32); sc=(3. if SC=='mahal' else 1.1); g=np.sin(wx*sc*1.7+wy*sc*.9+t*1.7)*.5+np.sin(wx*sc*-2.3+wy*sc*2.1-t*2.3)*.35+np.sin(wy*sc*4.1+wx*sc*.6+t*3.1)*.25; am=np.where(wm,(26. if SC=='mahal' else 60.)/Z,0)*(H/1920 if VW=='v' else H/1080); wmb=cv2.erode(wm.astype(np.uint8),np.ones((3,3)))>0; ox=(g*am*.55*wmb).astype(np.float32); oy=(np.cos(wy*sc*3.3-t*2.1+wx*.7)*am*.9*wmb).astype(np.float32)
    acc=0;ws=0;lm=0
    for q,w0 in((A,1-T),(B,T)):
        if w0<=0: continue
        Rq,tq=q[3][:3,:3],q[3][:3,3]; Rr=Rq@R.T; tr=Rq@C+tq; a,b,c=dx*Zu,dy*Zu,-Zu; X=Rr[0,0]*a+Rr[0,1]*b+Rr[0,2]*c+tr[0]; Y=Rr[1,0]*a+Rr[1,1]*b+Rr[1,2]*c+tr[1]; Q=-(Rr[2,0]*a+Rr[2,1]*b+Rr[2,2]*c+tr[2]); Q=np.maximum(Q,.01); u=(X/Q*f+cx-.5+ox).astype(np.float32); v=(-Y/Q*f+cy-.5+oy).astype(np.float32)
        col=cv2.remap(q[0],u,v,cv2.INTER_CUBIC if w0<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); zs=cv2.remap(q[1],u,v,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE); ok=np.abs(np.minimum(zs,2500)-Q)<.03*Q+.03
        if wm is not None: ok|=wm
        inb=(u>0)&(v>0)&(u<W-1)&(v<H-1); w=w0*(ok*1.+.004)*(inb*1.+.0005); w=cv2.GaussianBlur(w.astype(np.float32),(3,3),0)+1e-6; acc=acc+col*w[...,None]; ws=ws+w; lm=lm+cv2.remap(q[2],u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*w
    img=acc/ws[...,None]; lm=lm/ws; k=.085*noise1(t,0)+.07*noise1(t,3)*np.cos(xx/W*4.4+1)+.05*noise1(t,7)*np.sin(xx/W*7); img=img*(1+(lm*k)[...,None])
    if SC=='jait': flag(img,R,C,f,W,H,t,None)
    glow=np.zeros_like(img); Fm=LENS[VW=='h']; N=LENS[2]; fd=FOCUS(None)
    if fd is None: fd=float(np.linalg.norm(C-(np.array([0,-.1,1.75]) if SC=='baba' else np.array([0,.12,.5]))))-.03
    for s_,(x,y,z,h) in enumerate(FL):
        u,v,Zv=proj(R,C,f,W,H,(x,y,z))
        if Zv<.1 or not(-60<u<W+60 and -60<v<H+90): continue
        px=h*f/Zv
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
