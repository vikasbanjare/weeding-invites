"""Air between the camera and things: a little of the sky's own colour, more with distance. c is display BGR 0..1."""
import numpy as np,cv2
AIR=dict(jait=((.70,.66,.64),40,620,.55),jnight=((.20,.125,.075),40,700,.5),mahal=((.52,.40,.40),34,170,.5))
def air(c,z,s):
    if s not in AIR: return c
    f,z0,D,mx=AIR[s]; k=np.where(z>2400,0,np.minimum(mx,1-np.exp(-np.maximum(z-z0,0)/D)))[...,None].astype(np.float32); return c*(1-k)+np.array(f,np.float32)*k
def depth(z,s):
    """out of focus things spread past their outline, so let the nearer depth spread with them"""
    z=np.minimum(z,3000.).astype(np.float32); k=max(z.shape)/1920; E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(n*k)|1,)*2)
    if s=='card':
        near=z<3.0; far=np.where(near,1e6,z).astype(np.float32); f=cv2.erode(far,E(58)); f=np.where(f>1e5,z,f).astype(np.float32); w=np.where(near,0,1).astype(np.float32); f=cv2.GaussianBlur(f*w,(0,0),16*k)/np.maximum(cv2.GaussianBlur(w,(0,0),16*k),1e-3); z=np.where(near,z,np.maximum(f,3.)).astype(np.float32); return cv2.erode(z,E(7))
    return cv2.erode(z,np.ones((3,3),np.uint8))
