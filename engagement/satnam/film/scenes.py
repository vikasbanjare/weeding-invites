"""Photoreal film scenes, path traced with Cycles. Shares its materials and small props with ../../wedding/shorts/marble.py.
python scenes.py <assets> <out> <v|h> <baba|jait|mahal|card> <key,key,...|test:u,u>     env RES SPP TH
Each key view saves: NNN.png (display colour), NNN.npz (depth, share of lamp light, camera) for rebuild.py"""
import sys,os,math,random,json,time,re
A,OUT,VW,SCN,KEYS=sys.argv[1:6]; HERE=os.path.dirname(os.path.abspath(__file__)); os.makedirs(OUT,exist_ok=True)
src=open(f'{HERE}/../../wedding/shorts/marble.py').read(); argv=sys.argv; sys.argv=['x',A,OUT,VW,'none']
cutat=lambda a,b:src[src.index(a):src.index(b)]
exec(src[:src.index("for s in (-1,1):\n    for i in range(6):\n        y=-.4+i*BAY")]); exec(cutat('def box(','YE=17.4')); exec(cutat('def marigold(','for s in(-1,1):\n    for i in range(6):\n        y=-.4+i*BAY; x=s*2.93')); exec(cutat('DIYA=lathe(','FLS=[]'))
import numpy as np
RES=int(os.environ.get('RES','100')); SPP=int(os.environ.get('SPP','64')); NF={'baba':240,'jait':210,'mahal':210,'card':210,'river':120,'seven':24,'jnight':48}[SCN]; tall=VW=='v'
mix=lambda a,b,k:a+(b-a)*k; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def pom(seed):
    R=random.Random(seed); v=[];f=[]; n=118
    for k in range(n):
        t=(k+.5)/n; ph=math.acos(1-1.72*t); a=k*2.39996+R.uniform(-.2,.2); d=Vector((math.sin(ph)*math.cos(a),math.sin(ph)*math.sin(a),math.cos(ph)*.80)); u=d.cross(Vector((0,0,1))+Vector((.01,.02,0))).normalized(); w=d.cross(u).normalized(); L=R.uniform(.0125,.0165)*(.75+.4*math.sin(ph)); W=L*R.uniform(.62,.85); b=d*(.0165+.004*math.sin(ph)); out=(d*.62+w*R.uniform(-.75,-.25)).normalized(); q=len(v)
        for m in range(4):
            y=m/3; wd=W*(.35+.75*y-.32*y*y)
            for e in(-1,0,1): v.append(b+out*L*y+u*wd*e*.8+d*(.0022*math.cos(e*2.4+k)*y+.0015*math.sin(9*e+k)*(y>.9)))
        for m in range(3):
            for e in range(2): z=q+m*3+e; f.append((z,z+3,z+4,z+1))
    return mesh('pom',v,f)
def mari(n,c0,c1,c2):
    m=N(n); g=m.n('NewGeometry'); o=m.n('ObjectInfo'); a=m.ramp(o.outputs['Random'],[(0,c0),(.55,c1),(1,c2)]); b=m.ramp(g.outputs['Random Per Island'],[(0,(.80,.70,.62)),(1,(1,1,1))]); q=m.n('MixRGB',blend_type='MULTIPLY',Fac=1.); m.l(a,q.inputs[1]); m.l(b,q.inputs[2]); ao=m.n('AmbientOcclusion',samples=4); ao.inputs['Distance'].default_value=.012; w=m.n('MixRGB',blend_type='MULTIPLY',Fac=1.); m.l(q.outputs[0],w.inputs[1]); m.l(m.ramp(ao.outputs['AO'],[(.05,(.72,.42,.22)),(.55,(1,1,1))]),w.inputs[2]); c=w.outputs[0]; m.l(c,m.b.inputs['Base Color']); setb(m,Roughness=.62); tr=m.n('BsdfTranslucent'); m.l(c,tr.inputs[0]); x=m.n('MixShader'); x.inputs[0].default_value=.30; m.l(m.b.outputs[0],x.inputs[1]); m.l(tr.outputs[0],x.inputs[2]); m.l(x.outputs[0],m.out.inputs[0]); return m.m
POM=[pom(i) for i in range(6)]; MO=mari('mo',(.90,.22,.006),(.96,.36,.012),(.98,.46,.02)); MY=mari('my',(.96,.58,.02),(.98,.68,.05),(1.,.78,.12)); POMY=[p.copy() for p in POM]
for p in POM: p.materials.append(MO)
for p in POMY: p.materials.append(MY)
LEAFM=petal('mleaf',(.02,.085,.012),(.05,.15,.02)); 
def leafmesh():
    v=[];f=[]
    for i in range(9):
        y=i/8; w=.17*math.sin(math.pi*min(1,.06+y*.94))**.8
        for e in(-1,-.5,0,.5,1): v.append((e*w,.0+.06*math.sin(y*3)+abs(e)*.03,-y))
    for i in range(8):
        for e in range(4): q=i*5+e; f.append((q,q+5,q+6,q+1))
    m=mesh('ml',v,f); m.materials.append(LEAFM); return m
MLEAF=leafmesh()
def garland(pts,s=1.25,yel=5):
    q=[Vector(p) for p in pts]; seg=[(b-a).length for a,b in zip(q,q[1:])]; T=sum(seg); st=.0385*s; n=max(2,int(T/st)); acc=0; k=0; out=[]
    for i in range(n+1):
        d=i*T/n
        while k<len(seg)-1 and d>acc+seg[k]: acc+=seg[k]; k+=1
        out.append(q[k]+(q[k+1]-q[k])*min(1,max(0,(d-acc)/max(seg[k],1e-6))))
    for i,p in enumerate(out):
        d=(out[min(i+1,n)]-out[max(i-1,0)]).normalized(); side=(Vector((random.gauss(0,.55),-1,random.gauss(0,.55)))); side=(side-d*side.dot(d)*.55).normalized(); e=side.to_track_quat('Z','Y').to_euler(); z=s*random.uniform(.86,1.16); o=add('g',(POMY if i%yel==yel-1 else POM)[random.randrange(6)],p+Vector((random.gauss(0,.0035*s),random.uniform(-.004,.004)*s,random.gauss(0,.0035*s))),e,(z,z,z*random.uniform(.85,1.05)))
    return out
def tassel(p,s=1.25,n=4):
    p=Vector(p)
    for i in range(n): z=s*(1.05-.12*i); add('g',POMY[i%6] if i%2 else POM[i%6],p+Vector((random.gauss(0,.002),0,-.036*s*i)),(R90+random.uniform(-.3,.3),0,random.uniform(0,6)),z)
    for a in(-.5,0,.5): add('lf',MLEAF,p+Vector((0,-.004,.01)),(random.uniform(-.1,.1),a,a*.5),.10*s)
FLP=[] # flame places, drawn alive in rebuild.py: x,y,z,size
LG='lamps'; vl=sc.view_layers[0]; vl.lightgroups.add(name=LG); GR=[LG]
if SCN=='seven':
    for i in range(7): vl.lightgroups.add(name=f'g{i}g'); GR.append(f'g{i}g')
def light(kind,e,c,loc,size=.02,grp=False,to=None,**k):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=c
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    for a,v in k.items(): setattr(l,a,v)
    o=add('l',l,loc); 
    if to is not None: o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if kind in('POINT','SPOT') and size>.1: o.visible_glossy=False
    if kind=='AREA': o.visible_glossy=not grp; o.visible_camera=False
    if grp: o.lightgroup=grp if isinstance(grp,str) else LG
    return o
CLAY=N('clay'); _n=CLAY.n('TexNoise',Scale=60.,Detail=6.); CLAY.l(CLAY.ramp(_n.outputs['Fac'],[(.3,(.13,.040,.017)),(.75,(.25,.082,.034))]),CLAY.b.inputs['Base Color']); setb(CLAY,Roughness=.75); _b=CLAY.n('Bump',Strength=.25,Distance=.001); CLAY.l(_n.outputs['Fac'],_b.inputs['Height']); CLAY.l(_b.outputs[0],CLAY.b.inputs['Normal'])
CLAYD=lathe('clayd',dense([(0,0),(.034,0),(.04,.004),(.062,.028),(.074,.046),(.076,.052),(.071,.052),(.058,.034),(.03,.018),(0,.015)],4),64); CLAYD.materials.append(CLAY.m)
for v in CLAYD.vertices:
    a=math.atan2(v.co.y,v.co.x); k=max(0,math.cos(a+math.pi/2))**7*ss(.012,.05,v.co.z); v.co.x*=1-k*.25; v.co.y*=1+k*.36; v.co.z+=k*.008
WICK=lathe('wick',[(0,.0),(.0035,.0),(.003,.022),(0,.024)],8); WM=N('wick'); setb(WM,Base_Color=(.03,.02,.015,1)); WICK.materials.append(WM.m)
OILD=(lambda m:(setb(m,Base_Color=(.16,.055,.008,1),Roughness=.04,Specular_IOR_Level=.7),m.m)[1])(N('oild'))
def lamp(x,y,z,s=1.,e=1.5,clay=True,body=True,refl=True,grp=LG):
    if body: add('d',CLAYD if clay else DIYA,(x,y,z),(0,0,random.uniform(-.5,.5)),s,None if clay else BRASS); add('o',OIL,(x,y,z-.006*s),(0,0,0),s,OILD); add('w',WICK,(x,y,z+.032*s),(.12,0,0),s)
    if refl: f=add('f',FL,(x,y,z+.05*s),(0,0,0),(s*1.0,s*1.0,s*1.15),FM); f.visible_camera=False; f.visible_shadow=False; f.visible_diffuse=False; f.lightgroup=grp
    FLP.append((x,y,z+.047*s,s*.066)); light('POINT',e*s*s,(1,.47,.15),(x,y,z+.085*s),.011*s,grp)
def petals(n,fx,fy,z,s=(.8,1.3),mats=(ROSE,ROSE,ORANGE,IVORY)):
    for _ in range(n): add('p',rp(random.choice(mats)),(fx(),fy(),z),(random.uniform(-.25,.25),random.uniform(-.25,.25),random.uniform(0,6.3)),random.uniform(*s))
def world(col,st):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=st; return w.node_tree,b
def tex(m,path,data=False):
    q=m.n('TexImage'); q.image=bpy.data.images.load(path,check_existing=True); q.extension='EXTEND'; q.interpolation='Cubic'
    if data: q.image.colorspace_settings.name='Non-Color'
    return q
def raydisc(R,n=72,teeth=.0):
    v=[(0,0,.02)];f=[]
    for ring,(r,z) in enumerate(((.30,.02),(.315,.032),(.33,.02),(1.,.0))):
        for j in range(n*4): a=2*math.pi*j/(n*4); k=(.5+.5*math.cos(a*n)); rr=r*R; zz=z+(k*.018 if ring==3 else (k*.004 if ring==2 else 0)); v.append((rr*math.cos(a),rr*math.sin(a),zz))
    m=n*4
    for j in range(m): f.append((0,1+j,1+(j+1)%m))
    for r in range(3):
        for j in range(m): a=1+r*m+j;b=1+r*m+(j+1)%m; f.append((a,a+m,b+m,b))
    return mesh('disc',v,f,False)
fstop=2.8; exposure=0.; look='AgX - Medium High Contrast'; vt='AgX'
# ============================================================ Baba Ji ==========
if SCN=='baba':
    import bpy
    D=np.load(f'{A}/../depth/baba.npy'); im=bpy.data.images.load(f'{A}/../depth/baba_clean.png'); W0,H0=im.size; px=np.array(im.pixels[:],np.float32).reshape(H0,W0,4)[::-1]; al=px[...,3]
    try: import cv2
    except Exception: cv2=None
    dt=np.load(f'{A}/../depth/edge.npy') # distance from the outline, pixels
    H=1.62; k=H/H0; st=3; gy=np.arange(0,H0,st); gx=np.arange(0,W0,st); inside=al>.5
    Z=D*.46-.17*(1-np.sqrt(np.clip(1-(1-np.clip(dt/46,0,1))**2,0,1)))
    idx=-np.ones((len(gy),len(gx)),int); v=[];uv=[]
    for i,y in enumerate(gy):
        for j,x in enumerate(gx):
            if x<8 or x>W0-8: continue
            if al[y,x]>.03: idx[i,j]=len(v); v.append(((x-W0/2)*k,-Z[y,x],(H0-y)*k)); uv.append(((x+.5)/W0,1-(y+.5)/H0))
    f=[(idx[i+1,j],idx[i+1,j+1],idx[i,j+1],idx[i,j]) for i in range(len(gy)-1) for j in range(len(gx)-1) if min(idx[i+1,j],idx[i+1,j+1],idx[i,j+1],idx[i,j])>=0]
    me=mesh('baba',v,f); ul=me.uv_layers.new(name='uv'); L=np.array([uv[l.vertex_index] for l in me.loops],np.float32); ul.data.foreach_set('uv',L.ravel())
    m=N('baba'); t=tex(m,f'{A}/../depth/baba_clean.png'); m.l(t.outputs['Color'],m.b.inputs['Base Color']); setb(m,Roughness=.46,Specular_IOR_Level=.35,Subsurface_Weight=.12,Subsurface_Scale=.02); m.b.inputs['Subsurface Radius'].default_value=(1.,.35,.18)
    t2=tex(m,f'{A}/../depth/detail.png',True); b=m.n('Bump',Strength=.22,Distance=.006); m.l(t2.outputs['Color'],b.inputs['Height']); m.l(b.outputs[0],m.b.inputs['Normal']); m.l(t.outputs['Alpha'],m.b.inputs['Alpha'])
    ZB=.86; add('baba',me,(0,.02,ZB),mat=m.m)
    # carved niche in white marble
    P=panel(4.6,4.6,2.02,1.95,1.02,.16); add('ar',P,(0,-.12,0),(R90,0,0),mat=WHITE)
    for off,r in((.09,.013),(.155,.006),(.19,.006)): add('t',trim(2.02,1.95,1.02,off,r),(0,-.29,0),(R90,0,0),mat=BRASS)
    P2=panel(6.4,6.6,3.0,2.75,1.35,.14); add('ar',P2,(0,-.62,0),(R90,0,0),mat=WHITE)
    for off,r in((.11,.016),(.19,.007)): add('t',trim(3.0,2.75,1.35,off,r),(0,-.77,0),(R90,0,0),mat=BRASS)
    for q in(-1,1):
        add('col',COL,(q*1.32,-.42,.62),s=(.82,.82,.86),mat=WHITE); add('ring',RING,(q*1.32,-.42,1.05),s=.83,mat=BRASS); add('ring',RING,(q*1.32,-.42,2.16),s=.83,mat=BRASS)
        for x,z,s in((1.12,2.92,2.2),(.74,3.13,1.2)): add('ros',ROS,(q*x,-.285,z),(R90,0,0),s,BRASS)
        for x,z,s in((1.62,4.05,2.8),): add('ros',ROS,(q*x,-.765,z),(R90,0,0),s,BRASS)
    GOLD=N('gold'); n_=GOLD.n('TexNoise',Scale=26.,Detail=8.,Roughness=.7); GOLD.l(GOLD.ramp(n_.outputs['Fac'],[(.3,(.72,.40,.12)),(.7,(1.,.68,.28))]),GOLD.b.inputs['Base Color']); setb(GOLD,Metallic=1.,Roughness=.34); b=GOLD.n('Bump',Strength=.12,Distance=.004); GOLD.l(n_.outputs['Fac'],b.inputs['Height']); GOLD.l(b.outputs[0],GOLD.b.inputs['Normal'])
    box('bk',-1.6,1.6,.42,.5,0,4.6,PANEL,0); add('halo',raydisc(.78),(0,.37,2.06),(R90,0,0),mat=GOLD.m); add('hr',curve('c',[[(.8*math.cos(a/60*math.pi),.8*math.sin(a/60*math.pi),0) for a in range(120)]],0,.02,4,None),(0,.36,2.06),(R90,0,0),mat=BRASS)
    for i in range(28): a=2*math.pi*i/28; add('ros',ROS,(.9*math.cos(a),.41,2.06+.9*math.sin(a)),(R90,a,0),.62,BRASS)
    # stepped marble seat, lamp ledge
    box('s1',-1.18,1.18,-.62,.42,.62,.80,WHITE,.02); box('s2',-1.06,1.06,-.55,.42,.80,.875,WHITE,.018); box('s0',-3.4,3.4,-1.35,.42,.0,.62,WHITE,.02); box('g',-3.4,3.4,-1.362,-1.345,.5,.52,BRASS,0); box('g',-1.19,1.19,-.632,-.615,.70,.712,BRASS,0)
    for i in range(23): add('ros',ROS,((i-11)*.16,-1.352,.40),(R90,0,0),.72,BRASS)
    box('fl',-6,6,-7,-1.34,-.3,0,FLOOR,0)
    for i in range(9): x=(i-4)*.27; lamp(x,-1.08-.05*abs(math.cos(i*1.3)),.62,1.15,1.7)
    for x,y in((-1.62,-1.02),(1.62,-1.02),(-1.9,-.95),(1.9,-.95)): lamp(x,y,.62,1.3,2.1)
    for a_,b_ in(((-.98,-.33,2.42),(-.55,-.33,2.86)),((-.55,-.33,2.86),(0,-.33,3.05)),((0,-.33,3.05),(.55,-.33,2.86)),((.55,-.33,2.86),(.98,-.33,2.42))): garland(catenary(a_,b_,.075,17),1.15)
    for q in(-1,1): garland([Vector((q*.985,-.33,2.40-i*.043)) for i in range(31)],1.15)
    for a_,b_ in((-1.19,-.4),(-.4,.4),(.4,1.19)): garland(catenary((a_,-.68,.79),(b_,-.68,.79),.095,22),1.05,7)
    for x_ in(-1.19,-.4,.4,1.19): tassel((x_,-.69,.79),1.05,3)
    for q in(-1,1): tassel((q*.985,-.335,1.09),1.15,4)
    for x_,z_ in((-.985,2.42),(-.55,2.86),(0,3.05),(.55,2.86),(.985,2.42)): tassel((x_,-.345,z_),1.1,2)
    petals(260,lambda:random.gauss(0,1.0),lambda:random.uniform(-1.3,-.7),.625); petals(500,lambda:random.gauss(0,1.5),lambda:-1.5-abs(random.gauss(0,.8)),.004)
    for i in range(46): add('m',MG[i%4],(random.choice((-1,1))*random.uniform(.2,1.9),random.uniform(-.98,-.7),.632),(random.uniform(-.3,.3),random.uniform(-.3,.3),random.uniform(0,6)),random.uniform(1.1,1.6))
    world((.35,.45,.7),.05)
    light('AREA',38,(1,.90,.78),(-2.3,-3.9,4.2),1.3,to=(0,-.2,1.7)); light('AREA',11,(.52,.68,1.),(3.2,-3.4,2.6),1.6,to=(0,0,1.6)); light('AREA',9,(1,.72,.40),(0,.05,3.25),.4,to=(0,.36,2.0)); light('AREA',15,(1,.60,.30),(0,-2.2,.75),1.2,to=(0,-.2,1.9),grp=True)
    def pose(u):
        e=ss(-.12,1.1,u); d=mix(6.6,4.2,e) if tall else mix(5.7,4.55,e); a=mix(-.16,.10,ss(-.1,1.1,u)); return Vector((math.sin(a)*d,-.4-math.cos(a)*d,mix(1.45,1.86,e))),Vector((0,-.1,mix(1.70,1.80,e) if tall else mix(1.62,1.60,e))),d-.05
    lens=(42,33)[not tall]; fstop=3.2; exposure=.16
# ============================================================ outdoors =========
def nightsky(st=.055,moon=(.30,.42,.85)):
    T,bg=world((0,0,0),1.); n=T.nodes; co=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); T.links.new(co.outputs['Generated'],sp.inputs[0]); rp=n.new('ShaderNodeValToRGB'); T.links.new(sp.outputs['Z'],rp.inputs[0]); e=rp.color_ramp.elements; e[0].position=0; e[0].color=(.055,.075,.125,1); e[1].position=.75; e[1].color=(.006,.011,.034,1); q=e.new(.16); q.color=(.022,.036,.085,1)
    vo=n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=170; T.links.new(co.outputs['Generated'],vo.inputs['Vector']); m1=n.new('ShaderNodeMapRange'); m1.inputs[1].default_value=.0; m1.inputs[2].default_value=.085; m1.inputs[3].default_value=1; m1.inputs[4].default_value=0; T.links.new(vo.outputs['Distance'],m1.inputs[0]); sc_=n.new('ShaderNodeSeparateColor'); T.links.new(vo.outputs['Color'],sc_.inputs[0]); pw=n.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=9; T.links.new(sc_.outputs[0],pw.inputs[0]); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; T.links.new(pw.outputs[0],mu.inputs[0]); T.links.new(m1.outputs[0],mu.inputs[1]); m2=n.new('ShaderNodeMath'); m2.operation='MULTIPLY'; m2.inputs[1].default_value=5.; T.links.new(mu.outputs[0],m2.inputs[0]); em=n.new('ShaderNodeMixRGB'); em.blend_type='ADD'; em.inputs[0].default_value=1; T.links.new(rp.outputs[0],em.inputs[1]); T.links.new(m2.outputs[0],em.inputs[2]); T.links.new(em.outputs[0],bg.inputs[0]); return T,bg
def sky(elev,rot,strength,clouds=.5):
    T,bg=world((0,0,0),strength); n=T.nodes; s=n.new('ShaderNodeTexSky'); s.sky_type='MULTIPLE_SCATTERING'; s.sun_elevation=math.radians(elev); s.sun_rotation=math.radians(rot); s.sun_disc=False; s.altitude=250; s.aerosol_density=1.6; s.ozone_density=1.4
    co=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); T.links.new(co.outputs['Generated'],sp.inputs[0]); ad=n.new('ShaderNodeMath'); ad.inputs[1].default_value=.12; T.links.new(sp.outputs['Z'],ad.inputs[0]); dv=n.new('ShaderNodeVectorMath'); dv.operation='DIVIDE'; T.links.new(co.outputs['Generated'],dv.inputs[0]); T.links.new(ad.outputs[0],dv.inputs[1])
    mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.55,1.5,0); mp.inputs['Rotation'].default_value=(0,0,.5); T.links.new(dv.outputs[0],mp.inputs[0]); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.15; no.inputs['Detail'].default_value=11; no.inputs['Roughness'].default_value=.58; no.inputs['Distortion'].default_value=.45; T.links.new(mp.outputs[0],no.inputs['Vector'])
    r=n.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=.47; r.inputs[2].default_value=.74; r.inputs[4].default_value=clouds; T.links.new(no.outputs['Fac'],r.inputs[0]); mx=n.new('ShaderNodeMixRGB'); T.links.new(r.outputs[0],mx.inputs[0]); T.links.new(s.outputs[0],mx.inputs[1]); return T,bg,mx,sp
def pool(x0,x1,y0,y1,z,bump=.05,scale=1.1):
    m=N('pool'); g=m.n('NewGeometry'); mp=m.n('Mapping'); m.l(g.outputs['Position'],mp.inputs['Vector']); mp.inputs['Scale'].default_value=(1.,.55,1.); a=m.n('TexNoise',Scale=scale,Detail=4.,Roughness=.45); m.l(mp.outputs[0],a.inputs['Vector']); b=m.n('Bump',Strength=bump,Distance=.06); m.l(a.outputs['Fac'],b.inputs['Height']); m.l(b.outputs[0],m.b.inputs['Normal']); mp2=m.n('Mapping'); m.l(g.outputs['Position'],mp2.inputs['Vector']); mp2.inputs['Scale'].default_value=(.55,2.1,1.); a2=m.n('TexNoise',Scale=scale*4.2,Detail=5.,Roughness=.55); m.l(mp2.outputs[0],a2.inputs['Vector']); b2=m.n('Bump',Strength=bump*.75,Distance=.018); m.l(a2.outputs['Fac'],b2.inputs['Height']); m.l(b.outputs[0],b2.inputs['Normal']); m.l(b2.outputs[0],m.b.inputs['Normal']); setb(m,Base_Color=(.008,.022,.026,1),Roughness=.03,IOR=1.33,Specular_IOR_Level=.8); o=add('pool',mesh('w',[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)]),mat=m.m); return o
def stone(n,base,dark,scale,rough=(.55,.8),bump=.2,tiles=None): 
    m=N(n); g=m.n('NewGeometry'); a=m.n('TexNoise',Scale=scale,Detail=10.,Roughness=.66); m.l(g.outputs['Position'],a.inputs['Vector']); big=m.n('TexNoise',Scale=scale*.12,Detail=5.); m.l(g.outputs['Position'],big.inputs['Vector']); c1=m.ramp(a.outputs['Fac'],[(.25,dark),(.72,base)]); q=m.n('MixRGB',blend_type='MULTIPLY',Fac=.6); m.l(c1,q.inputs[1]); m.l(m.ramp(big.outputs['Fac'],[(.32,(.66,.62,.58)),(.62,(1,1,1))]),q.inputs[2]); col_=q.outputs[0]; b=m.n('Bump',Strength=bump,Distance=.02); m.l(a.outputs['Fac'],b.inputs['Height']); bo=b
    if tiles:
        br=m.n('TexBrick',offset=.5); 
        for k_,v_ in {'Scale':1,'Mortar Size':tiles*.012,'Mortar Smooth':.4,'Brick Width':tiles*1.6,'Row Height':tiles,'Color1':(1,1,1,1),'Color2':(.8,.77,.73,1),'Mortar':(.3,.26,.22,1)}.items(): br.inputs[k_].default_value=v_
        m.l(g.outputs['Position'],br.inputs['Vector']); r=m.n('MixRGB',blend_type='MULTIPLY',Fac=.9); m.l(col_,r.inputs[1]); m.l(br.outputs['Color'],r.inputs[2]); col_=r.outputs[0]; bo=m.n('Bump',Strength=.5,Distance=.015,invert=True); m.l(br.outputs['Fac'],bo.inputs['Height']); m.l(b.outputs[0],bo.inputs['Normal'])
    ao=m.n('AmbientOcclusion',samples=4); ao.inputs['Distance'].default_value=1.2; w=m.n('MixRGB',blend_type='MULTIPLY',Fac=.55); m.l(col_,w.inputs[1]); m.l(m.ramp(ao.outputs['AO'],[(.15,(.42,.33,.26)),(.8,(1,1,1))]),w.inputs[2]); m.l(w.outputs[0],m.b.inputs['Base Color']); m.l(bo.outputs[0],m.b.inputs['Normal']); mr=m.n('MapRange'); m.l(a.outputs['Fac'],mr.inputs[0]); mr.inputs[3].default_value=rough[1]; mr.inputs[4].default_value=rough[0]; m.l(mr.outputs[0],m.b.inputs['Roughness']); return m.m
def concrete():
    m=N('conc'); g=m.n('NewGeometry'); P=g.outputs['Position']; a=m.n('TexNoise',Scale=1.3,Detail=10.,Roughness=.68); m.l(P,a.inputs['Vector']); mp=m.n('Mapping'); mp.inputs['Scale'].default_value=(1.5,1.5,.045); m.l(P,mp.inputs['Vector']); st=m.n('TexNoise',Scale=1.6,Detail=6.,Roughness=.6); m.l(mp.outputs[0],st.inputs['Vector']); big=m.n('TexNoise',Scale=.09,Detail=4.); m.l(P,big.inputs['Vector'])
    c=m.ramp(a.outputs['Fac'],[(.22,(.74,.72,.68)),(.5,(.85,.835,.80)),(.78,(.90,.89,.865))])
    for src,ra,fa in((st.outputs['Fac'],[(.34,(.66,.61,.54)),(.52,(1,1,1))],.5),(big.outputs['Fac'],[(.35,(.86,.84,.80)),(.65,(1,1,1))],.7)): q=m.n('MixRGB',blend_type='MULTIPLY',Fac=fa); m.l(c,q.inputs[1]); m.l(m.ramp(src,ra),q.inputs[2]); c=q.outputs[0]
    sp=m.n('SeparateXYZ'); m.l(P,sp.inputs[0]); w=m.n('Math',operation='FRACT'); d=m.n('Math',operation='DIVIDE'); m.l(sp.outputs['Z'],d.inputs[0]); d.inputs[1].default_value=2.35; m.l(d.outputs[0],w.inputs[0]); jt=m.ramp(w.outputs[0],[(0,(0,0,0)),(.012,(0,0,0)),(.03,(1,1,1)),(1,(1,1,1))]); q=m.n('MixRGB',blend_type='MULTIPLY',Fac=.28); m.l(c,q.inputs[1]); m.l(jt,q.inputs[2]); c=q.outputs[0]
    ao=m.n('AmbientOcclusion',samples=6); ao.inputs['Distance'].default_value=2.2; q=m.n('MixRGB',blend_type='MULTIPLY',Fac=.8); m.l(c,q.inputs[1]); m.l(m.ramp(ao.outputs['AO'],[(.1,(.55,.49,.42)),(.75,(1,1,1))]),q.inputs[2]); m.l(q.outputs[0],m.b.inputs['Base Color']); b=m.n('Bump',Strength=.35,Distance=.03); m.l(a.outputs['Fac'],b.inputs['Height']); b2=m.n('Bump',Strength=.6,Distance=.03); m.l(jt,b2.inputs['Height']); m.l(b.outputs[0],b2.inputs['Normal']); m.l(b2.outputs[0],m.b.inputs['Normal']); mr=m.n('MapRange'); m.l(a.outputs['Fac'],mr.inputs[0]); mr.inputs[3].default_value=.92; mr.inputs[4].default_value=.62; m.l(mr.outputs[0],m.b.inputs['Roughness']); return m.m
def varied(n,col,st,cell):
    """lit openings: each differs in warmth and strength, some are dark; light falls off inside the opening"""
    m=N(n); g=m.n('NewGeometry'); v=m.n('TexVoronoi',Scale=1/cell); m.l(g.outputs['Position'],v.inputs['Vector']); s2=m.n('SeparateColor'); m.l(v.outputs['Color'],s2.inputs[0]); a=m.ramp(s2.outputs[0],[(0,(.05,.05,.05)),(.22,(.12,.12,.12)),(.3,(.45,.45,.45)),(1,(1.,1.,1.))]); f=m.n('TexNoise',Scale=.9/cell*2,Detail=3.); m.l(g.outputs['Position'],f.inputs['Vector']); b=m.ramp(f.outputs['Fac'],[(.3,(.25,.25,.25)),(.7,(1.1,1.1,1.1))]); q=m.n('MixRGB',blend_type='MULTIPLY',Fac=1.); m.l(a,q.inputs[1]); m.l(b,q.inputs[2]); c=m.ramp(s2.outputs[1],[(0,(1,.34,.07)),(1,(1,.58,.24))]); mu=m.n('Math',operation='MULTIPLY'); mu.inputs[1].default_value=st; m.l(q.outputs[0],mu.inputs[0]); setb(m,Base_Color=(.02,.015,.01,1),Roughness=.12); m.l(c,m.b.inputs['Emission Color']); m.l(mu.outputs[0],m.b.inputs['Emission Strength']); return m.m
def cloth(n,c0,c1,tr_=.5):
    m=N(n); o=m.n('ObjectInfo'); c=m.ramp(o.outputs['Random'],[(0,c0),(1,c1)]); m.l(c,m.b.inputs['Base Color']); setb(m,Roughness=.85,Sheen_Weight=.3); t=m.n('BsdfTranslucent'); m.l(c,t.inputs[0]); x=m.n('MixShader'); x.inputs[0].default_value=tr_; m.l(m.b.outputs[0],x.inputs[1]); m.l(t.outputs[0],x.inputs[2]); m.l(x.outputs[0],m.out.inputs[0]); return m.m
def drape(w,h,gather,side,folds=7):
    """a curtain tied back to one side"""
    v=[];f=[];nx,nz=48,26
    for j in range(nz+1):
        t=j/nz; tie=math.exp(-((t-.62)/.16)**2); W=w*(1-gather*(.25*t+.75*tie))
        for i in range(nx+1): u=i/nx; v.append((side*(w/2-u*W),.045*math.sin(u*folds*6.283+t*1.3)*(1-.55*tie)*(.5+.6*t),h*(1-t)))
    for j in range(nz):
        for i in range(nx): a=j*(nx+1)+i; f.append((a,a+1,a+nx+2,a+nx+1))
    return mesh('drape',v,f)
def trees():
    lf=N('leafc'); t=tex(lf,f'{A}/../sat/sprig.png'); oi=lf.n('ObjectInfo'); c=lf.ramp(oi.outputs['Random'],[(0,(.028,.075,.014)),(1,(.085,.12,.02))]); q=lf.n('MixRGB',blend_type='MULTIPLY',Fac=1.); lf.l(t.outputs['Color'],q.inputs[1]); lf.l(c,q.inputs[2]); g=lf.n('MixRGB',blend_type='ADD',Fac=1.); lf.l(q.outputs[0],g.inputs[1]); lf.l(q.outputs[0],g.inputs[2]); d=lf.n('BsdfDiffuse'); tr=lf.n('BsdfTranslucent'); lf.l(g.outputs[0],d.inputs[0]); lf.l(g.outputs[0],tr.inputs[0]); mx=lf.n('MixShader'); mx.inputs[0].default_value=.45; lf.l(d.outputs[0],mx.inputs[1]); lf.l(tr.outputs[0],mx.inputs[2]); tp=lf.n('BsdfTransparent'); m2=lf.n('MixShader'); th=lf.n('Math',operation='GREATER_THAN'); th.inputs[1].default_value=.4; lf.l(t.outputs['Alpha'],th.inputs[0]); lf.l(th.outputs[0],m2.inputs[0]); lf.l(tp.outputs[0],m2.inputs[1]); lf.l(mx.outputs[0],m2.inputs[2]); lf.l(m2.outputs[0],lf.out.inputs[0])
    bk=stone('bark',(.16,.11,.075),(.05,.035,.025),6.,(.8,.95),.6); return lf.m,bk
def glb():
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{A}/../sat/world.glb'); return [o for o in bpy.data.objects if o not in before and o.type=='MESH']
def grassfield(n,fx,ok,zf=lambda x,y:0,h=(.1,.28)):
    m=N('grass'); oi=m.n('ObjectInfo'); g=m.n('NewGeometry'); c=m.ramp(g.outputs['Random Per Island'],[(0,(.045,.085,.014)),(.6,(.10,.135,.025)),(1,(.26,.21,.07))]); m.l(c,m.b.inputs['Base Color']); setb(m,Roughness=.6); R=random.Random(4); obs=[]
    for k_ in range(3):
        v=[];f=[]
        for i in range(420):
            x,y=R.uniform(-.5,.5),R.uniform(-.5,.5); a=R.uniform(0,6.3); H=R.uniform(*h); w=R.uniform(.004,.009); b=R.uniform(.05,.6)*H; c_,s_=math.cos(a),math.sin(a); q=len(v)
            for j in range(4): t=j/3; W=w*(1-t*.95); v+=[(x+c_*b*t*t-s_*W,y+s_*b*t*t+c_*W,H*t*(1-.15*t)),(x+c_*b*t*t+s_*W,y+s_*b*t*t-c_*W,H*t*(1-.15*t))]
            for j in range(3): p=q+j*2; f.append((p,p+1,p+3,p+2))
        me=mesh('gr',v,f,False); me.materials.append(m.m); obs.append(me)
    k_=0
    while k_<n:
        x,y=fx()
        if ok(x,y): add('gr',R.choice(obs),(x,y,zf(x,y)),(0,0,R.uniform(0,6.3)),R.uniform(.8,1.35))
        k_+=1
NIGHT=SCN=='jnight'
if SCN in('jait','jnight'):
    LF,BK=trees(); PLA=concrete(); PAV=stone('pave',(.42,.31,.21),(.28,.20,.14),3.,(.45,.75),.15,1.1); LAWN=stone('lawn',(.07,.10,.02),(.03,.05,.012),2.,(.9,1.),.6); GLASS=N('gl'); setb(GLASS,Base_Color=(.03,.04,.05,1),Roughness=.08,Specular_IOR_Level=.8); LIT=varied('lit',(1,.44,.12),1.5 if NIGHT else .85,1.6); LITU=emit('litu',(1,.50,.17),1.1 if NIGHT else .8); proto={}
    for o in glb():
        o.data.materials.clear(); n=o.name
        if n.startswith('tree'): proto[n.split('.')[0]]=o.data; o.data.materials.append(LF if 'leaf' in n else BK); bpy.data.objects.remove(o); continue
        kind=n.split('_')[1]; o.data.materials.append({'white':PLA,'shade':PLA,'dark':GLASS.m,'lit':LIT if len(o.data.vertices)>400 else LITU}[kind])
        if kind in('white','shade') and len(o.data.polygons)<9000:
            b=o.modifiers.new('b','BEVEL'); b.width=.06; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=.7
    # tower stands at the origin; the pool runs toward the camera (-y)
    PX,PY0,PY1=11,-150,-62
    for a_ in((-300,-PX-1,-200,-44),(PX+1,300,-200,-44),(-PX-1,PX+1,PY1+1,-44),(-300,300,-44,400)): box('lw',a_[0],a_[1],a_[2],a_[3],-1.2,-.62 if a_[2]<-40 or a_[3]>300 else -.62,LAWN,0)
    for s_ in(-1,1): box('pv',*sorted((s_*(PX+.6),s_*(PX+9))),-200,-44,-.9,-.5,PAV,.03); box('kb',*sorted((s_*PX,s_*(PX+.7))),-150,PY1+.7,-1.4,-.32,PLA,.05)
    box('kb',-PX,PX,PY1,PY1+.7,-1.4,-.32,PLA,.05); box('pv',-PX-9,PX+9,PY1+.7,-44,-.9,-.5,PAV,.03); pool(-PX,PX,PY0,PY1,-.72,.045,.8)
    def ok(x,y): return abs(x)>PX+9.2 and math.hypot(x,y)>46
    grassfield(5200,lambda:(random.choice((-1,1))*(PX+9+abs(random.gauss(0,9))),random.uniform(-138,-60)),ok,lambda x,y:-.62,(.12,.34))
    R=random.Random(12)
    for i in range(150):
        far=i>60; x=random.choice((-1,1))*(R.uniform(27,60) if not far else R.uniform(20,210)); y=R.uniform(-105,10) if not far else R.uniform(60,190)
        if math.hypot(x,y)<47 or (not far and abs(x)<27+ (y+105)*.05): continue
        j=R.randrange(3); s_=R.uniform(.7,1.15)*(1 if not far else 1.3); rz=R.uniform(0,6.3)
        for q in('wood','leaf'): add('t',proto[f'tree{j}_{q}'],(x,y,-.7),(R90,0,rz) if False else (0,0,rz),(s_,s_,s_*R.uniform(.9,1.2)))
    g=R; hill=[];hf=[];nx=90
    for i in range(nx+1):
        for j in range(8): x=(i/nx-.5)*1500; y=330+j*45; hill.append((x,y,-2+34*ss(0,6,j)*(.35+noise.noise(Vector((x*.006,y*.004,3)))+.35*noise.noise(Vector((x*.02,y*.02,1))))+ (8 if j>4 else 0)))
    for i in range(nx):
        for j in range(7): a=i*8+j; hf.append((a,a+8,a+9,a+1))
    HM=N('hill'); setb(HM,Base_Color=(.05,.065,.035,1),Roughness=1.); add('hill',mesh('hill',hill,hf),mat=HM.m)
    for i in range(24):
        y=-141+i*3.35
        for s_ in(-1,1): lamp(s_*(PX+.35),y,-.32,3.4 if i<9 else 4.2,1.1)
    for x,y in((-4.6,-117.5),(2.4,-114),(-1.6,-108),(4.8,-104),(-5.4,-99),(1.2,-96),(6.6,-92),(-3.4,-88),(3,-84),(-6.5,-80),(0,-76),(5,-72),(-3,-68)):
        if not(os.environ.get('WEB') and y<-103): lamp(x,y,-.735,3.6,1.1)
    petals(700,lambda:random.uniform(-PX+.3,PX-.3),lambda:random.uniform(-138,-78),-.712,(2.6,4.2))
    # pole and staff; the white flag itself is a live layer
    if NIGHT:
        nightsky(); light('SUN',.75 if os.environ.get('WEB') else .4,(.50,.64,1.),(0,0,50),math.radians(1),to=(-30,40,0))
    else:
        T,bg,mx,sp=sky(3.0,118,.17,.7); q=mx.inputs[2]; q.default_value=(6.4,3.1,1.9,1); T.links.new(mx.outputs[0],bg.inputs[0])
        d=Vector((math.sin(math.radians(118)),math.cos(math.radians(118)),0)); sd=Vector((.93,-.30,.0)).normalized(); el=math.radians(6); v_=Vector((sd.x*math.cos(el),sd.y*math.cos(el),math.sin(el))); so=light('SUN',8.5,(1,.52,.24),(0,0,50),math.radians(.6)); so.rotation_euler=(-v_).to_track_quat('-Z','Y').to_euler()
        for n_ in T.nodes:
            if n_.bl_idname=='ShaderNodeTexSky': n_.sun_rotation=math.atan2(sd.x,sd.y)
    for z,e in((21,900),(40,520),(63,520)): light('POINT',e*(2.4 if NIGHT else 1),(1,.62,.30),(0,-(14 if z<30 else 9.5),z),1.2)
    if NIGHT:
        for a_ in range(8): t_=a_/8*6.283+.39; light('SPOT',12000,(1,.56,.24),(27*math.cos(t_),27*math.sin(t_),.4),.4,to=(7.5*math.cos(t_),7.5*math.sin(t_),50),spot_size=.5,spot_blend=.8)
    CZ=[float(q) for q in os.environ.get('CZ','0,0,0,0').split(',')]
    def pose(u):
        if os.environ.get('WEB'): # one unbroken path: the night walks up to the place where the morning begins
            e=ss(-.15,1.12,u); g=(1-u) if NIGHT else 0; e=e if not NIGHT else ss(-.15,1.12,0); return (Vector((mix(-3.2,1.8,e),mix(-124,-116,e)-4*g,mix(2.6,3.4,e)+.5*g+CZ[0])),Vector((0,0,mix(31,34,e)-2*g+CZ[1])),62) if tall else (Vector((mix(-5.,3.,e),mix(-142,-131,e)-4*g+CZ[2],mix(6.4,7.2,e)+.6*g+CZ[0])),Vector((0,0,mix(31.5,33.5,e)-2*g+CZ[1])),62)
        if NIGHT: q0=ss(-.15,1.12,0); d_=1-u; p_=(Vector((mix(-3.2,1.8,q0),mix(-122,-106,q0)-7*d_,mix(.5,2.6,q0)+1.2*d_)),Vector((0,0,mix(35,38,q0)-7*d_)),62) if tall else (Vector((mix(-5.,3.,q0),mix(-136,-119,q0)-7*d_,mix(.7,2.8,q0)+1.2*d_)),Vector((0,0,mix(36,39,q0)-7*d_)),62); return p_
        e=ss(-.15,1.12,u); return (Vector((mix(-3.2,1.8,e),mix(-122,-106,e),mix(.5,2.6,e))),Vector((0,0,mix(35,38,e))),62) if tall else (Vector((mix(-5.,3.,e),mix(-136,-119,e),mix(.7,2.8,e))),Vector((0,0,mix(36,39,e))),62)
    lens=(27,25)[not tall]; fstop=11; exposure=.55 if NIGHT else -.22
    FLAG=[0,0,82.0]
if SCN in('river','seven'):
    LF,BK=trees(); proto={}
    for o in glb():
        n=o.name
        if n.startswith('tree'): o.data.materials.clear(); proto[n.split('.')[0]]=o.data; o.data.materials.append(LF if 'leaf' in n else BK)
        bpy.data.objects.remove(o)
    MUD=stone('mud',(.36,.20,.105),(.22,.115,.06),3.2,(.85,.97),.5); EARTH=stone('earth',(.20,.125,.07),(.09,.06,.035),1.6,(.85,1.),.8); WD=stone('wood',(.13,.07,.035),(.06,.032,.018),14.,(.6,.85),.5); LIME=stone('lime',(.62,.55,.46),(.44,.36,.28),4.,(.8,.95),.4)
    ST=N('straw'); g=ST.n('NewGeometry'); ST.l(ST.ramp(g.outputs['Random Per Island'],[(0,(.10,.066,.028)),(.5,(.25,.17,.075)),(1,(.42,.31,.15))]),ST.b.inputs['Base Color']); setb(ST,Roughness=.85)
    def gz(x,y): # bank rising from the water
        d=y-6.4-.7*math.sin(x*.33)-.5*noise.noise(Vector((x*.5,1,0))); return max(-.8,d*.22) if d<0 else min(.52,d*.30)+.12*noise.noise(Vector((x*.7,y*.7,2)))+max(0,y-26)*.05
    n=130; xs=[(i/n-.5)*(.25+abs(i/n-.5)*1.5)*110 for i in range(n+1)]; ys=[4+(j/n)**1.7*70 for j in range(n+1)]; add('gd',mesh('gd',[(x,y,gz(x,y)) for y in ys for x in xs],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]),mat=EARTH)
    pool(-120,120,-16,90,0.,.05,3.2)
    def straw(W,Dp,rise,cnt,R):
        v=[];f=[]
        for k_ in range(cnt):
            sd=R.choice((-1,1)); t=R.random()**.8; L=R.uniform(.55,.95); x=R.uniform(-W/2,W/2); w=R.uniform(.004,.009); lay=R.uniform(0,.13)
            nx=R.uniform(-.07,.07); P=lambda q:Vector((x+nx*(q-t),sd*q*Dp,rise*(1-q)+lay+.05*math.sin(q*9+x*3)*.3)); q0=len(v); t1=min(1.09,t+L/2.6)
            for q,wd in((t,w),((t+t1)/2,w),(t1,w*.4)):
                p=P(q); v+=[(p.x-wd,p.y,p.z),(p.x+wd,p.y,p.z+.006)]
            f+=[(q0,q0+1,q0+3,q0+2),(q0+2,q0+3,q0+5,q0+4)]
        return mesh('straw',v,f,False)
    POT=lathe('pot',dense([(.0,0),(.13,.0),(.21,.08),(.25,.19),(.22,.30),(.13,.37),(.115,.41),(.155,.45),(.15,.465),(.10,.42),(0,.40)],4),48); POT.materials.append(CLAY.m)
    def hut(x,y,rz,s,lit,seed):
        R=random.Random(seed); e_=bpy.data.objects.new('hut',None); e_.location=(x,y,gz(x,y)-.05); e_.rotation_euler=(0,0,rz); e_.scale=(s,s,s); col.objects.link(e_); mark=set(bpy.data.objects); W,Dp,H=5.2,3.8,2.05
        front=[[(-W/2,0),(W/2,0),(W/2,H),(-W/2,H)],[(-1.0,.0),(-1.0,1.62),(-.9,1.70),(-.1,1.70),(0,1.62),(0,.0)],[(1.15,.95),(1.15,1.45),(1.7,1.45),(1.7,.95)]]; add('f',curve('f',front,.11,.035),(0,-Dp/2,0),(R90,0,0),mat=MUD); add('b',curve('f',[front[0]],.11,.03),(0,Dp/2,0),(R90,0,0),mat=MUD)
        for q in(-1,1): add('s',curve('s',[[(-Dp/2,0),(Dp/2,0),(Dp/2,H),(0,H+1.55),(-Dp/2,H)]],.11,.03),(q*W/2,0,0),(R90,0,R90),mat=MUD)
        box('pl',-W/2-.35,W/2+.35,-Dp/2-1.15,Dp/2+.2,-.5,.16,MUD,.06); box('band',-W/2-.02,W/2+.02,-Dp/2-.135,-Dp/2-.115,.16,.55,LIME,0)
        add('st',straw(W+1.5,Dp/2+1.3,1.95,9000,R),(0,0,H-.28),mat=ST.m); add('un',mesh('un',[(-W/2-.7,-Dp/2-1.25,H-.30),(W/2+.7,-Dp/2-1.25,H-.30),(W/2+.7,0,H+1.62),(-W/2-.7,0,H+1.62),(-W/2-.7,Dp/2+1.25,H-.30),(W/2+.7,Dp/2+1.25,H-.30)],[(0,1,2,3),(3,2,5,4)],False),mat=ST.m)
        for q in(-2.6,-1.2,.35,2.6): add('p',lathe('p',[(.055,0),(.05,2.0)],10),(q,-Dp/2-1.0,.1),(R.uniform(-.02,.02),R.uniform(-.02,.02),0),mat=WD)
        for a_ in((-1.09,-1.0,.16,1.78),(0,.09,.16,1.78)): box('dj',a_[0],a_[1],-Dp/2-.16,-Dp/2+.12,a_[2],a_[3],WD,.01)
        box('dl',-1.14,.14,-Dp/2-.17,-Dp/2+.12,1.70,1.82,WD,.01); 
        for q in(1.29,1.42,1.56): box('wb',q-.015,q+.015,-Dp/2-.02,-Dp/2+.02,.95,1.45,WD,0)
        add('sh',mesh('sh',[(-1.9,1.62,1.25),(.3,1.62,1.25),(.3,1.36,1.25),(-1.9,1.36,1.25),(-1.9,1.62,1.20),(.3,1.62,1.20),(.3,1.36,1.20),(-1.9,1.36,1.20)],[(0,1,2,3),(4,7,6,5),(3,2,6,7)],False),mat=WD)
        for k_ in range(5): add('sp',POT,(-1.7+k_*.42,1.48,1.25),(0,0,k_),R.uniform(.32,.5))
        add('bp',POT,(-.95,.9,.16),(0,0,1),1.3); add('bp',POT,(-.55,1.2,.16),(0,0,2),1.0); box('cot',-.35,1.3,.55,1.35,.42,.50,WD,.01); [box('cl',a,a+.07,b,b+.07,.16,.42,WD,0) for a in(-.35,1.22) for b in(.55,1.28)]; add('mat',mesh('mt',[(-.3,.6,.505),(1.25,.6,.505),(1.25,1.3,.505),(-.3,1.3,.505)],[(0,1,2,3)]),mat=LIME)
        if lit: light('POINT',26*lit,(1,.45,.14),(-1.25,.35,.62),.04); light('POINT',9*lit,(1,.47,.15),(.9,-Dp/2-.55,1.65),.05); add('hl',lathe('hl',[(0,0),(.05,.02),(.07,.09),(.045,.16),(0,.18)],10),(.9,-Dp/2-.55,1.62),mat=emit('hl',(1,.45,.1),7))
        for k_ in range(3): add('pt',POT,(1.9-k_*.52,-Dp/2-.62+R.uniform(-.1,.1),.16),(0,0,R.uniform(0,6)),R.uniform(.75,1.1))
        bpy.context.view_layer.update()
        for o in set(bpy.data.objects)-mark: o.parent=e_
    hut(3.1,13.2,-.30,1.,1.,3); hut(-5.2,16.5,.32,.95,.55,7); hut(9.6,17.,-.55,.95,.4,9); hut(-1.2,21.5,.05,.9,.3,12)
    R=random.Random(21); used=[(3.1,13.2),(-5.2,16.5),(9.6,17.),(-1.2,21.5)]
    for k_ in range(60):
        x,y=R.uniform(-42,42),R.uniform(12,60)
        if any(math.hypot(x-a,y-b)<5.6 for a,b in used) or (y<24 and abs(x)<11): continue
        used.append((x,y)); j=R.randrange(3); rz=R.uniform(0,6.3); s_=R.uniform(.55,.95)
        for q in('wood','leaf'): add('t',proto[f'tree{j}_{q}'],(x,y,gz(x,y)-.1),(0,0,rz),s_)
    grassfield(2300,lambda:(random.gauss(0,11),5.9+abs(random.gauss(0,2.6))),lambda x,y:gz(x,y)>-.10 and noise.noise(Vector((x*.55,y*.8,4)))+.45*noise.noise(Vector((x*1.9,y*1.9,1)))>.02 and not any(math.hypot(x-a,y-b)<3.6 for a,b in used[:4]),lambda x,y:gz(x,y)-.02,(.10,.46))
    grassfield(150,lambda:(random.gauss(0,8),6.3+random.gauss(0,.35)),lambda x,y:noise.noise(Vector((x*.8,9,2)))>.12,lambda x,y:max(-.1,gz(x,y)),(.5,1.05))
    ROCK=stone('rock',(.16,.14,.12),(.07,.06,.05),5.,(.5,.9),.6)
    for i in range(34):
        x=random.gauss(0,8); y=6.35+random.gauss(0,.35); R3=random.Random(i); v=[];f=[]
        for a in range(8):
            for b in range(12): t=a/7*math.pi; p=b/12*6.283; d=Vector((math.sin(t)*math.cos(p),math.sin(t)*math.sin(p),math.cos(t)*.6)); v.append(d*(.8+.35*noise.noise(d*1.4+Vector((i,0,0)))))
        for a in range(7):
            for b in range(12): f.append((a*12+b,(a+1)*12+b,(a+1)*12+(b+1)%12,a*12+(b+1)%12))
        add('rk',mesh('rk',v,f),(x,y,gz(x,y)+.01),(0,0,R3.uniform(0,6)),R3.uniform(.05,.21),ROCK)
    nightsky(); light('SUN',.42,(.50,.65,1.),(0,0,50),math.radians(.8),to=(26,30,2)); light('AREA',5,(1,.5,.2),(3,8.6,2.6),3.,to=(3,13,1))
if SCN=='river':
    lamp(0,0,-.012,2.3,.42); P_=[(.55,2.0),(-.25,3.4),(.75,4.7),(1.6,5.7)]
    for x,y in P_: lamp(x,y,-.012,2.1,.46)
    for x,y in((2.2,8.4),(2.9,9.3),(1.2,9.0)): lamp(x,y,gz(x,y)+.01,1.7,.6)
    petals(46,lambda:random.gauss(0,.55),lambda:random.uniform(-.45,1.6),.004,(1.2,1.9))
    def pose(u):
        e=ss(-.05,1.05,u); return Vector((mix(.10,.5,e),mix(-1.55 if tall else -1.5,1.9 if tall else 2.6,e),mix(.52,1.5,e))),Vector((mix(.0,2.2,ss(.15,1,u)),mix(.0,13,ss(0,.9,u)),mix(.30 if tall else .20,2.0,ss(0,.9,u)))),mix(1.62,8.,ss(.1,.8,u))
    lens=(36,32)[not tall]; fstop=2.; exposure=1.5
if SCN=='seven':
    for i in range(7):
        x,y=(.52*math.sin(i*1.12+.35),-.75+i*.56) if tall else ((i-3)*.62,.35+.75*math.cos((i-3)*.42)); lamp(x,y,-.012,2.1,.52,grp=f'g{i}g'); 
    CX=[(random.gauss(0,.9),random.uniform(-2.2,3.4)) for _ in range(9)]
    for cx_,cy_ in CX: petals(random.randint(7,22),lambda:random.gauss(cx_,.22),lambda:random.gauss(cy_,.3),.004,(1.2,1.9))
    for i in range(16): add('fm',(POM+POMY)[random.randrange(12)],(random.gauss(0,.95),random.uniform(-2.3,3.2),.006),(random.uniform(-.3,.3),random.uniform(-.3,.3),random.uniform(0,6)),random.uniform(1.5,2.0)); json.dump([[f_[0],f_[1],f_[2]] for f_ in FLP],open(f'{OUT}/lamps.json','w'))
    def pose(u): 
        a=mix(-.05,.05,u); return (Vector((a*4,-3.6,1.95)),Vector((0,1.35,.12)),3.9) if tall else (Vector((a*5,-3.5,1.35)),Vector((0,1.2,.42)),4.3)
    lens=(33,30)[not tall]; fstop=2.8; exposure=1.5
if SCN=='mahal':
    LF,BK=trees(); PINK=stone('pink',(.62,.27,.155),(.46,.17,.09),2.2,(.6,.85),.18); CREAM=stone('cream',(.80,.68,.52),(.66,.53,.38),2.5,(.55,.8),.1); PAV=stone('pave',(.45,.33,.24),(.30,.21,.15),3.,(.35,.7),.15,.9); GLOW=emit('glow',(1,.31,.05),.5); WALLS=[stone(f'wl{i}',c,tuple(q*.7 for q in c),1.8,(.7,.9),.1) for i,c in enumerate(((.55,.36,.20),(.50,.22,.12),(.42,.40,.30)))]; CUR=cloth('cur',(.55,.05,.06),(.80,.42,.10),.45); BIG=cloth('big',(.42,.03,.05),(.50,.04,.06),.35); DOOR=stone('door',(.17,.075,.035),(.09,.04,.02),9.,(.4,.6),.3); proto={}
    for o in glb():
        n=o.name
        if n.startswith('tree'): o.data.materials.clear(); proto[n.split('.')[0]]=o.data; o.data.materials.append(LF if 'leaf' in n else BK)
        bpy.data.objects.remove(o)
    def pan(w,h,ow,hs,ha,ext): return panel(w,h,ow,hs,ha,ext)
    DOME=lathe('dome',dense([(1.0,0),(1.03,.05),(1.0,.1),(1.05,.22),(1.04,.42),(.93,.68),(.72,.9),(.46,1.05),(.22,1.15),(.1,1.22),(.13,1.27),(.07,1.32),(.1,1.40),(.04,1.47),(.02,1.62),(0,1.70)],7),*((216,24,.03) if os.environ.get('WEB') else (128,16,.05)),(.12,1.05)); EAVE=lathe('eave',[(.7,.16),(1.0,.14),(1.42,-.06),(1.44,-.10),(1.0,.06),(.7,.08)],64); CP=lathe('cp',dense([(.12,0),(.12,.06),(.075,.1),(.065,.6),(.075,1.12),(.13,1.2),(.13,1.26)],3),20)
    SA=pan(.62,1.35,.46,.86,.24,.035); 
    def chhatri(x,y,z,s,n=8,mat=PINK,lit=True):
        add('base',lathe('cb',[(0,0),(1.12,0),(1.12,.1),(1.02,.14),(1.02,.2),(0,.2)],n if n>4 else 4),(x,y,z),(0,0,math.pi/n),s,CREAM); 
        for i in range(n):
            a=2*math.pi*(i+.5)/n; add('cp',CP,(x+.86*s*math.cos(a),y+.86*s*math.sin(a),z+.2*s),(0,0,0),s,mat); a2=2*math.pi*(i+1)/n; w=2*.86*math.sin(math.pi/n); add('sa',SA,(x+.80*s*math.cos(a2),y+.80*s*math.sin(a2),z+.2*s),(R90,0,a2+R90),(s*w/.62,s*.93,s),mat)
        add('ev',EAVE,(x,y,z+1.52*s),(0,0,0),s,CREAM); add('dm',DOME,(x,y,z+1.62*s),(0,0,0),s*.93,CREAM)
        if lit: light('POINT',22*s*s,(1,.55,.22),(x,y,z+1.1*s),.12)
    def cornice(x0,x1,y,z,h=.3,d=.35,e=0):
        for k_,(dd,a_,b_) in enumerate(((.12,0,.3),(.26,.3,.62),(.42,.62,1.))): box('c',x0-dd*d*2*e,x1+dd*d*2*e,y-dd*d*2.6,y+.3,z+h*a_,z+h*b_,CREAM if k_!=1 else PINK,.015)
    G1=pan(4.,5.2,2.7,2.75,1.35,.3); W1=pan(2.,2.7,1.02,1.25,.5,.16); GT1=trim(2.7,2.75,1.35,.16,.03); GT2=trim(2.7,2.75,1.35,.26,.014); WT=trim(1.02,1.25,.5,.09,.016)
    JAL=[]
    def lattice(w,h,n):
        v=[];f=[]
        for k_ in range(-n,n*2+1):
            for sg in(-1,1):
                c_=k_*w/n; a_=Vector((c_,0)); b_=Vector((c_+sg*h,h)); 
                t0,t1=0,1
                for (p,q) in((a_.x,b_.x),):
                    dd=q-p
                    lo,hi=sorted(((0-p)/dd,(w-p)/dd)); t0,t1=max(t0,lo),min(t1,hi)
                if t1-t0<.02: continue
                A_,B_=a_.lerp(b_,t0),a_.lerp(b_,t1); nn=(B_-A_).normalized(); pr=Vector((-nn.y,nn.x))*.011; q0=len(v)
                for y in(-.012,.012):
                    for P_ in(A_-pr,A_+pr,B_+pr,B_-pr): v.append((P_.x-w/2,y,P_.y))
                f+=[(q0,q0+1,q0+2,q0+3),(q0+4,q0+7,q0+6,q0+5),(q0,q0+3,q0+7,q0+4),(q0+1,q0+5,q0+6,q0+2)]
        return mesh('lat',v,f,False)
    LAT=lattice(1.02,1.75,7)
    def bay(cx,y,z0,floors,w=4.):
        add('g',G1,(cx,y,z0),(R90,0,0),mat=PINK); add('t',GT1,(cx,y-.31,z0),(R90,0,0),mat=CREAM); add('t',GT2,(cx,y-.305,z0),(R90,0,0),mat=CREAM)
        box('in',cx-w/2,cx+w/2,y+2.6,y+2.8,z0,z0+5.2,CREAM,0); add('dg',panel(3.98,5.19,1.5,2.0,.72,.05),(cx,y+2.5,z0),(R90,0,0),mat=PINK); add('dt',trim(1.5,2.0,.72,.12,.028),(cx,y+2.43,z0),(R90,0,0),mat=CREAM); box('dl',cx-1.6,cx+1.6,y+5.2,y+5.3,z0,z0+3.2,WALLS[abs(int(cx))%3],0); box('dfl',cx-1.6,cx+1.6,y+2.5,y+5.3,z0-.02,z0+.01,CREAM,0); light('POINT',62,(1,.50,.18),(cx+.35,y+4.1,z0+1.9),.08); [add('bc',drape(1.35,3.6,.62,q,6),(cx+q*.68,y-.12,z0+.02),mat=BIG) for q in(-1,1) if abs(cx)<6.5]; [box('dp',*sorted((cx+q*.78,cx+q*.36)),y+2.40,y+2.46,z0,z0+2.0,DOOR,.012) for q in(-1,1)]; light('POINT',52,(1,.52,.19),(cx,y+1.2,z0+3.3),.12); add('lan',lathe('ln',[(0,0),(.1,.03),(.15,.16),(.12,.3),(.05,.36),(.03,.42),(0,.43)],8),(cx,y+1.2,z0+3.5),mat=GLOW); add('lc',curve('c',[[(0,0,0),(0,0,1.0)]],0,.008,2,None,False),(cx,y+1.2,z0+3.9),mat=BRASS)
        for q in(-1,1): add('rs',ROS,(cx+q*1.55,y-.31,z0+4.45),(R90,0,0),2.6,CREAM); add('co',COL,(cx+q*w/2,y-.42,z0),(0,0,0),(1.05,1.05,1.9),CREAM)
        for fl in range(floors):
            z=z0+5.55+fl*3.15
            for q in(-1,1):
                x=cx+q*1.; add('w',W1,(x,y,z),(R90,0,0),mat=PINK); add('t',WT,(x,y-.17,z),(R90,0,0),mat=CREAM); add('lat',LAT,(x,y+.05,z),mat=CREAM); 
                rw=random.Random(int(x*7+z*13)); on=rw.random()>.24; box('rb',x-.95,x+.95,y+1.35,y+1.45,z,z+2.7,WALLS[rw.randrange(3)],0); box('rf',x-.95,x+.95,y+.16,y+1.45,z+2.62,z+2.7,CREAM,0)
                if on: light('POINT',rw.uniform(7,20),(1,rw.uniform(.42,.58),rw.uniform(.12,.24)),(x+rw.uniform(-.45,.45),y+.85,z+rw.uniform(1.1,1.9)),.05)
                if rw.random()>.35: add('cu',drape(.62,1.7,rw.uniform(.35,.7),1,5),(x+.21,y+.28,z),mat=CUR); add('cu',drape(.62,1.7,rw.uniform(.35,.7),-1,5),(x-.21,y+.28,z),mat=CUR)

                # little balcony and hood
                box('b',x-.72,x+.72,y-.62,y-.1,z-.12,z,CREAM,.02); box('b',x-.72,x+.72,y-.62,y-.56,z,z+.42,PINK,.012); box('h',x-.8,x+.8,y-.72,y-.1,z+2.02,z+2.10,CREAM,.02)
                for r_ in(-.62,.62): add('cp',CP,(x+r_,y-.58,z+.4),s=(.55,.55,1.28),mat=CREAM)
                add('dm',DOME,(x,y-.36,z+2.08),(0,0,0),(.62,.36,.40),CREAM)
    Y=0
    for a_,b_,y_ in((-14,-6.02,0),(6.02,14,0),(-6,6,-1.2)):
        cornice(a_,b_,y_-.3,5.8,e=1)
        for f_ in range(2 if y_ else 1): cornice(a_,b_,y_-.12,.6+5.55+f_*3.15+2.7,.42,.4,1)
    for i,fl in((-3,1),(-2,1),(-1,2),(0,2),(1,2),(2,1),(3,1)): bay(i*4.,Y if abs(i)>1 else Y-1.2,0.6,fl)
    for q in(-1,1): box('sd',*sorted((q*6.,q*6.2)),-1.4,1,.6,12.4,PINK,.02); box('sd',*sorted((q*14.,q*14.2)),-.3,6,.6,9.4,PINK,.02)
    box('core',-6,6,-.4,6,12.35,12.5,PINK,.02); box('core',-14,14,.8,6,9.1,9.3,PINK,.02); box('bk',-14,14,3.4,3.7,.6,9.2,PINK,0); box('bk',-6,6,2.4,2.7,.6,12.4,PINK,0)
    for a_,b_,y_,zs in((-5.9,5.9,-1.2,(5.42,9.0)),(-13.9,-6.3,0,(5.42,)),(6.3,13.9,0,(5.42,))):
        n=int((b_-a_)/.42)
        for z_ in zs:
            for i in range(n): add('fr',ROS,(a_+(i+.5)*(b_-a_)/n,y_-.325 if z_<6 else y_-.175,z_ if z_<6 else z_-.18),(R90,0,0),1.55,CREAM)
    chhatri(0,.9,12.5,2.05,8,PINK); 
    for q in(-1,1): chhatri(q*4.6,.2,12.5,1.15,8,PINK); chhatri(q*8,1.4,9.3,1.0,8,PINK); chhatri(q*12.7,1.2,9.3,1.35,8,PINK)
    for x0,x1,y,z in((-6,6,-1.55,12.65),(-14,-6.2,-.35,9.45),(6.2,14,-.35,9.45)):
        n=int((x1-x0)/.42)
        for i in range(n): add('mer',pan(.4,.62,.12,.26,.08,.05),(x0+.21+i*(x1-x0)/n,y,z),(R90,0,0),mat=PINK)
    box('pl',-15.5,15.5,-3.2,8,0,.6,CREAM,.03)
    for i in range(4): box('st',-3.2-i*.05,3.2+i*.05,-3.2-(i+1)*.36,-3.2-i*.36,0,.6-(i+1)*.13,CREAM,.015)
    PX,P0,P1=3.4,-34,-7.4
    for a_ in((-40,-PX-.34,-60,-3),(PX+.34,40,-60,-3),(-PX-.34,PX+.34,P1+.34,-3),(-40,40,-3,60)): box('pv',*a_,-.5,0,PAV,0)
    for s_ in(-1,1): box('kb',*sorted((s_*PX,s_*(PX+.34))),P0,P1+.34,-.62,.10,CREAM,.03)
    box('kb',-PX,PX,P1,P1+.34,-.62,.10,CREAM,.03); pool(-PX,PX,P0,P1,-.10,.04,1.8)
    for i in range(17):
        for s_ in(-1,1): lamp(s_*(PX+.17),-32.6+i*1.5,.10,1.6,1.5)
    for x,y in((-1.2,-29.5),(1.,-27.6),(-.3,-25),(1.9,-23),(-2.1,-21.4),(.7,-18.6),(-1.2,-15.9),(2.,-13.2),(-.5,-11)): lamp(x,y,-.112,1.7,1.4)
    for i in range(4):
        for s_ in(-1,1): lamp(s_*(2.9-i*0),-3.38-i*.36,.6-(i+1)*.13,1.6,1.4)
    petals(520,lambda:random.uniform(-PX+.1,PX-.1),lambda:random.uniform(-32,-16),-.095,(1.3,2.2)); petals(700,lambda:random.choice((-1,1))*(PX+.4+abs(random.gauss(0,.9))),lambda:random.uniform(-32,-9),.004,(1.2,2.))
    for i in range(3):
        x=(i-1)*4.; garland(catenary((x-1.45,-1.62,4.75),(x+1.45,-1.62,4.75),.5,54),2.5); tassel((x,-1.64,4.22),2.6,3)
        for q in(-1.5,1.5): garland([Vector((x+q*.967,-1.62,4.75-k_*.085)) for k_ in range(19+int(abs(q*x))%4)],2.5)
    R=random.Random(5)
    for x,y,s_ in((-19,-4,.75),(19.5,-3,.8),(-17.5,-13,.55),(18,-14,.58),(-24,2,1.),(25,3,1.),(-12,14,1.),(-4,16,.95),(6,15,1.),(13,14,1.05),(-20,12,1.1),(21,13,1.1)):
        j=R.randrange(3); rz=R.uniform(0,6.3)
        for q in('wood','leaf'): add('t',proto[f'tree{j}_{q}'],(x,y,0),(0,0,rz),s_)
    for i in range(46):
        x=(i-22.5)*3.6+R.uniform(-1.4,1.4); y=R.uniform(20,40)+abs(x)*.05; j=R.randrange(3); rz=R.uniform(0,6.3); s_=R.uniform(.8,1.2)
        for q in('wood','leaf'): add('t',proto[f'tree{j}_{q}'],(x,y,-.3),(0,0,rz),s_)
    for q in(-1,1):
        box('wall',*sorted((q*15.6,q*60)),3.,3.5,0,2.6,PINK,.02); box('wt',*sorted((q*15.6,q*60)),2.9,3.6,2.6,2.8,CREAM,.02)
        for x,y in((18.5,-6),(18,-15.5),(24,-1)): light('POINT',420,(1,.55,.24),(q*x-q*2.2,y-1.6,1.),.25)
        for k_ in range(6): light('SPOT',240,(1,.55,.24),(q*(18+k_*5),1.4,.1),.15,to=(q*(18+k_*5),3.,3),spot_size=1.5,spot_blend=.9)
    MS=2.2; T,bg,mx,sp=sky(-1.2,0,MS,.5); mx.inputs[2].default_value=(.10,.05,.06,1); T.links.new(mx.outputs[0],bg.inputs[0])
    for n_ in T.nodes:
        if n_.bl_idname=='ShaderNodeTexSky': n_.sun_elevation=math.radians(-3.2); n_.sun_rotation=math.radians(24)
    light('AREA',1100,(1,.56,.30),(-16,-30,3),7,to=(0,0,6)); light('AREA',500,(.40,.54,1.),(22,-26,20),10,to=(0,0,6))
    for q in(-1,1): 
        for x in(2,6.6,10,13.6): light('SPOT',420,(1,.55,.24),(q*x,-3.6,.2),.15,to=(q*x,-.2,9),spot_size=1.3,spot_blend=.9)
    def pose(u):
        e=ss(-.15,1.12,u); return (Vector((mix(.9,-.5,e),mix(-33.6,-27.5,e),mix(.62,1.9,e))),Vector((0,0,mix(6.2,7.6,e))),26) if tall else (Vector((mix(2.2,-1.4,e),mix(-33.4,-29,e),mix(.7,2.1,e))),Vector((0,0,mix(6.6,7.5,e))),26)
    lens=(30,27)[not tall]; fstop=8; exposure=.38
if SCN=='card':
    TB=marble('tb',(.03,.085,.065),(.36,.44,.38),2.2,(.05,.16)); box('tb',-3,3,-2.2,4,-.1,0,TB,.01)
    W,H=.70,1.0; m=N('paper'); 
    ca,fo,hg=[tex(m,f'{A}/../{os.environ.get("CARD","card")}/{n}.png',n!='colour') for n in('colour','foil','height')]; fi=m.n('TexNoise',Scale=420.,Detail=6.,Roughness=.8); tc=m.n('TexCoord'); m.l(tc.outputs['Object'],fi.inputs['Vector']); m.l(ca.outputs['Color'],m.b.inputs['Base Color']); setb(m,Roughness=.82,Sheen_Weight=.15); b1=m.n('Bump',Strength=.45,Distance=.0009); m.l(fi.outputs['Fac'],b1.inputs['Height']); b2=m.n('Bump',Strength=.9,Distance=.0022); m.l(hg.outputs['Color'],b2.inputs['Height']); m.l(b1.outputs[0],b2.inputs['Normal']); m.l(b2.outputs[0],m.b.inputs['Normal'])
    G=m.n('BsdfPrincipled'); G.inputs['Base Color'].default_value=(.95,.60,.22,1); G.inputs['Metallic'].default_value=1; fr=m.n('TexNoise',Scale=60.,Detail=5.); m.l(tc.outputs['Object'],fr.inputs['Vector']); mr=m.n('MapRange'); m.l(fr.outputs['Fac'],mr.inputs[0]); mr.inputs[3].default_value=.16; mr.inputs[4].default_value=.34; m.l(mr.outputs[0],G.inputs['Roughness']); m.l(b2.outputs[0],G.inputs['Normal']); mx=m.n('MixShader'); m.l(fo.outputs['Color'],mx.inputs[0]); m.l(m.b.outputs[0],mx.inputs[1]); m.l(G.outputs[0],mx.inputs[2]); m.l(mx.outputs[0],m.out.inputs[0])
    n=24; me=mesh('card',[((i/n-.5)*W,(j/n)*H,.0) for j in range(n+1) for i in range(n+1)],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]); ul=me.uv_layers.new(name='uv')
    for l in me.loops: c=me.vertices[l.vertex_index].co; ul.data[l.index].uv=(c.x/W+.5,c.y/H)
    tilt=math.radians(74); o=add('card',me,(0,0,.012),(tilt,0,0),mat=m.m); ed=N('edge'); setb(ed,Base_Color=(1,.66,.28,1),Metallic=1.,Roughness=.25); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.012; so.offset=-1; me.materials.append(ed.m); so.material_offset_rim=1
    # small brass easel behind, urli and lamps around
    for q in(-1,1): add('e',curve('e',[[(q*.2,.30,.0),(q*.2,.30,.004),(q*.2,.17,.55)]],0,.009,4,None,False),mat=BRASS); add('e',curve('e',[[(q*.2,.30,.009),(q*.2,-.05,.009),(q*.2,-.05,.05)]],0,.008,4,None,False),mat=BRASS)
    for x,y,s_ in((-.52,-.10,1.),(.54,-.06,1.05),(-.70,.18,1.1),(.74,.22,1.15),(-.40,-.40,.9),(.47,-.36,.95)): lamp(x,y,0,s_,.62,False)
    petals(240,lambda:random.gauss(0,.55),lambda:random.uniform(-.75,.6),.003,(.85,1.25))
    for i in range(34):
        q=random.choice((-1,1)); add('m',MG[i%4],(q*random.uniform(.34,.95),random.uniform(-.3,.5),.004),(random.uniform(-.3,.3),random.uniform(-.3,.3),random.uniform(0,6)),random.uniform(1.0,1.5))
    # the mahal hall behind, far out of focus
    for q in(-1,1):
        for i in range(3): add('arc',ARC,(q*2.4,2.2+i*3.2,-1.2),(R90,0,R90),mat=WHITE); add('co',COL,(q*2.0,.7+i*3.2,-1.2),mat=WHITE)
    add('end',panel(6.6,5.4,3.2,2.3,1.3,.2),(0,9.5,-1.2),(R90,0,0),mat=WHITE); box('b',-4,4,10,10.1,-1.2,5,PANEL,0); box('fl',-6,6,-1,12,-1.3,-1.2,FLOOR,0)
    BK2=emit('bk2',(1,.45,.12),9)
    for i in range(30): q=random.choice((-1,1)); x,y,z=q*random.uniform(.7,1.8),random.uniform(2.6,9),random.uniform(-1.1,-.9) if i%3 else random.uniform(.4,1.9); add('bk',FL,(x,y,z),s=1.5,mat=BK2); light('POINT',2.6,(1,.5,.18),(x,y,z+.1),.03)
    world((.5,.42,.36),.16); light('AREA',14,(1,.86,.68),(-1.3,-1.1,2.1),.55,to=(0,.1,.5)); light('AREA',7,(1,.70,.42),(1.5,-.7,1.3),.5,to=(0,.1,.5)); light('AREA',4,(.7,.8,1.),(.2,-2.,2.2),1.,to=(0,.1,.5)); ko=light('AREA',9,(1,.8,.55),(0,-1.0,1.9),.35,to=(0,.13,.55))
    def pose(u):
        e=ss(-.12,1.1,u); d=mix(2.75,2.18,e) if tall else mix(2.6,2.42,e); a=mix(.20,-.13,ss(-.1,1.1,u)); return Vector((math.sin(a)*d,.13-math.cos(a)*d,mix(.95,.80,e))),Vector((0,.12,mix(.50,.52,e))),d-.02
    lens=(48,46)[not tall]; fstop=.75; exposure=.1
# ---- camera, render, save --------------------------------------------------
cd=bpy.data.cameras.new('c'); cam=add('c',cd); sc.camera=cam; cd.sensor_fit='VERTICAL' if tall else 'HORIZONTAL'; cd.sensor_width=36; cd.sensor_height=36 if tall else 20.25; cd.lens=lens; cd.dof.use_dof=True; cd.dof.aperture_fstop=fstop; cd.dof.aperture_blades=9; cd.clip_end=3000; cd.clip_start=.02
def place(u): p,t,f=pose(u); cam.location=p; cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); cd.dof.focus_distance=f
sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'; c.max_bounces=8; c.diffuse_bounces=4; c.glossy_bounces=4; c.transparent_max_bounces=24; c.transmission_bounces=2; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=5; c.use_light_tree=True; c.blur_glossy=.5
r=sc.render; r.resolution_x,r.resolution_y=(1080,1920) if tall else (1920,1080); r.resolution_percentage=RES; r.use_persistent_data=True; r.threads_mode='FIXED'; r.threads=int(os.environ.get('TH','4')); vl.use_pass_z=True
WEB=bool(os.environ.get('WEB')); r.film_transparent=WEB # for the website the sky is left out and laid in behind, so outlines stay whole when the view moves
sc.view_settings.view_transform=vt
try: sc.view_settings.look=look
except Exception as x: print('look',x)
sc.view_settings.exposure=exposure+float(os.environ.get('EXP','0'))
W_,H_=r.resolution_x*RES//100,r.resolution_y*RES//100
def cammat(): bpy.context.view_layer.update(); return np.array(cam.matrix_world.inverted()),cd.lens/(36.)*(H_ if tall else W_)
test=KEYS.startswith('test:'); KL=[float(x) for x in KEYS[5:].split(',')] if test else [int(x) for x in KEYS.split(',')] if KEYS!='sky' else []
if KEYS=='sky': # the bare sky as a map of directions (70 degrees to each side, -6 to 78 up), laid behind the website's scenes
    for o in bpy.data.objects:
        if o.type!='CAMERA': o.hide_render=True
    place(0); cam.rotation_euler=(R90,0,0); cd.type='PANO'; cd.panorama_type='EQUIRECTANGULAR'; cd.longitude_min,cd.longitude_max,cd.latitude_min,cd.latitude_max=[math.radians(q) for q in(-70,70,-6,78)]; cd.dof.use_dof=False
    r.film_transparent=False; r.resolution_x,r.resolution_y,r.resolution_percentage=2800,1680,100; c.samples=16; ims=r.image_settings; ims.file_format='PNG'; ims.color_mode='RGB'; ims.color_depth='16'; r.filepath=f'{OUT}/sky_{SCN}.png'; bpy.ops.render.render(write_still=True); print('KEY sky',SCN,flush=True); sys.exit()
import OpenEXR
if os.environ.get('MASK'): # exact map of petals, flowers and lamps, so they are never mistaken for open water
    vl.use_pass_object_index=True; c.samples=6; c.use_adaptive_sampling=False; c.use_denoising=False; c.max_bounces=0; c.transparent_max_bounces=8
    for o in bpy.data.objects: o.pass_index=1 if o.name.split('.')[0] in('p','m','fm','d','o','w') else 0
    for k_ in KL:
        nm=f'{OUT}/{k_:04d}'; place(k_/NF); ims=r.image_settings; ims.media_type='MULTI_LAYER_IMAGE'; ims.file_format='OPEN_EXR_MULTILAYER'; r.filepath=nm+'_i.exr'; bpy.ops.render.render(write_still=True); fe=OpenEXR.File(nm+'_i.exr',separate_channels=True); ch={f'{q.name()}.{n}':c_ for q in fe.parts for n,c_ in q.channels.items()}; n_=next(q for q in ch if 'Index' in q); i_=np.array(ch[n_].pixels,np.float32)>.01; np.savez_compressed(nm+'_i.npz',i=i_); os.remove(nm+'_i.exr'); print('MASK',nm,round(float(i_.mean()),4),flush=True)
    sys.exit()
if os.environ.get('PLATE'): bpy.data.objects['card'].visible_camera=False # the same scene with the card hidden from the lens; its shadow and reflection stay
for k_ in KL:
    u=k_ if test else k_/NF; nm=f'{OUT}/{SCN}_{VW}_t{k_:.2f}' if test else f'{OUT}/{k_:04d}'
    if not test and os.path.exists(nm+'.npz') and os.path.exists(nm+'.png'): continue
    t0=time.time(); place(u); ims=r.image_settings; 
    try: ims.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    ims.file_format='OPEN_EXR_MULTILAYER'; ims.color_depth='16'; r.filepath=nm+'.exr'; bpy.ops.render.render(write_still=True)
    try: ims.media_type='IMAGE'
    except Exception: pass
    ims.file_format='PNG'; ims.color_mode='RGBA' if WEB else 'RGB'; ims.color_depth='16'; bpy.data.images['Render Result'].save_render(nm+'.png')
    M,F=cammat(); fe=OpenEXR.File(nm+'.exr',separate_channels=True); ch={(n if '.' in n and len(n.split('.'))>2 else f'{q.name()}.{n}'):c for q in fe.parts for n,c in q.channels.items()}; g=lambda s_:next((np.array(ch[q].pixels,np.float32) for q in ch if q.endswith(s_)),None)
    if test: print(sorted(ch)[:20],flush=True)
    lum=lambda p:sum(w*g(f'{p}.{q}') for w,q in((.25,'R'),(.65,'G'),(.1,'B')))
    lampn=next((q[:-2] for q in ch if LG in q and q.endswith('.R')),None); C_=lum('Combined'); Lr=(lum(lampn)/np.maximum(C_,1e-4)).clip(0,1) if lampn else np.zeros_like(C_); G7=[(lum(next(q[:-2] for q in ch if f'g{i}g' in q and q.endswith('.R')))/np.maximum(C_,1e-4)).clip(0,1).astype(np.float16) for i in range(7)] if SCN=='seven' else []; z=next(np.array(ch[q].pixels,np.float32) for q in ch if re.search(r'Depth\.',q))
    np.savez_compressed(nm+'.npz',z=z.astype(np.float32),l=Lr.astype(np.float16),M=M,F=F,g=np.array(G7)); os.remove(nm+'.exr'); json.dump(FLP,open(f'{OUT}/flames_{SCN}.json','w')); print('KEY',nm,round(time.time()-t0,1),'s',flush=True)
