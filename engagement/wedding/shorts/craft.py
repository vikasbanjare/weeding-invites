"""Prepares the artwork of the craft films.   python craft.py <raw pictures> <text pictures> dhokra|paper|talkies|dak
dhokra: silhouettes become bell-metal relief: a rounded body wound with wax thread (rings that follow every outline), its normals, and the moment the molten metal arrives"""
import sys,os,cv2,numpy as np
import os; PV=os.environ.get('PREVIEW','/tmp')+'/'  # where the look-over sheets go
RAW,TXT,WHAT=sys.argv[1:4]; O=os.path.dirname(os.path.abspath(__file__))+'/art/craft/'; os.makedirs(O,exist_ok=True); S=1.25
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def ink(n,scale,crop=None,flip=False):
    """a black drawing on white as a crisp mask at any size"""
    g=cv2.imread(f'{RAW}/{n}.png',0).astype(np.float32); g=g[crop[1]:crop[3],crop[0]:crop[2]] if crop else g; g=g[:,::-1] if flip else g
    g=cv2.resize(g,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC); g=cv2.GaussianBlur(g,(0,0),max(.6,.42*scale)); return 1-ss(100,156,g)
def put(M,m,cx,cy):
    h,w=m.shape; x,y=int(round(cx-w/2)),int(round(cy-h/2)); X0,Y0,X1,Y1=max(0,x),max(0,y),min(M.shape[1],x+w),min(M.shape[0],y+h); M[Y0:Y1,X0:X1]=np.maximum(M[Y0:Y1,X0:X1],m[Y0-y:Y1-y,X0-x:X1-x])
rng=np.random.default_rng(5)
def noise(h,w,s): n=rng.normal(0,1,(int(h/s)+3,int(w/s)+3)).astype(np.float32); return cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)
def rope(M,x0,y0,x1,y1,r):
    """a twisted cord cast along a rectangle"""
    H,W=M.shape; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); dx=np.minimum(np.abs(xx-x0),np.abs(xx-x1)); dy=np.minimum(np.abs(yy-y0),np.abs(yy-y1)); inx=(xx>=x0-r)&(xx<=x1+r); iny=(yy>=y0-r)&(yy<=y1+r); d=np.minimum(np.where(iny,dx,99),np.where(inx,dy,99)); a=np.where(np.where(iny,dx,99)<np.where(inx,dy,99),yy,xx); g=np.abs(((a+np.where(np.where(iny,dx,99)<np.where(inx,dy,99),xx,yy)*.9)/(r*1.7))%1-.5)*r*1.7
    M[:]=np.maximum(M,(1-ss(r-1,r+.6,d))*ss(1.1,2.4,g))
def plaque(n,F,P,T):
    H,W=F.shape; df=cv2.distanceTransform((F>.5).astype(np.uint8),cv2.DIST_L2,5); dp=cv2.distanceTransform((P>.5).astype(np.uint8),cv2.DIST_L2,5); A=np.maximum(F,P); out=cv2.distanceTransform((A<.5).astype(np.uint8),cv2.DIST_L2,5)
    dome=lambda d,D,h:np.sqrt(np.clip(1-(1-np.minimum(d,D)/D)**2,0,1))*h
    df=cv2.GaussianBlur(df,(0,0),1.1); ring=np.abs(np.sin(np.pi*df/7.5))**.75; hf=dome(df,30,15)+ring*2.6*ss(2,6,df); hp=dome(dp,13,11)+dome(dp,40,4)
    clay=noise(H,W,90)*3+noise(H,W,22)*.9+noise(H,W,5)*.35+noise(H,W,1.6)*.16; h=np.where(P>.5,hp,np.where(F>.5,hf,clay-2-3*np.exp(-out/9))).astype(np.float32); h=cv2.GaussianBlur(h,(0,0),.9)
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8; nz=1/np.sqrt(gx*gx+gy*gy+1); nx,ny=-gx*nz,-gy*nz
    cav=np.where(P>.5,1.,np.where(F>.5,.35+.65*ring*ss(0,5,df)+.0*df,1-.75*np.exp(-out/16))).astype(np.float32); cav=cv2.GaussianBlur(cav,(0,0),.8)
    d=rng.uniform(-.5,.5,(H,W,3)); N=np.dstack([cav*255,(ny*.5+.5)*255,(nx*.5+.5)*255])+d; cv2.imwrite(O+f'dh_{n}_n.jpg',np.clip(N,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,94,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    T=np.clip(cv2.GaussianBlur((T+noise(H,W,40)*.018+noise(H,W,12)*.008).astype(np.float32),(0,0),2),0,1); M=np.dstack([T*255,P*255,A*255]); cv2.imwrite(O+f'dh_{n}_m.jpg',np.clip(M+.5,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); print(n,W,H)
if WHAT=='dhokra':
    H=int(1920*S); t=lambda n:cv2.imread(f'{TXT}/txt_{n}.png',0).astype(np.float32)/255
    W=int(1080*S); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); cx=540*S
    F=np.zeros((H,W),np.float32); sun=ink('dh_sun',985*S/880,(60,50,960,970)); put(F,sun,cx,770*S); r=np.hypot(xx-cx,yy-770*S)/(500*S); plaque('sun',F,t('sun'),np.where(yy>1310*S,.62+.38*(np.abs(xx-cx)/(540*S)*.4+(yy-1310*S)/(400*S)*.6),r*.62))
    F=np.zeros((H,W),np.float32); fr=ink('dh_frame',1080*S/700,(12,14,708,1262)); fr=cv2.resize(fr,(W,H)); F=fr.copy(); cv2.circle(F,(int(cx),int(150*S)),int(148*S),0,-1); cv2.rectangle(F,(int((540-75)*S),0),(int((540+75)*S),int(520*S)),0,-1); core=ink('dh_sun',270*S/200,(405,395,612,612)); put(F,core,cx,165*S); d=np.abs(xx-cx)/(540*S); P=t('names'); plaque('names',F,P,np.where(P>.02,.45+.5*(yy-600*S)/(560*S)*.75+.12*(xx/W),np.minimum(1,.1*d+yy/H*.8)))
    W3=int(3600*S); yy,xx=np.mgrid[0:H,0:W3].astype(np.float32); F=np.zeros((H,W3),np.float32); fz=ink('dh_frieze',3080*S/1440); put(F,fz,1800*S,1130*S+0); F[int(1490*S):]=0
    base=np.abs(yy-1500*S)<9*S; F=np.maximum(F,base.astype(np.float32)); per=(xx/(58*S))%1; dots=np.hypot((per-.5)*58*S,yy-1560*S); F=np.maximum(F,((dots<17*S)&(dots>9*S)|(dots<4.5*S)).astype(np.float32)); F=np.maximum(F,(np.abs(yy-1618*S)<6*S).astype(np.float32)); F=np.maximum(F,(np.abs(yy-150*S)<6*S).astype(np.float32)); P=t('walk'); plaque('walk',F,P,np.clip(xx/W3*.86+(1-yy/H)*.12,0,1))
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); F=np.zeros((H,W),np.float32); put(F,ink('dh_sun',470*S/880,(60,50,960,970)),cx,420*S); rope(F,56*S,56*S,W-56*S,H-56*S,15*S); rope(F,96*S,96*S,W-96*S,H-96*S,7*S); e=ink('dh_frieze',.30*S*1.45); 
    fz=ink('dh_frieze',820*S/1440); put(F,fz,cx,1690*S); F[int(1600*S):int(1618*S)]*=1; plaque('end',F,t('end'),np.clip(np.hypot(xx-cx,(yy-420*S)*.8)/(1240*S),0,1))
if WHAT=='loom':
    i=cv2.imread(f'{RAW}/shuttle.png'); H,W=i.shape[:2]; m=np.full((H,W),cv2.GC_BGD,np.uint8); hsv=cv2.cvtColor(i,cv2.COLOR_BGR2HSV); s=cv2.GaussianBlur(hsv[...,1],(0,0),1.5); m[s>70]=cv2.GC_PR_FGD; m[s>110]=cv2.GC_FGD; m[(s<=70)&(s>35)]=cv2.GC_PR_BGD
    cv2.grabCut(i,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); a=((m==1)|(m==3)).astype(np.uint8); a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((15,15))); a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((13,13))); n,l,st,_=cv2.connectedComponentsWithStats(a); k=1+np.argmax(st[1:,4]); a=(l==k).astype(np.float32); x,y,w,h=st[k,:4]; a=ss(.35,.75,cv2.GaussianBlur(cv2.erode(a,np.ones((3,3))),(0,0),1.4))
    c=np.dstack([i,(a*255)]).astype(np.uint8)[y-4:y+h+4,x-4:x+w+4]; cv2.imwrite(O+'shuttle.webp',c,[cv2.IMWRITE_WEBP_QUALITY,92]); print(c.shape)
    tone=lambda f,k:np.where(f>.5,0,np.where(cv2.morphologyEx((f>.5).astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))>0,128,255)).astype(np.uint8) # 0 figure, 128 its inner lines (woven in gold), 255 ground
    f=ink('dh_frieze',2.,(770,95,1430,545)); cv2.imwrite(O+'w_baraat.png',tone(f,15)); p=ink('pc_trees',3.,(186,62,534,336)); ph,pw=p.shape; n_,l_=cv2.connectedComponents((p>.5).astype(np.uint8)); kp=[k for k in np.unique(l_[int(ph*.12):int(ph*.45),int(pw*.38):int(pw*.62)]) if k]; p=p*cv2.dilate(np.isin(l_,kp).astype(np.uint8),np.ones((5,5))); cv2.imwrite(O+'w_peacock.png',tone(p,17)); cv2.imwrite(PV+'lm.jpg',np.vstack([cv2.resize(cv2.cvtColor((255-f*255).astype(np.uint8),8),(900,355)),np.hstack([cv2.resize(cv2.cvtColor((255-p*255).astype(np.uint8),8),(450,354)),cv2.resize((c[...,:3]*(c[...,3:]/255.)+np.array([200,80,255])*(1-c[...,3:]/255.)).astype(np.uint8),(450,354))])]))
if WHAT=='dak':
    d=cv2.imread(f'{RAW}/desk2.png'); cv2.imwrite(O+'desk.jpg',d,[cv2.IMWRITE_JPEG_QUALITY,90])
    def cut(n,o,sat,w):
        i=cv2.imread(f'{RAW}/{n}.png'); H,W=i.shape[:2]; hsv=cv2.cvtColor(i,cv2.COLOR_BGR2HSV); s=cv2.GaussianBlur(hsv[...,1],(0,0),1.5); v=cv2.GaussianBlur(hsv[...,2],(0,0),1.5); m=np.full((H,W),cv2.GC_PR_BGD,np.uint8); m[(s>sat)]=cv2.GC_PR_FGD; m[(s>sat*1.6)]=cv2.GC_FGD; m[(s<22)&(v>150)]=cv2.GC_BGD
        cv2.grabCut(i,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); a=((m==1)|(m==3)).astype(np.uint8); a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((21,21))); a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((9,9))); n_,l,st,_=cv2.connectedComponentsWithStats(a); k=1+np.argmax(st[1:,4]); a=(l==k).astype(np.uint8); fl=a.copy(); c_,_=cv2.findContours(fl,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(fl,c_,-1,1,-1); a=ss(.35,.75,cv2.GaussianBlur(cv2.erode(fl,np.ones((3,3))).astype(np.float32),(0,0),1.4)); x,y,ww,h=st[k,:4]; c=np.dstack([i,a*255]).astype(np.uint8)[max(0,y-4):y+h+4,max(0,x-4):x+ww+4]; c=cv2.resize(c,(w,int(w*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_AREA); cv2.imwrite(O+o+'.webp',c,[cv2.IMWRITE_WEBP_QUALITY,92]); return c
    A=cut('wax','wax',70,520); B=cut('handle','handle',45,420); print(A.shape,B.shape)
    for q,(n,y) in enumerate([('mandap',1080),('sangeet',980),('haldi',1130),('baraat',980),('reception',1130)]):
        i=cv2.imread(os.path.dirname(os.path.abspath(__file__))+f'/../art/paint/{n}-m.webp'); cv2.imwrite(O+f'st_{n}.jpg',i[y:y+1240],[cv2.IMWRITE_JPEG_QUALITY,90])
    g=lambda c:(c[...,:3]*(c[...,3:]/255.)+np.array([200,80,255])*(1-c[...,3:]/255.)).astype(np.uint8); cv2.imwrite(PV+'dk.jpg',np.hstack([cv2.resize(g(A),(400,400)),cv2.resize(g(B),(400,400))]+[cv2.resize(cv2.imread(O+f'st_{n}.jpg'),(348,400)) for n in('mandap','sangeet','haldi','baraat','reception')]))
if WHAT=='paper':
    # every sheet of paper: white with its cut-outs transparent, at 1.5x so the camera can come close
    def sheet(n,m): cv2.imwrite(O+f'pa_{n}.webp',np.dstack([np.full(m.shape+(3,),255,np.uint8),(np.clip(m,0,1)*255).astype(np.uint8)]),[cv2.IMWRITE_WEBP_QUALITY,90]); print(n,m.shape)
    H,W=2880,1620; full=lambda m:cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC)
    a=ink('pc_arch',W/520.,(74,66,592,1096)); h,w=a.shape; M=np.ones((H,W),np.float32); a=cv2.resize(a,(W-60,int(h*(W-60)/w))); y=120; hh=min(a.shape[0],H-y); M[y:y+hh,30:W-30]=a[:hh]; M[y+hh:,60:W-60]=0; M[:,:44]=1; M[:,W-44:]=1; M[1690:,:144]=1; M[1690:,W-144:]=1; M[1690:,144:W-144]=0; sheet('arch',M)
    t=full(ink('pc_trees',2.25,(8,0,712,1272))); sheet('trees',t); l=full(ink('pc_leaves',2.25,(6,16,714,1262))); sheet('leaves',l); f=ink('dh_frame',2.25); xs=np.where((f>.5).sum(0)>400)[0]; ys=np.where((f>.5).sum(1)>400)[0]; f=full(f[ys[0]+1:ys[-1],xs[0]+1:xs[-1]]); f[:int(H*.30),int(W*.42):int(W*.58)]=0; put(f,ink('dh_sun',1.75,(405,395,612,612)),W/2,215); f[:26]=1; sheet('vines',f)
    p=ink('pc_palace',2.6,(0,560,309,1010)); p=np.hstack([p,p[:,::-1]]); M=np.zeros((H,W),np.float32); p=cv2.resize(p,(W,int(p.shape[0]*W/p.shape[1]))); y=int(H*.62)-0; hh=min(p.shape[0],H-y); M[y:y+hh]=p[:hh]; M[y+hh-6:]=1; sheet('palace',M)
    z=ink('dh_frieze',1.9); r=z.max(1)>.5; ys=np.where(r)[0]; z=z[ys[0]-4:ys[-1]+5]; sheet('walk',z)
    s=ink('dh_sun',1.35,(60,50,960,970)); sheet('sun',s)
    o=[]
    for n in('arch','trees','leaves','vines','palace'): i=cv2.imread(O+f'pa_{n}.webp',-1)[...,3]; o.append(cv2.resize(255-i,(340,604),interpolation=3))
    cv2.imwrite(PV+'pa.jpg',np.hstack(o))
if WHAT=='talkies':
    I=cv2.imread(f'{RAW}/poster2.png')[56:2664,56:1474]; H,W=I.shape[:2]; q=lambda P:np.array([[int(x/.62-56),int(y/.62+900-56)] for x,y in P],np.int32); K=.5; small=cv2.resize(I,None,fx=K,fy=K,interpolation=cv2.INTER_AREA)
    def gc(poly,grow=26,shrink=20,it=6,ban=None):
        m=np.zeros((H,W),np.uint8); [cv2.fillPoly(m,[p],1) for p in poly]; m=cv2.resize(m,(small.shape[1],small.shape[0]),interpolation=cv2.INTER_NEAREST); e=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r)); g=np.full(m.shape,cv2.GC_BGD,np.uint8); g[cv2.dilate(m,e(grow))>0]=cv2.GC_PR_BGD; g[m>0]=cv2.GC_PR_FGD; g[cv2.erode(m,e(shrink))>0]=cv2.GC_FGD
        cv2.grabCut(small,g,None,np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_MASK); a=((g==1)|(g==3)).astype(np.uint8); a=cv2.morphologyEx(cv2.morphologyEx(a,cv2.MORPH_OPEN,e(5)),cv2.MORPH_CLOSE,e(9)); n,l,s,_=cv2.connectedComponentsWithStats(a); keep=[k for k in range(1,n) if s[k,4]>1500]; a=np.isin(l,keep).astype(np.float32); return ss(.35,.65,cv2.GaussianBlur(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),1.6))
    groom=q([(343,478),(372,456),(412,462),(414,520),(404,560),(446,580),(478,690),(492,740),(488,785),(455,788),(446,880),(420,900),(426,966),(382,984),(360,1010),(362,1046),(318,1050),(322,900),(290,862),(246,824),(300,720),(278,664),(296,580),(345,556)]); bride=q([(536,516),(572,500),(604,520),(640,620),(662,720),(700,850),(694,920),(730,970),(824,996),(856,1022),(790,1064),(720,1040),(620,1068),(440,1016),(482,872),(500,790),(454,784),(458,756),(482,736),(506,690),(502,620),(522,590)])
    ea=q([(30,410),(130,392),(200,378),(246,400),(268,470),(272,530),(300,548),(270,566),(262,640),(236,680),(214,664),(216,706),(168,706),(150,640),(156,712),(94,712),(96,640),(60,600),(62,700),(30,700)]); eb=q([(920,410),(830,392),(745,378),(704,400),(684,470),(676,530),(648,548),(678,566),(690,650),(722,680),(734,660),(730,706),(782,706),(796,640),(796,714),(856,714),(850,640),(888,600),(888,702),(920,702)])
    C=gc([groom,bride]); E1=gc([ea],20,24); E2=gc([eb],20,24)
    hsv=cv2.cvtColor(small,cv2.COLOR_BGR2HSV).astype(np.float32); h_,w_=small.shape[:2]; yy=np.mgrid[0:h_,0:w_][0]/K; g=np.full((h_,w_),cv2.GC_FGD,np.uint8); g[yy<1540]=cv2.GC_PR_FGD; g[(yy<1540)&(hsv[...,1]>150)&(hsv[...,2]>170)]=cv2.GC_PR_BGD; g[yy<770]=cv2.GC_BGD
    # the roof line as seen in the picture
    roof=q([(30,400),(30,330),(50,200),(86,170),(86,146),(110,140),(112,112),(163,62),(196,112),(212,150),(270,150),(276,88),(313,28),(352,96),(356,140),(376,130),(376,66),(392,60),(394,30),(410,10),(430,24),(478,-12),(524,24),(538,10),(556,30),(556,60),(572,66),(574,134),(596,140),(598,96),(633,28),(674,88),(678,150),(738,150),(752,112),(785,62),(836,112),(838,140),(860,146),(862,170),(890,174),(916,220),(920,400)]); r=np.zeros((H,W),np.uint8); cv2.fillPoly(r,[roof],1); r=cv2.resize(r,(w_,h_),interpolation=cv2.INTER_NEAREST); e=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)); g[(yy<1500)&(cv2.dilate(r,e(17))==0)]=cv2.GC_BGD; g[(yy<1500)&(cv2.erode(r,e(23))>0)]=cv2.GC_FGD
    cv2.grabCut(small,g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); a=((g==1)|(g==3)).astype(np.uint8); a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,e(5)); n,l,s,_=cv2.connectedComponentsWithStats(a); a=(l==1+np.argmax(s[1:,4])).astype(np.float32); P=ss(.35,.65,cv2.GaussianBlur(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),1.6)); P[int(1540):]=1; pb=(P>.5).astype(np.uint8); ct,_=cv2.findContours(pb,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); fh=pb.copy(); cv2.drawContours(fh,ct,-1,1,-1); P=np.maximum(P,cv2.erode(fh,np.ones((5,5))).astype(np.float32))
    # what stands behind the figures is painted in, so they can move a little
    hole=((np.maximum(np.maximum(C,E1),E2)>.02)).astype(np.uint8); hole=cv2.dilate(hole,e(15)); b=cv2.resize(cv2.inpaint(small,cv2.resize(hole,(w_,h_),interpolation=cv2.INTER_NEAREST),7,cv2.INPAINT_TELEA),(W,H),interpolation=cv2.INTER_CUBIC); f=cv2.GaussianBlur(hole.astype(np.float32),(0,0),2)[...,None]; B=(I*(1-f)+b*f).astype(np.uint8)
    sv=lambda n,im,al,qv=90:cv2.imwrite(O+n+'.webp',np.dstack([im,(np.clip(al,0,1)*255).astype(np.uint8)]),[cv2.IMWRITE_WEBP_QUALITY,qv])
    sv('tk_palace',B,P); sv('tk_couple',I,C); sv('tk_eleL',I,E1); sv('tk_eleR',I,E2)
    cu=cv2.imread(f'{RAW}/curtain2.png'); cv2.imwrite(O+'tk_curtain.jpg',cu[:2700],[cv2.IMWRITE_JPEG_QUALITY,88]); ra=cv2.imread(f'{RAW}/rays.png'); cv2.imwrite(O+'tk_rays.jpg',ra,[cv2.IMWRITE_JPEG_QUALITY,88])
    v=np.zeros((H,W,3),np.uint8)+np.array([230,60,60],np.uint8); 
    def ov(v,im,a): return (v*(1-a[...,None])+im*a[...,None]).astype(np.uint8)
    cv2.imwrite(PV+'tk.jpg',np.hstack([cv2.resize(x,(520,int(520*H/W)),interpolation=3) for x in(ov(v,B,P),ov(v,I,C),ov(v,I,np.maximum(E1,E2)))]+[cv2.resize(ra,(520,520))]) if 0 else np.hstack([cv2.resize(x,(620,int(620*H/W)),interpolation=3) for x in(ov(v,B,P),ov(v,I,C),ov(v,I,np.maximum(E1,E2)))]))
