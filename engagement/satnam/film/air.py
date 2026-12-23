"""Air between the camera and things: a little of the sky's own colour, more with distance. c is display BGR 0..1."""
import numpy as np
AIR=dict(jait=((.70,.66,.64),40,620,.55),jnight=((.20,.125,.075),40,700,.5),mahal=((.52,.40,.40),34,170,.5))
def air(c,z,s):
    if s not in AIR: return c
    f,z0,D,mx=AIR[s]; k=np.where(z>2400,0,np.minimum(mx,1-np.exp(-np.maximum(z-z0,0)/D)))[...,None].astype(np.float32); return c*(1-k)+np.array(f,np.float32)*k
