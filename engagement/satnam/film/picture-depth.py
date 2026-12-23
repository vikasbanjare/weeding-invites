import onnxruntime as ort,numpy as np,cv2,sys
s=ort.InferenceSession(sys.argv[1],providers=['CPUExecutionProvider']);nm=s.get_inputs()[0].name
im=cv2.imread(sys.argv[2],cv2.IMREAD_UNCHANGED);h,w=im.shape[:2]
def infer(b):
    x=cv2.resize(b,(518,518),interpolation=cv2.INTER_AREA)[...,::-1]/255.;x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32);d=s.run(None,{nm:x})[0].squeeze();return cv2.resize(d,(b.shape[1],b.shape[0]),interpolation=cv2.INTER_CUBIC)
a=cv2.imread('baba_clean.png',-1)[...,3:]/255.;bg=np.array([120,150,190]);b=(im[...,:3]*a+bg*(1-a)).astype(np.uint8);p=120;q=max(h,w)+2*p;B=np.full((q,q,3),bg,np.uint8);y0,x0=(q-h)//2,(q-w)//2;B[y0:y0+h,x0:x0+w]=b
D=(infer(B)+infer(B[:,::-1])[:,::-1])/2;D=D[y0:y0+h,x0:x0+w]
# finer detail from overlapping closer crops, matched to the whole
acc=np.zeros((h,w));W=np.zeros((h,w));c=820
for y in (0,(h-c)//3,2*(h-c)//3,h-c):
    for x in (0,(w-c)//2,w-c):
        t=infer(b[y:y+c,x:x+c]);R=D[y:y+c,x:x+c];m=a[y:y+c,x:x+c,0]>.9;A=np.stack([t[m],np.ones(m.sum())],1);k=np.linalg.lstsq(A,R[m],rcond=None)[0];g=np.outer(np.hanning(c)+1e-3,np.hanning(c)+1e-3);acc[y:y+c,x:x+c]+=(t*k[0]+k[1])*g;W[y:y+c,x:x+c]+=g
F=acc/W;L=lambda z:cv2.GaussianBlur(z,(0,0),24);D=D+.8*(F-L(F))
m=a[...,0]>.5;lo,hi=np.percentile(D[m],[1,99.7]);D=((D-lo)/(hi-lo));np.save('baba.npy',D.astype(np.float32));cv2.imwrite('baba.jpg',D.clip(0,1)*255*m)
