import cv2,numpy as np
im=cv2.imread('../guru_hi.png',cv2.IMREAD_UNCHANGED);h,w=im.shape[:2];a=im[...,3]
b=im[...,:3].astype(int);b[a<128]=255;P=30
white=((b.min(2)>243)).astype(np.uint8);W=cv2.copyMakeBorder(white,P,P,P,P,cv2.BORDER_CONSTANT,value=1)
W=cv2.morphologyEx(W,cv2.MORPH_OPEN,np.ones((3,3)));n,l=cv2.connectedComponents(W,connectivity=4)
bg=l==l[0,0]
for x,y in((365,950),(980,960)): # the two gaps between arm and body
    k=l[y+P-40:y+P+40,x+P-40:x+P+40];v=np.bincount(k[k>0]).argmax() if (k>0).any() else 0;print('gap',x,y,v,(l==v).sum());bg|=(l==v) if v else False
B=bg[P:-P,P:-P].astype(np.uint8);yy=np.arange(h)[:,None]
mx,mn=b.max(2),b.min(2);sat=(mx-mn)/(mx+1);soft=((mn>120)&(sat<.17)&(yy<.735*h))|((mn>236)&(yy>=.735*h))
for _ in range(30): B=np.maximum(B,cv2.dilate(B,np.ones((3,3),np.uint8))*soft.astype(np.uint8))
EL=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
Q=cv2.copyMakeBorder((a>128).astype(np.uint8),40,40,40,40,cv2.BORDER_CONSTANT);Q=cv2.morphologyEx(Q,cv2.MORPH_CLOSE,EL(41));Q=cv2.morphologyEx(Q,cv2.MORPH_OPEN,EL(141));Q=cv2.erode(Q,EL(11));Q=(cv2.GaussianBlur(Q.astype(np.float32),(0,0),9)>.5).astype(np.uint8)[40:-40,40:-40]
B=np.where(yy>.745*h,1-Q,B).astype(np.uint8)
m=1-B;n,l,s,_=cv2.connectedComponentsWithStats(m);m=(l==1+s[1:,4].argmax()).astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
f=cv2.GaussianBlur(m.astype(np.float32),(0,0),5);f=np.clip((f-.6)/.16,0,1)
rgb=im[...,:3].copy();inner=(cv2.erode(m,np.ones((11,11)))*255).astype(np.uint8) # carry edge colour outwards so no white fringe shows
_,lab=cv2.distanceTransformWithLabels(255-inner,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.where(inner>0);L=np.zeros(lab.max()+1,int);L[lab[ys,xs]]=np.arange(len(ys));q=L[lab];rgb2=rgb[ys[q],xs[q]];k=(inner==0);rgb[k]=rgb2[k]
cv2.imwrite('baba_clean.png',np.dstack([rgb,(f*255).astype(np.uint8)]));bgc=np.array([48,32,22]);cv2.imwrite('clean.jpg',(rgb*f[...,None]+bgc*(1-f[...,None])))
