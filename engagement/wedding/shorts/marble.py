"""Marble water court at golden hour: everything here is modelled, shaded and lit by code (Blender/Cycles).
python marble.py <fontdir> <outdir> <v|h> still:<t,t> | anim:<first>:<last>:<step>   env: RES (percent) SPP"""
import bpy,sys,os,math,random
from mathutils import Vector,noise
FD,OUT,VW,JOB=sys.argv[1:5]; os.makedirs(OUT,exist_ok=True); RES=int(os.environ.get('RES','50')); SPP=int(os.environ.get('SPP','48')); FPS=24; DUR=13; random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def add(n,d,loc=(0,0,0),rot=(0,0,0),s=1,mat=None):
    o=bpy.data.objects.new(n,d); o.location=loc; o.rotation_euler=rot; o.scale=(s,s,s) if not isinstance(s,(tuple,list)) else s; col.objects.link(o)
    if mat and hasattr(d,'materials') and not d.materials: d.materials.append(mat)
    return o
# ---- materials -------------------------------------------------------------
class N:
    def __init__(s,n): s.m=bpy.data.materials.new(n); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=s.t.nodes['Principled BSDF']; s.out=s.t.nodes['Material Output']
    def n(s,k,**p):
        q=s.t.nodes.new('ShaderNode'+k)
        for a,v in p.items():
            if a in q.inputs: q.inputs[a].default_value=v
            else: setattr(q,a,v)
        return q
    def l(s,a,b): s.t.links.new(a,b)
    def ramp(s,src,st):
        r=s.n('ValToRGB'); e=r.color_ramp.elements
        while len(e)<len(st): e.new(.5)
        for i,(p,c) in enumerate(st): e[i].position=p; e[i].color=(*c,1) if len(c)==3 else c
        s.l(src,r.inputs[0]); return r.outputs[0]
def setb(m,**k):
    for a,v in k.items(): m.b.inputs[a.replace('_',' ')].default_value=v
def marble(n,base,vein,scale=1.,rough=(.1,.3),tiles=None):
    m=N(n); g=m.n('NewGeometry'); mp=m.n('Mapping'); mp.inputs['Scale'].default_value=(scale,)*3; m.l(g.outputs['Position'],mp.inputs['Vector']); w=m.n('TexNoise',Scale=1.3,Detail=7.,Roughness=.62); m.l(mp.outputs[0],w.inputs['Vector'])
    mx=m.n('VectorMath',operation='MULTIPLY_ADD'); m.l(w.outputs['Color'],mx.inputs[0]); mx.inputs[1].default_value=(1.5,1.5,1.5); m.l(mp.outputs[0],mx.inputs[2]); v=m.n('TexNoise',Scale=1.1,Detail=9.,Roughness=.55); m.l(mx.outputs[0],v.inputs['Vector'])
    ab=m.n('Math',operation='SUBTRACT'); m.l(v.outputs['Fac'],ab.inputs[0]); ab.inputs[1].default_value=.5; a2=m.n('Math',operation='ABSOLUTE'); m.l(ab.outputs[0],a2.inputs[0]); c=m.ramp(a2.outputs[0],[(0,vein),(.007,tuple(x*.35+y*.65 for x,y in zip(vein,base))),(.035,base),(1,base)])
    big=m.n('TexNoise',Scale=.35,Detail=3.); m.l(mp.outputs[0],big.inputs['Vector']); tint=m.n('MixRGB',blend_type='MULTIPLY',Fac=.55); m.l(c,tint.inputs[1]); m.l(m.ramp(big.outputs['Fac'],[(.3,(.93,.915,.89)),(.7,(1,1,1))]),tint.inputs[2]); colr=tint.outputs[0]
    sm=m.n('TexNoise',Scale=5.,Detail=8.,Roughness=.7); m.l(g.outputs['Position'],sm.inputs['Vector']); mr=m.n('MapRange'); m.l(sm.outputs['Fac'],mr.inputs[0]); mr.inputs[1].default_value=.35; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=rough[0]; mr.inputs[4].default_value=rough[1]
    bp=m.n('Bump',Strength=.05,Distance=.01); m.l(sm.outputs['Fac'],bp.inputs['Height'])
    if tiles:
        br=m.n('TexBrick',offset=0.); br.inputs['Scale'].default_value=1; br.inputs['Mortar Size'].default_value=.0035; br.inputs['Mortar Smooth'].default_value=.3; br.inputs['Brick Width'].default_value=tiles; br.inputs['Row Height'].default_value=tiles; br.inputs['Color1'].default_value=(1,1,1,1); br.inputs['Color2'].default_value=(.9,.89,.87,1); br.inputs['Mortar'].default_value=(.32,.27,.22,1); m.l(g.outputs['Position'],br.inputs['Vector'])
        q=m.n('MixRGB',blend_type='MULTIPLY',Fac=1.); m.l(colr,q.inputs[1]); m.l(br.outputs['Color'],q.inputs[2]); colr=q.outputs[0]; b2=m.n('Bump',Strength=.35,Distance=.004,invert=True); m.l(br.outputs['Fac'],b2.inputs['Height']); m.l(bp.outputs[0],b2.inputs['Normal']); bp=b2
    m.l(colr,m.b.inputs['Base Color']); m.l(mr.outputs[0],m.b.inputs['Roughness']); m.l(bp.outputs[0],m.b.inputs['Normal']); setb(m,Coat_Weight=.15,Coat_Roughness=.08); return m.m
WHITE=marble('white',(.87,.85,.81),(.60,.58,.55),.55,(.08,.24)); FLOOR=marble('floor',(.82,.79,.74),(.50,.47,.43),.5,(.035,.13),.8); DARK=marble('green',(.022,.075,.055),(.32,.42,.35),1.4,(.05,.14))
PANEL=marble('panel',(.018,.066,.048),(.10,.19,.14),.42,(.05,.16))
def brass():
    m=N('brass'); g=m.n('NewGeometry'); n=m.n('TexNoise',Scale=9.,Detail=8.,Roughness=.7); m.l(g.outputs['Position'],n.inputs['Vector']); r=m.n('MapRange'); m.l(n.outputs['Fac'],r.inputs[0]); r.inputs[1].default_value=.3; r.inputs[2].default_value=.75; r.inputs[3].default_value=.13; r.inputs[4].default_value=.36; m.l(r.outputs[0],m.b.inputs['Roughness'])
    m.l(m.ramp(n.outputs['Fac'],[(.25,(.86,.56,.22)),(.7,(1.0,.72,.34))]),m.b.inputs['Base Color']); setb(m,Metallic=1.); b=m.n('Bump',Strength=.06,Distance=.004); m.l(n.outputs['Fac'],b.inputs['Height']); m.l(b.outputs[0],m.b.inputs['Normal']); return m.m
BRASS=brass()
def petal(n,c1,c2):
    m=N(n); o=m.n('ObjectInfo'); c=m.ramp(o.outputs['Random'],[(0,c1),(1,c2)]); d=m.b; m.l(c,d.inputs['Base Color']); setb(m,Roughness=.55); tr=m.n('BsdfTranslucent'); m.l(c,tr.inputs[0]); mx=m.n('MixShader'); mx.inputs[0].default_value=.38; m.l(d.outputs[0],mx.inputs[1]); m.l(tr.outputs[0],mx.inputs[2]); m.l(mx.outputs[0],m.out.inputs[0]); return m.m
ORANGE=petal('orange',(.80,.17,.008),(.90,.42,.02)); ROSE=petal('rose',(.36,.006,.02),(.62,.05,.09)); LEAF=petal('leaf',(.03,.12,.02),(.07,.2,.03)); IVORY=petal('ivory',(.8,.68,.5),(.85,.78,.66))
def water():
    m=N('water'); g=m.n('NewGeometry'); mp=m.n('Mapping'); m.l(g.outputs['Position'],mp.inputs['Vector']); mp.inputs['Scale'].default_value=(1.,.7,1.); a=m.n('TexNoise',noise_dimensions='4D',Scale=2.6,Detail=3.,Roughness=.5); m.l(mp.outputs[0],a.inputs['Vector'])
    for f,v in ((1,0),(DUR*FPS,2.6)): a.inputs['W'].default_value=v; a.inputs['W'].keyframe_insert('default_value',frame=f)
    b=m.n('Bump',Strength=.16,Distance=.05); m.l(a.outputs['Fac'],b.inputs['Height']); m.l(b.outputs[0],m.b.inputs['Normal']); setb(m,Base_Color=(.006,.03,.033,1),Roughness=.015,IOR=1.33,Specular_IOR_Level=.85); return m.m
WATER=water()
def emit(n,c,s): m=N(n); setb(m,Base_Color=(0,0,0,1),Emission_Color=(*c,1),Emission_Strength=s); return m.m
# ---- geometry --------------------------------------------------------------
def mesh(n,v,f,smooth=True):
    m=bpy.data.meshes.new(n); m.from_pydata(v,[],f); m.update()
    if smooth: m.shade_smooth()
    return m
def lathe(n,prof,seg=64,flute=0,amp=0,band=None):
    v=[];f=[]
    for i,(r,z) in enumerate(prof):
        for j in range(seg):
            a=2*math.pi*j/seg; k=r*(1-amp*(abs(math.sin(a*flute/2)))**.8) if flute and band and band[0]<=z<=band[1] else r; v.append((k*math.cos(a),k*math.sin(a),z))
    for i in range(len(prof)-1):
        for j in range(seg): a=i*seg+j;b=i*seg+(j+1)%seg; f.append((a,b,b+seg,a+seg))
    return mesh(n,v,f)
def arch(w,hs,ha,lobes=9,dep=.1,off=0.,n=26):
    """scalloped (multifoil) arch line from left spring to right spring"""
    P=[]
    for i in range(lobes*n+1):
        u=i/(lobes*n); a=math.pi*(1-u); x=(w/2+off)*math.cos(a)*(1-.06*math.sin(a)); z=hs+(ha+off)*(math.sin(a)**.92)*(1+.10*(1-abs(math.cos(a)))**4); s=abs(math.sin(math.pi*u*lobes)); nx,nz=math.cos(a),math.sin(a); d=dep*(s**.75)-dep*.35; P.append((x+nx*d,z+nz*d))
    return P
def curve(n,loops,ext,bev,res=3,fill='BOTH',cyc=True):
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='2D' if fill else '3D'; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=res
    if fill: c.fill_mode=fill
    for L in loops:
        s=c.splines.new('POLY'); s.points.add(len(L)-1); s.use_cyclic_u=cyc
        for p,q in zip(s.points,L): p.co=(q[0],q[1],q[2] if len(q)>2 else 0,1)
    return c
BAY,HT=3.2,4.7
def panel(w,h,ow,hs,ha,ext):
    a=arch(ow,hs,ha); hole=[(-ow/2,.0)]+[(max(-ow/2-.05,x),z) for x,z in a]+[(ow/2,.0)]; return curve('panel',[[(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)],hole],ext,.012)
def trim(ow,hs,ha,off,r): return curve('trim',[[(x,z,0) for x,z in arch(ow,hs,ha,off=off)]],0,r,4,None,False)
ARC=panel(BAY,HT,2.1,2.15,1.12,.17); TR1=trim(2.1,2.15,1.12,.13,.014); TR2=trim(2.1,2.15,1.12,.2,.006)
colp=[(.30,0),(.30,.05),(.285,.07),(.285,.16),(.24,.19),(.255,.22),(.255,.25),(.21,.28),(.175,.36),(.165,.44),(.185,.50),(.185,.53),(.155,.56),(.15,.60),(.142,1.75),(.15,1.79),(.175,1.81),(.175,1.84),(.15,1.87),(.17,1.94),(.225,2.05),(.255,2.10),(.255,2.14),(.24,2.16),(.24,2.2)]
def dense(p,k=5): return [(p[i][0]+(p[i+1][0]-p[i][0])*j/k,p[i][1]+(p[i+1][1]-p[i][1])*j/k) for i in range(len(p)-1) for j in range(k)]+[p[-1]]
COL=lathe('col',dense(colp),96,16,.09,(.6,1.75)); RING=lathe('ring',[(.186,.0),(.196,.008),(.196,.022),(.186,.03)],64)
def flower(n=8,r=.09,mat=BRASS):
    v=[];f=[]
    for k in range(n):
        a=2*math.pi*k/n; b=len(v)
        for i in range(7):
            u=i/6; wd=.36*r*math.sin(math.pi*min(1,u*.93+.07))**.8
            for j in (-1,-.5,0,.5,1): x=u*r; y=j*wd; z=.012*(1-j*j)*math.sin(math.pi*u)+.004; v.append((x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),z))
        for i in range(6):
            for j in range(4): q=b+i*5+j; f.append((q,q+5,q+6,q+1))
    return mesh('ros',v,f)
ROS=flower()
R90=math.pi/2
for s in (-1,1):
    for i in range(6):
        y=-.4+i*BAY; o=add('arc',ARC,(s*3.15,y+BAY/2,0),(R90,0,R90),mat=WHITE); 
        for t,m in ((TR1,BRASS),(TR2,BRASS)): add('tr',t,(s*(3.15-.187),y+BAY/2,0),(R90,0,R90),mat=m)
        for q in (-1,1): add('ros',ROS,(s*(3.15-.183),y+BAY/2+q*1.16,3.42),(0,-s*R90,0),1.7,BRASS)
        add('col',COL,(s*2.72,y,0),mat=WHITE); add('ring',RING,(s*2.72,y,.5),mat=BRASS); add('ring',RING,(s*2.72,y,1.8),mat=BRASS)
def box(n,x0,x1,y0,y1,z0,z1,mat,bev=.01):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; o=add(n,mesh(n,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],False),mat=mat)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
    return o
YE=17.4; CW=.95; Y0,Y1=.6,13.2
# floor around a sunken channel, kerbs in dark green marble with a brass line, water inside
box('fl',-9,-CW-.16,-6,YE,-.2,0,FLOOR,0); box('fl',CW+.16,9,-6,YE,-.2,0,FLOOR,0); box('fl',-CW-.16,CW+.16,-6,Y0-.16,-.2,0,FLOOR,0); box('fl',-CW-.16,CW+.16,Y1+.16,YE,-.2,0,FLOOR,0)
for a in ((-CW-.16,-CW,Y0-.16,Y1+.16),(CW,CW+.16,Y0-.16,Y1+.16),(-CW,CW,Y0-.16,Y0),(-CW,CW,Y1,Y1+.16)): box('kerb',*a,-.3,.022,DARK,.012)
for s in(-1,1): box('ln',s*(CW+.235)-.008,s*(CW+.235)+.008,Y0-.3,Y1+.3,-.01,.0035,BRASS,0)
add('water',mesh('w',[(-CW,Y0,-.055),(CW,Y0,-.055),(CW,Y1,-.055),(-CW,Y1,-.055)],[(0,1,2,3)]),mat=WATER)
# ceiling and stepped cornice
box('ceil',-3.4,3.4,-6,YE,HT+.42,HT+.7,WHITE,0)
for s in(-1,1):
    for k,(d,z0,z1) in enumerate(((.10,HT-.02,HT+.1),(.2,HT+.1,HT+.24),(.32,HT+.24,HT+.44))): a,b=sorted((s*3.4,s*(3.0-d))); box('cor',a,b,-6,YE,z0,z1,WHITE,.015)
    a,b=sorted((s*2.905,s*2.89)); box('cl',a,b,-6,YE,HT+.05,HT+.075,BRASS,0)
for i in range(7): y=-.4+i*BAY; box('beam',-3.1,3.1,y-.16,y+.16,HT+.16,HT+.5,WHITE,.02)
# end wall: great arch, recessed panel, names in cast brass
E=panel(6.6,5.4,4.3,2.55,1.55,.22); add('end',E,(0,YE-1.1,0),(R90,0,0),mat=WHITE)
for off,r in ((.17,.022),(.27,.009)): add('t',trim(4.3,2.55,1.55,off,r),(0,YE-1.1-.24,0),(R90,0,0),mat=BRASS)
box('back',-3.3,3.3,YE-.42,YE-.2,0,5.4,PANEL,0)
for q in(-1,1): add('ros',ROS,(q*2.35,YE-1.1-.235,3.75),(R90,0,0),2.6,BRASS)
def text(s,font,size,z,ext,mat=BRASS):
    c=bpy.data.curves.new('tx','FONT'); c.body=s; c.font=bpy.data.fonts.load(f'{FD}/{font}.ttf',check_existing=True); c.size=size; c.align_x='CENTER'; c.extrude=ext; c.bevel_depth=size*.012; c.bevel_resolution=3; c.resolution_u=16; return add('tx',c,(0,YE-.45-ext,z),(R90,0,0),mat=mat)
text('॥ जय सतनाम ॥','amita',.34,3.50,.016); text('Avinash','bodoni',.80,2.72,.035); text('weds','bellefair',.23,2.40,.014); text('Divya','bodoni',.80,1.80,.035); text('31 January 2027','bellefair',.27,1.36,.014); text('Aas Mangalam, Korba','bellefair',.2,1.08,.012)
# ---- flowers ---------------------------------------------------------------
def marigold(seed):
    R=random.Random(seed); v=[];f=[]
    for ring,(rad,n,tilt,sz) in enumerate(((.030,17,.10,.020),(.026,16,.42,.019),(.021,14,.75,.018),(.015,11,1.05,.016),(.008,8,1.32,.014))):
        for k in range(n):
            a=2*math.pi*(k+.5*(ring%2)+R.uniform(-.2,.2))/n; b=len(v); t=tilt+R.uniform(-.1,.1); sc_=sz*R.uniform(.85,1.15)
            for i in range(4):
                u=i/3; w=sc_*(.3+.75*u)
                for j in range(5):
                    q=(j-2)/2; r=rad*.35+u*sc_*1.25*math.cos(t); z=.004+ring*.0032+u*sc_*1.25*math.sin(t)+.0022*math.sin(j*2.6+k)*u; y=q*w*.62; v.append((r*math.cos(a)-y*math.sin(a),r*math.sin(a)+y*math.cos(a),z))
            for i in range(3):
                for j in range(4): q=b+i*5+j; f.append((q,q+5,q+6,q+1))
    return mesh('mg',v,f)
MG=[marigold(i) for i in range(4)]
for m in MG: m.materials.append(ORANGE)
def petalm(seed,L=.034):
    R=random.Random(seed); v=[];f=[];cu=R.uniform(.25,.7); cv=R.uniform(.2,.6)
    for i in range(8):
        u=i/7; w=L*.42*math.sin(math.pi*(.12+.8*u))**.7
        for j in range(6): q=(j-2.5)/2.5; v.append((q*w,u*L,L*(cu*(u-.4)**2+cv*q*q*.35)+.0012*math.sin(9*u+q*4)))
    for i in range(7):
        for j in range(5): q=i*6+j; f.append((q,q+6,q+7,q+1))
    return mesh('pt',v,f)
PT={}
for m in (ROSE,ORANGE,IVORY):
    PT[m.name]=[petalm(i) for i in range(4)]
    for k in PT[m.name]: k.materials.append(m)
def rp(m): return random.choice(PT[m.name])
def catenary(p,q,sag,n): p,q=Vector(p),Vector(q); return [p.lerp(q,i/n)+Vector((0,0,-sag*4*(i/n)*(1-i/n))) for i in range(n+1)]
def garland(pts,s=1.25):
    for i,p in enumerate(pts): d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); r=d.to_track_quat('Z','Y').to_euler(); o=add('g',MG[i%4],p+Vector([random.uniform(-.004,.004) for _ in range(3)]),r,s*random.uniform(.92,1.1)); 
for s in(-1,1):
    for i in range(6):
        y=-.4+i*BAY; x=s*2.93; garland(catenary((x,y+.55,3.02),(x,y+BAY/2,3.34),.12,26)); garland(catenary((x,y+BAY/2,3.34),(x,y+BAY-.55,3.02),.12,26))
        for yy,l in ((y+.55,20),(y+BAY-.55,20),(y+BAY/2,9)): garland([Vector((x,yy,(3.0 if l>9 else 3.32)-k*.045)) for k in range(l)])
yy=YE-1.37
for a,b in (((-2.0,yy,2.9),(-1.05,yy,3.95)),((-1.05,yy,3.95),(0,yy,4.38)),((0,yy,4.38),(1.05,yy,3.95)),((1.05,yy,3.95),(2.0,yy,2.9))): garland(catenary(a,b,.17,30),1.6)
for x in(-2.0,2.0): garland([Vector((x,yy,2.88-k*.058)) for k in range(27)],1.6)
# petals on the floor and the water, thicker near the kerbs
for i in range(1500):
    s=random.choice((-1,1)); x=s*(CW+.2+abs(random.gauss(0,.45))); y=random.uniform(-1.2,15.6); add('p',rp(random.choice((ROSE,ROSE,ORANGE,IVORY))),(x,y,.004),(random.uniform(-.25,.25),random.uniform(-.25,.25),random.uniform(0,6.3)),random.uniform(.8,1.3))
for i in range(420): add('p',rp(random.choice((ROSE,ROSE,ORANGE,IVORY))),(random.uniform(-CW+.05,CW-.05),random.uniform(Y0+.05,Y1-.05),-.053),(random.uniform(-.08,.08),random.uniform(-.08,.08),random.uniform(0,6.3)),random.uniform(.8,1.3))
for i in range(80): add('m',MG[i%4],(random.uniform(-CW+.1,CW-.1),random.uniform(Y0+.1,Y1-.1),-.058),(0,0,random.uniform(0,6)),random.uniform(1.1,1.5))
# ---- lamps -----------------------------------------------------------------
DIYA=lathe('diya',dense([(0,.0),(.032,.0),(.036,.006),(.024,.012),(.03,.018),(.058,.034),(.07,.05),(.0725,.054),(.069,.055),(.056,.038),(.03,.026),(0,.022)],3),64); OIL=lathe('oil',[(0,.043),(.058,.043)],32)
FL=lathe('flame',dense([(0,0),(.006,.004),(.0095,.012),(.0092,.02),(.0068,.031),(.0035,.043),(.0012,.052),(0,.056)],3),20); FM=emit('flame',(1,.42,.09),38); OILM=N('oil'); setb(OILM,Base_Color=(.5,.2,.02,1),Roughness=.03)
FLS=[]
def diya(x,y,z,s=1.,light=True):
    add('d',DIYA,(x,y,z),(0,0,random.uniform(0,6)),s,BRASS); add('o',OIL,(x,y,z),(0,0,0),s,OILM.m); f=add('f',FL,(x,y-.0,z+.043*s),(0,0,0),s,FM); FLS.append((f,s,random.uniform(0,9)))
    if light: l=bpy.data.lights.new('dl','POINT'); l.energy=1.5*s*s; l.color=(1,.5,.17); l.shadow_soft_size=.012; add('dl',l,(x,y,z+.075*s))
for i in range(13):
    y=.9+i*1.0
    for s in(-1,1): diya(s*(CW+.08),y,.022,1.05,i<13)
for x,y in ((-.42,2.3),(.38,3.5),(-.2,5.1),(.5,6.6),(-.5,8.2),(.15,9.7),(-.3,11.3),(.45,12.2)): diya(x,y,-.052,.95)
# tall brass lamps beside the end wall, and an urli of flowers at its foot
LP=lathe('lamp',dense([(0,0),(.17,0),(.175,.02),(.12,.04),(.06,.07),(.035,.12),(.05,.17),(.03,.22),(.022,.5),(.045,.56),(.022,.62),(.02,.98),(.045,1.03),(.025,1.08),(.06,1.12),(.15,1.16),(.165,1.18),(.16,1.185),(.05,1.15),(0,1.15)],4),64)
for x in(-1.75,1.75):
    add('lp',LP,(x,YE-1.75,0),mat=BRASS)
    for k in range(5): a=k*2*math.pi/5+.3; f=add('f',FL,(x+.12*math.cos(a),YE-1.75+.12*math.sin(a),1.18),s=1.25,mat=FM); FLS.append((f,1.25,k*1.3+x))
    l=bpy.data.lights.new('ll','POINT'); l.energy=7; l.color=(1,.52,.2); l.shadow_soft_size=.08; add('ll',l,(x,YE-1.75,1.36))
UR=lathe('urli',dense([(0,0),(.2,0),(.26,.03),(.36,.1),(.42,.18),(.44,.205),(.455,.21),(.44,.222),(.42,.21),(.4,.18),(.33,.09),(0,.05)],4),96); add('ur',UR,(0,YE-2.0,.001),mat=BRASS)
for i in range(170): r=.39*math.sqrt(random.random()); a=random.uniform(0,6.3); add('m',MG[i%4],(r*math.cos(a),YE-2.0+r*math.sin(a),.185+.05*(1-(r/.39)**2)+random.uniform(0,.018)),(random.uniform(-.4,.4),random.uniform(-.4,.4),a),random.uniform(1.1,1.5))
# a few petals drifting down through the light
DR=[]
for i in range(26): o=add('fall',rp(random.choice((ROSE,ORANGE,IVORY))),s=1.15); DR.append((o,random.uniform(-1.7,1.7),random.uniform(3.2,15.5),random.uniform(0,4.2),random.uniform(.24,.42),random.uniform(0,6),random.uniform(.8,1.8)))
# garden outside: soft, always out of focus
g=N('garden'); t=g.n('TexNoise',Scale=3.,Detail=6.); g.l(g.ramp(t.outputs['Fac'],[(.3,(.015,.045,.012)),(.7,(.10,.17,.035))]),g.b.inputs['Base Color']); setb(g,Roughness=.9)
def tree(seed,n=5200):
    R=random.Random(seed); v=[];f=[]; blobs=[(Vector((R.gauss(0,.42),R.gauss(0,.42),R.uniform(-.55,.65))),R.uniform(.34,.6)) for _ in range(13)]
    for k in range(n):
        c,r=blobs[k%13]; d=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized(); p=c+d*r*(R.random()**.25); a=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,.7))).normalized(); b=a.cross(d+Vector((.01,.02,.03))).normalized(); L=R.uniform(.05,.085); w=L*.42; q=len(v); v+=[p-a*L,p+b*w,p+a*L,p-b*w]; f.append((q,q+1,q+2,q+3))
    return mesh('tree',v,f,False)
TREES=[tree(i) for i in range(3)]
for m_ in TREES: m_.materials.append(LEAF)
for s in(-1,1):
    for i in range(16): add('tree',random.choice(TREES),(s*random.uniform(13,19),-4+i*1.9,random.uniform(1.4,3.0)),(0,0,random.uniform(0,6)),(random.uniform(1.4,2.2),random.uniform(1.4,2.2),random.uniform(1.6,3.0)))
    for i in range(40): k=random.uniform(1.8,3.4); add('tree',random.choice(TREES),(s*(5+i*.95),25+random.uniform(-2.5,4),k*.75),(0,0,random.uniform(0,6)),(k,k,k*random.uniform(1.1,1.6))) # far trees
    box('hedge',*sorted((s*10.4,s*11.4)),-6,24,-.2,.95,g.m,.12)
box('lawn',-60,60,-30,60,-.4,-.21,g.m,0)
# ---- light: low sun through the left arcade, sky as fill -----------------------
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; T=w.node_tree; bg=T.nodes['Background']; gr=T.nodes.new('ShaderNodeTexCoord'); sp=T.nodes.new('ShaderNodeSeparateXYZ'); T.links.new(gr.outputs['Generated'],sp.inputs[0]); rr=T.nodes.new('ShaderNodeValToRGB'); T.links.new(sp.outputs['Z'],rr.inputs[0]); e=rr.color_ramp.elements; e[0].position=0; e[0].color=(1.0,.66,.40,1); e[1].position=.55; e[1].color=(.38,.52,.74,1); q=e.new(.16); q.color=(.93,.82,.70,1); T.links.new(rr.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.95
sun=bpy.data.lights.new('sun','SUN'); sun.energy=17; sun.angle=math.radians(.9); sun.color=(1,.66,.38); so=add('sun',sun); d=Vector((1,.52,-.50)).normalized(); so.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
for i in range(6): # sky light entering each opening, so shadows stay clean
    for s in(-1,1): l=bpy.data.lights.new('pt','AREA'); l.shape='RECTANGLE'; l.size=2.0; l.size_y=2.8; l.cycles.is_portal=True; add('pt',l,(s*3.45,-.4+i*BAY+BAY/2,1.6),(0,s*R90,0))
f_=bpy.data.lights.new('key','AREA'); f_.energy=120; f_.size=1.8; f_.color=(1,.88,.74); ko=add('key',f_,(-1.9,YE-4.2,4.3)); ko.rotation_euler=(Vector((0,YE-.5,2.3))-ko.location).to_track_quat('-Z','Y').to_euler(); ko.visible_glossy=False; ko.visible_camera=False
# ---- camera ------------------------------------------------------------------
cd=bpy.data.cameras.new('c'); cam=add('c',cd); sc.camera=cam; cd.sensor_fit='VERTICAL' if VW=='v' else 'HORIZONTAL'; cd.sensor_width=36; cd.sensor_height=36 if VW=='v' else 24; cd.lens=30 if VW=='v' else 28; cd.dof.use_dof=True; cd.dof.aperture_fstop=1.6; cd.dof.aperture_blades=9
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a)))); mix=lambda a,b,k:a+(b-a)*k
def pose(t):
    k=ss(-1.2,DUR*.86,t); v=VW=='v'; p=Vector((mix(.34,0,ss(0,9,t)),mix(-.55,YE-(5.7 if v else 5.0),k),mix(.30,1.62 if v else 1.75,ss(.5,DUR*.72,t)))); tgt=Vector((0,mix(6.5,YE-.45,ss(0,7,t)),mix(.42,2.18,ss(1,DUR*.8,t)))); cam.location=p; cam.rotation_euler=(tgt-p).to_track_quat('-Z','Y').to_euler(); full=(Vector((0,YE-.45,2.2))-p).length; cd.dof.focus_distance=mix(1.75,full,ss(1.4,6.5,t)); cd.dof.aperture_fstop=mix(1.4,2.8,ss(5,10,t))
    for o,s,h in FLS: q=t*9+h; o.scale=(s*(1+.07*math.sin(q*1.7)),s*(1+.07*math.cos(q*1.3)),s*(1+.13*math.sin(q)+.06*math.sin(q*2.7))); o.rotation_euler=(.09*math.sin(q*.6),.09*math.cos(q*.5+h),0)
    for o,x,y,z,sp_,h,w_ in DR: Z=(z-t*sp_)%4.3; o.location=(x+.16*math.sin(t*w_+h),y+.12*math.cos(t*w_*.8+h),Z+.02); o.rotation_euler=(t*w_+h,t*w_*.7,h+t*.5)
# ---- render ------------------------------------------------------------------
sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.035; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'; c.max_bounces=7; c.diffuse_bounces=4; c.glossy_bounces=4; c.transmission_bounces=2; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.use_light_tree=True; c.blur_glossy=.6
r=sc.render; r.resolution_x,r.resolution_y=(1080,1920) if VW=='v' else (1920,1080); r.resolution_percentage=RES; r.use_persistent_data=True; r.fps=FPS; r.image_settings.file_format='PNG'; r.image_settings.color_depth='16' if 'still' in JOB else '8'; r.threads_mode='FIXED'; r.threads=int(os.environ.get('TH','4'))
try: sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
except Exception as x: print('view',x)
sc.view_settings.exposure=float(os.environ.get('EXP','-.1'))
import time
if JOB.startswith('still:'): fr=[(float(t),f'{OUT}/m{float(t):05.2f}.png') for t in JOB[6:].split(',')]
else: a,b,s=map(int,JOB[5:].split(':')); fr=[(i/FPS,f'{OUT}/{i:05d}.png') for i in range(a,b+1,s)]
for t,p in fr:
    if os.path.exists(p) and os.path.getsize(p)>5000: continue
    t0=time.time(); sc.frame_set(1+int(t*FPS)); pose(t); r.filepath=p; bpy.ops.render.render(write_still=True); print('FRAME',os.path.basename(p),round(time.time()-t0,1),'s',flush=True)
