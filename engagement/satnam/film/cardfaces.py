"""Swaps only the gold card's printed face on the website: two views, two languages, two shapes. The card stands where it stood,
so its depth and lamp maps stay. python cardfaces.py <web img dir> <v|h> <views of the English card> [views of the Hindi card]"""
import sys,os,numpy as np,cv2; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from air import air
W,V,EN=sys.argv[1:4]; HI=sys.argv[4] if len(sys.argv)>4 else None; S=(900,1600) if V=='v' else (1920,1080)
for d,x in((EN,''),(HI,'hi')):
    for n in(168,210) if d else():
        z=np.load(f'{d}/{n:04d}.npz'); c=cv2.imread(f'{d}/{n:04d}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/65535; c=cv2.resize(air(c[...,:3],z['z'],'card')*255,S,interpolation=cv2.INTER_AREA); c=c+np.random.default_rng(n).normal(0,.7,c.shape[:2])[...,None]
        p=f'{W}/{V}/card{n}{x}.webp'; old=cv2.imread(p); new=np.clip(c,0,255).astype(np.uint8); d_=np.abs(new.astype(int)-old.astype(int)).max(2); edge=np.r_[d_[:60].ravel(),d_[-60:].ravel()]; cv2.imwrite(p,new,[cv2.IMWRITE_WEBP_QUALITY,76]); print(p[-14:],old.shape,new.shape,'away from the card',round(float(edge.mean()),2),'changed',round(float((d_>24).mean()*100),2),'%',os.path.getsize(p)//1024,'KB')
