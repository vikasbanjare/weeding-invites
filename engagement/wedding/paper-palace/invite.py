"""Paper-palace wedding invitation, 1080x1920. All artwork is drawn here in code.
run: blender -b --factory-startup -P invite.py -- still|anim OUT [seconds or 't1,t2,..'] [scale%] [samples] [start end]"""
import bpy,sys,os,math,json,random
from mathutils import Vector,Matrix,Quaternion
HERE=os.path.dirname(os.path.abspath(__file__)); A=sys.argv[sys.argv.index('--')+1:]; MODE,OUT=A[0],A[1]; FPS=60
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; COL=S.collection; TX=json.load(open(HERE+'/glyphs.json')); R=random.Random(7); GAPY=9.
# page start times: page i holds from T[i] to T[i+1]-MOVE, then the doors open and the camera flies on
MOVE=1.7; T=json.load(open(HERE+'/timing.json')) if os.path.exists(HERE+'/timing.json') else [0,7.2,15.6,25.2,35.6,46.0]
hexc=lambda h:tuple(((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)/255<=.04045 else ((int(h[i:i+2],16)/255+.055)/1.055)**2.4) for i in(1,3,5))
MT={}
def mat(name,col,rough=.85,metal=0.,bump=.0,em=0.,alpha=False,col2=None,axis=2,span=(0,1),sheen=0.):
    if name in MT: return MT[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); N,L=t.nodes.new,t.links.new; c=hexc(col); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    tc=N('ShaderNodeTexCoord'); src=None
    if col2:
        sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); mr=N('ShaderNodeMapRange'); L(sp.outputs[axis],mr.inputs[0]); mr.inputs[1].default_value,mr.inputs[2].default_value=span; x=N('ShaderNodeMix'); x.data_type='RGBA'; L(mr.outputs[0],x.inputs[0]); x.inputs[6].default_value=(*c,1); x.inputs[7].default_value=(*hexc(col2),1); src=x.outputs[2]; L(src,p.inputs['Base Color'])
    if bump: n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=60; n.inputs['Detail'].default_value=6; L(tc.outputs['Object'],n.inputs['Vector']); b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.01; L(n.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal'])
    if em:
        p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=em
        if src: L(src,p.inputs['Emission Color'])
    if alpha: m.surface_render_method='DITHERED'
    MT[name]=m; return m
def paper(h): return mat('paper'+h,h,.88,bump=.22)
GOLD=mat('gold','#e8b04a',.26,1.,bump=.05); GOLD2=mat('golddeep','#c98a2e',.38,1.,bump=.05)
def shape(name,cs,m,depth=.02,bevel=.004,loc=(0,0,0),par=None,sc=1.,rot=0.,res=1):
    """filled paper shape standing in the XZ plane; cs = list of closed outlines, inner ones become holes"""
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=depth/2; cu.bevel_depth=bevel; cu.bevel_resolution=res
    for c in cs:
        s=cu.splines.new('POLY'); s.points.add(len(c)-1); co=[]
        for q in c: co+=[q[0]*sc,q[1]*sc,0,1]
        s.points.foreach_set('co',co); s.use_cyclic_u=True
    cu.materials.append(m); o=bpy.data.objects.new(name,cu); COL.objects.link(o); o.rotation_euler=(math.pi/2,rot,0); o.location=loc
    if par: o.parent=par
    return o
def empty(n,loc=(0,0,0),par=None): e=bpy.data.objects.new(n,None); COL.objects.link(e); e.location=loc; e.parent=par; return e
def stroke(name,P,r,m,loc,par=None,taper=True,sc=1.,cyc=False):
    """a round gold line whose width swells and tapers like a brush"""
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; s=cu.splines.new('POLY'); n=len(P); s.points.add(n-1); s.use_cyclic_u=cyc; s.use_smooth=True
    for i,q in enumerate(P): s.points[i].co=(q[0]*sc,0,q[1]*sc,1); u=i/max(1,n-1); s.points[i].radius=(max(.10,math.sin(math.pi*min(1,max(0,u*.92+.04)))**.6) if taper else 1.)
    cu.materials.append(m); o=bpy.data.objects.new(name,cu); COL.objects.link(o); o.location=loc; o.parent=par; return o
def bez(*p,n=24):                                                                  # chain of cubic segments: p0,(c1,c2,p1),(c1,c2,p2)...
    P=[p[0]]; a=p[0]
    for c1,c2,b in p[1:]: P+=[tuple((1-t)**3*a[k]+3*(1-t)**2*t*c1[k]+3*(1-t)*t*t*c2[k]+t**3*b[k] for k in(0,1)) for t in[(i+1)/n for i in range(n)]]; a=b
    return P
mir=lambda P:[(-x,z) for x,z in P]
def arch(hw,spring,apex,lobes=5,cut=.10,bot=-3.96):
    H=[]; b=bez((hw,spring),((hw,spring+(apex-spring)*.62),(hw*.42,apex-(apex-spring)*.20),(0,apex)),n=lobes*14); n=len(b)
    for i,q in enumerate(b):
        u=i/(n-1); a_=b[max(0,i-1)]; c_=b[min(n-1,i+1)]; d=Vector((c_[0]-a_[0],c_[1]-a_[1])).normalized(); nr=Vector((-d.y,d.x)); s=cut*(1-abs(math.sin(math.pi*lobes*u))**.75)*min(1,min(u,1-u)*14+.0); H.append((q[0]+nr.x*s,q[1]+nr.y*s))
    return [(hw,bot)]+H+mir(H)[::-1][1:]+[(-hw,bot)]
rect=lambda w,h,cx=0,cz=0:[(cx-w,cz-h),(cx+w,cz-h),(cx+w,cz+h),(cx-w,cz+h)]
def petal(L,w,a=0.,cx=0.,cz=0.,tip=.62,n=14):                                       # one pointed petal growing outward at angle a
    P=[(w*math.sin(math.pi*(u**tip))*.5,L*u) for u in[i/n for i in range(n+1)]]; P=P+[(-x,z) for x,z in P[::-1][1:-1]]; c,s=math.cos(a),math.sin(a); return [(cx+x*c+z*s,cz-x*s+z*c) for x,z in P]
circ=lambda r,cx=0,cz=0,n=40:[(cx+r*math.cos(2*math.pi*i/n),cz+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def ring_petals(n,r0,L,w,m,y,par,depth=.012,ph=0.,z=0,x=0): 
    for i in range(n): a=2*math.pi*(i+ph)/n; shape('pt',[petal(L,w,a,r0*math.sin(a),r0*math.cos(a))],m,depth,.002,(x,y+.0004*(i%2),z),par)
def lotus(par,loc,s=1.,cols=('#c23a6b','#e0668f','#f4a3b8','#fbd5da'),flat=False):
    e=empty('lotus',loc,par); k=0
    for row,(n,sp,L,w,c) in enumerate(((7,78,.62,.30,cols[0]),(5,56,.60,.31,cols[1]),(5,34,.56,.29,cols[2]),(3,13,.50,.25,cols[3]))):
        for i in range(n): a=math.radians(-sp+2*sp*i/(n-1)); o=shape('lp',[petal(L*s,w*s,a,tip=.72)],mat('lot'+c,c,.8,bump=.15),.014*s,.003*s,(0,-.05*s*row-.004*(i%2)*s,0),e); k+=1
    shape('lg',[petal(.34*s,.13*s,math.radians(a),tip=.7) for a in(-100,100)],mat('lgreen','#2f6b4f'),.012*s,.002,(0,.02*s,0),e); return e
_mg={}; ANIM=[]                                                                     # functions of time that set the scene
def marigold(col):
    if col in _mg: return _mg[col]
    V=[];F=[]; r=random.Random(3)
    for k,(n,rr,tl,L) in enumerate(((13,.040,.25,.052),(12,.031,.55,.046),(10,.021,.85,.038),(7,.011,1.15,.030),(4,.003,1.4,.022))):
        for i in range(n):
            a=2*math.pi*(i+.5*(k%2))/n+r.uniform(-.1,.1); d=Vector((math.cos(a),0,math.sin(a))); s=Vector((-math.sin(a),0,math.cos(a))); o=Vector((0,-1,0)); b=len(V); w=.017*(1-.10*k)
            for u,ww in((0,.5),(.55,1.),(.9,.95),(1.,.55)): c=d*(rr*.55+L*u*math.cos(tl*u*.9))+o*(L*u*math.sin(tl*u*.9)+.006*k); ru=.004*(1 if i%2 else -1)*u; V+=[c-s*w*ww+o*ru,c+o*.003,c+s*w*ww-o*ru]
            F+=[(b+3*j+q,b+3*j+q+1,b+3*j+q+4,b+3*j+q+3) for j in range(3) for q in(0,1)]
    me=bpy.data.meshes.new('mg'); me.from_pydata([tuple(v) for v in V],[],F); me.materials.append(mat('mg'+col,col,.75,sheen=.3)); _mg[col]=me; return me
def garland(par,P,cols=('#f08a1d','#f7b52c','#f08a1d','#fbe3b0'),s=1.,gap=.075,y=0.):
    e=empty('garl',(P[0][0],y,P[0][1]),par); acc=0; k=0; pv=Vector(P[0])
    L=[P[0]]
    for a,b in zip(P,P[1:]):
        d=(Vector(b)-Vector(a)).length; n=max(1,int(d/.01))
        for i in range(n):
            q=Vector(a).lerp(Vector(b),(i+1)/n); acc+=d/n
            if acc>=gap*s: acc=0; o=bpy.data.objects.new('mgo',marigold(cols[k%len(cols)])); COL.objects.link(o); o.parent=e; o.location=(q.x-P[0][0],R.uniform(-.01,.01),q.y-P[0][1]); o.scale=(s*R.uniform(.95,1.12),)*3; o.rotation_euler=(R.uniform(-.25,.25),R.uniform(0,6.3),R.uniform(-.25,.25)); k+=1
    return e
def bell(par,loc,s=1.):
    pr=[(0,0),(.012,0),(.02,-.02),(.034,-.05),(.040,-.09),(.056,-.115),(.05,-.12),(0,-.11)]; n=24; me=bpy.data.meshes.new('bell'); me.from_pydata([(r*s*math.cos(2*math.pi*i/n),r*s*math.sin(2*math.pi*i/n),z*s) for r,z in pr for i in range(n)],[],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pr)-1) for i in range(n)]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(GOLD); o=bpy.data.objects.new('bell',me); COL.objects.link(o); o.location=loc; o.parent=par
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.013*s,segments=12,ring_count=8); c=bpy.context.object; c.data.materials.append(GOLD); c.parent=par; c.location=(loc[0],loc[1],loc[2]-.13*s)
def spray(par,loc,s=1.,rot=0.,m=None,n=6,flip=1):                                    # a leafy branch
    m=m or GOLD2; e=empty('spray',loc,par); e.rotation_euler=(0,rot,0); st=[(flip*.10*math.sin(u*1.7)*s,u*s) for u in[i/16 for i in range(17)]]; stroke('st',st,.008*s,m,(0,0,0),e); 
    for i in range(1,n+1):
        u=i/(n+.4); x,z=flip*.10*math.sin(u*1.7)*s,u*s
        for sg in(1,-1): shape('lf',[petal(.20*s*(1.1-.55*u),.085*s*(1.1-.5*u),sg*.95+flip*.15)],m,.008*s,.002*s,(x,-.004,z),e)
    shape('lf',[petal(.18*s,.07*s,flip*.12)],m,.008*s,.002*s,(st[-1][0],-.004,s),e); return e
def peacock(par,loc,s=1.,f=1):
    e=empty('pea',loc,par); e.scale=(f,1,1); B=mat('peab','#0f5f8a',.55,col2='#0aa39a',span=(-.1,.9),axis=1); D=mat('pead','#0b3d5c',.6); G=mat('peag','#1d7a55',.6)
    for k in range(11):                                                             # train, sweeping down behind it
        a=math.radians(116+k*7.0); L=(1.05-.035*abs(k-5))*s; shape('tr',[petal(L,.13*s,a,tip=.95)],G if k%2 else mat('peag2','#2a9a72',.6),.010*s,.002*s,(-.05*s,.05*s+.004*k*s,.18*s),e); x,z=(L*.86)*math.sin(a)-.05*s,(L*.86)*math.cos(a)+.18*s
        for r,m,yy in((.075,GOLD2,.030),(.052,D,.020),(.030,mat('peae','#f3a62b',.5),.010)): shape('ey',[circ(r*s,n=20)],m,.006*s,.001,(x,yy*s+.003*k*s-.03*s,z),e)
    body=bez((-.14,.10),((-.10,-.10),(.16,-.12),(.24,.10)),((.30,.28),(.10,.46),(.16,.68)),((.19,.80),(.30,.82),(.32,.74)),((.36,.73),(.41,.71),(.44,.68)),((.38,.68),(.33,.68),(.30,.66)),((.24,.60),(.40,.34),(.36,.14)),((.32,-.16),(.02,-.26),(-.14,-.04)),((-.20,.02),(-.18,.06),(-.14,.10)),n=9)
    shape('bd',[body],B,.030*s,.010*s,(0,-.03*s,0),e,s); shape('wg',[petal(.36*s,.17*s,math.radians(-108),tip=.8)],mat('peaw','#e7b65b',.5),.012*s,.003*s,(.22*s,-.055*s,.12*s),e); shape('eye',[circ(.016*s,n=14)],mat('white','#fff6e6'),.006*s,.001,(.29*s,-.055*s,.745*s),e); shape('eye2',[circ(.008*s,n=12)],mat('ink','#1a0f12'),.006*s,.001,(.293*s,-.062*s,.745*s),e)
    for k in range(5): a=math.radians(-34+k*13); x,z=.26*s,.80*s; stroke('cr',[(x,z),(x+.15*s*math.sin(a),z+.15*s*math.cos(a))],.004*s,GOLD,(0,-.03*s,0),e,False); shape('crt',[circ(.015*s,n=12)],GOLD,.006*s,.001,(x+.16*s*math.sin(a),-.03*s,z+.16*s*math.cos(a)),e)
    return e
def lantern(par,loc,s=1.,drop=1.):
    e=empty('lant',loc,par); stroke('ch',[(0,0),(0,-drop)],.004,GOLD2,(0,0,0),e,False); z=-drop
    shape('l1',[[(-.05*s,0),(.05*s,0),(.13*s,-.10*s),(-.13*s,-.10*s)]],GOLD,.05*s,.006*s,(0,0,z),e); shape('l2',[bez((.12*s,-.10*s),((.21*s,-.18*s),(.17*s,-.34*s),(.07*s,-.40*s)),((0,-.42*s),(0,-.42*s),(-.07*s,-.40*s)),((-.17*s,-.34*s),(-.21*s,-.18*s),(-.12*s,-.10*s)),n=8)],mat('lampg','#ffb24d',.5,em=5.),.05*s,.004,(0,.02,z),e)
    for x in(-.10,-.04,.04,.10): stroke('lb',[(x*s,-.10*s),(x*1.45*s,-.24*s),(x*.6*s,-.40*s)],.006*s,GOLD,(0,-.02*s,z),e,False)
    shape('l3',[[(-.08*s,-.40*s),(.08*s,-.40*s),(.03*s,-.47*s),(-.03*s,-.47*s)]],GOLD,.05*s,.006*s,(0,0,z),e); stroke('ts',[(0,-.47*s),(0,-.62*s)],.012*s,GOLD2,(0,0,z),e)
    l=bpy.data.lights.new('lamp','POINT'); l.energy=6*s; l.color=(1,.62,.28); l.shadow_soft_size=.12; o=bpy.data.objects.new('lamp',l); COL.objects.link(o); o.parent=e; o.location=(0,-.18,z-.25*s); return e
def sway(e,amp,sp,ph): ANIM.append(lambda t,e=e,a=amp,s=sp,p=ph:setattr(e,'rotation_euler',(a*.5*math.sin(t*s*.8+p+1),a*math.sin(t*s+p),0)))
ez=lambda u:(lambda x:x*x*x*(x*(x*6-15)+10))(max(0.,min(1.,u)))
# ------------------------------------------------ text
TM={'gold':('#f0b952','#ffe3a0',.24,1.),'cream':('#fff1d8',None,.55,0.),'rose':('#ff9f8f',None,.55,0.)}
def text(page,i,z,root,t0,t1,maxw=2.60,x=0.,sc=1.):
    q=TX[page][i]; w=q['x1']-q['x0']; s=min(sc,maxw/w); key=q['color']; h,h2,ro,me=TM[key]; m=bpy.data.materials.new('tx'); m.use_nodes=True; t=m.node_tree; p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value=(*hexc(h),1); p.inputs['Roughness'].default_value=ro; p.inputs['Metallic'].default_value=me; m.surface_render_method='DITHERED'
    p.inputs['Emission Color'].default_value=(*hexc('#ffc766' if me else h),1); p.inputs['Emission Strength'].default_value=.20 if me else .34
    big=q['size']*s>.25 or q['size']>.35; o=shape('txt',q['c'],m,.030 if big else .010,.0055 if big else .0012,(x-(q['x0']+q['x1'])/2*s,-.30,z-(q['y0']+q['y1'])/2*s),root,s,res=2 if big else 0); o.visible_shadow=big; b=o.location.copy()
    def f(t,o=o,p=p,b=b):
        a=ez((t-t0)/.9)*(1-ez((t-t1)/.45)); o.hide_render=a<.004; p.inputs['Alpha'].default_value=a; k=1-ez((t-t0)/1.1); o.location=(b.x,b.y-.10*k-.9*ez((t-t1)/.6),b.z-.07*k)
    ANIM.append(f); return o
# ------------------------------------------------ rooms
PAL=[dict(door='#4d0d1c',tone='#7c1c31',lay=('#7d1b30','#b23b3a','#e39a3f','#f7e6cc')),dict(door='#0b352f',tone='#1a5f54',lay=('#135a4d','#2c8a74','#e8b455','#f7e9d2')),dict(door='#331340',tone='#5b2a6c',lay=('#5c2468','#a8457a','#f09a6e','#fae5d3')),dict(door='#10234c',tone='#234580',lay=('#1c437c','#3a86a8','#f0bb48','#fbeed8')),dict(door='#4a150b',tone='#74290f',lay=('#86321a','#d8622c','#f2b544','#fbe9cf')),dict(door='#0c1a3a',tone='#14264d',lay=('#2a1f55','#7a3568','#e8788a','#fbe2d2'))]
N=6; DOORS=[]
def room(i):
    P=PAL[i]; y0=i*GAPY; rt=empty(f'room{i}',(0,y0,0)); L=P['lay']
    for k,(hw,ap,yy) in enumerate(((1.44,2.18,0),(1.54,2.32,-.20),(1.64,2.46,-.40),(1.76,2.62,-.60))):
        shape(f'arch{k}',[rect(9.,3.98+4.6,0,4.6),arch(hw,.55,ap,5+k%2*0,.085)],paper(L[k]),.05,.008,(0,yy,0),rt)
        A_=arch(hw+.035,.55,ap+.045,5,.085); stroke('trim',A_,.0085 if k<3 else .011,GOLD,(0,yy-.036,0),rt,False)
    # printed sprigs and a crest on the outer cream sheet
    ac=mat('sp'+L[1],L[1],.8); 
    for sg in(1,-1):
        spray(rt,(sg*1.02,-.66,2.72),.62,sg*1.05,GOLD2,6,sg); spray(rt,(sg*.42,-.66,2.86),.46,sg*.62,ac,5,sg)
    lotus(rt,(0,-.68,2.70),.52)
    bt=mat('buti'+L[2],{'#e39a3f':'#ecc48f','#e8b455':'#d9c79a','#f09a6e':'#f0bfa0','#f0bb48':'#e6cb92','#f2b544':'#eccb8c','#e8788a':'#f0b4b4'}[L[2]],.85)
    for a in range(11):                                                             # block-printed buti on the cream sheet
        for b in range(24):
            x,z=-2.2+a*.44+(.22 if b%2 else 0),-3.9+b*.33
            if abs(x)<1.90 and z<1.0 or (abs(x)<1.9 and z<2.95-abs(x)*.95+.10): continue
            shape('bu',[petal(.075,.040,math.radians(q),x,z,n=5) for q in(0,)]+[petal(.065,.034,math.radians(q),x+math.copysign(.022,q),z-.004,n=5) for q in(-62,62)]+[petal(.05,.016,math.pi,x,z-.012,n=4)],bt,.004,0,(0,-.647,0),rt)
    top=empty('top',(0,-.85,3.62),rt)
    for k in range(5):                                                             # swags across the top
        x0=-2.1+k*.84; garland(rt,[(x0+.84*u,3.30-.30*math.sin(math.pi*u)) for u in[j/12 for j in range(13)]],s=.92,gap=.078,y=-.80)
    for k,x in enumerate((-1.68,-1.26,1.26,1.68)):
        n=3.0 if abs(x)>1.5 else 1.35; g=garland(rt,[(x,3.52),(x,3.52-n)],('#f08a1d','#f7b52c','#f7b52c','#fff0cf') if k%3 else ('#e2557a','#f7b52c','#fff0cf'),s=.98,gap=.082,y=-.86-.05*(k%2)); (bell(g,(0,0,-n-.02),1.15) if not(i in(1,3) and abs(x)<1.5) else lantern(g,(0,0,-n),.80,.04)); sway(g,.030,1.15+.13*k,k*1.7+i)
    # bottom: lotus bed
    for x,z,s in((-1.55,-3.55,1.05),(1.55,-3.55,1.05),(-.98,-3.72,.80),(.98,-3.72,.80),(-.36,-3.80,.70),(.36,-3.80,.70)): lotus(rt,(x,-.78-.10*(abs(x)>1.3),z),s*.95,('#c23a6b','#e0668f','#f4a3b8','#fbd5da') if i%2==0 else ('#d0486a','#ee8073','#f8b49a','#fde0cc'))
    lm=mat('pad','#256b54'); lm2=mat('pad2','#3a8a68')
    for x,s in((-1.9,.5),(-1.25,.42),(-.68,.36),(0,.40),(.68,.36),(1.25,.42),(1.9,.5)): shape('pad',[[(s*math.cos(a)*1.15,s*.62*math.sin(a)) for a in[2*math.pi*(j+.5)/30 for j in range(29)]]],lm if x*10%2 else lm2,.012,.003,(x,-.66,-3.74),rt)
    if i in(0,2): peacock(rt,(-1.42,-.74,-2.72),.74,1); peacock(rt,(1.42,-.74,-2.72),.74,-1)
    if i==4:                                                                        # the wedding elephants wait on both sides
        EL=json.load(open(HERE+'/elephant.json')); ar=lambda c:abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(c,c[1:]+c[:1]))); big=max(EL,key=ar)
        for sg in(1,-1):
            e=empty('ele',(sg*1.13,-.74,-3.10),rt); e.scale=(-sg,1,1); shape('el0',EL,mat('elb','#0f5a5c',.55),.030,.003,(0,0,0),e,1.42); shape('el1',[big],mat('elg','#ffc65a',.45,.35,em=.18),.012,.001,(0,.026,0),e,1.42); ANIM.append(lambda t,e=e,sg=sg:setattr(e,'rotation_euler',(0,.012*math.sin(t*1.5+sg),0)))
    if i in(1,3):
        for sg in(1,-1): spray(rt,(sg*1.62,-.70,-3.2),1.15,sg*-.10,mat('lgreen','#2f6b4f'),8,-sg); spray(rt,(sg*1.40,-.72,-3.3),.80,sg*-.42,GOLD2,6,-sg)
    if i<N-1:                                                                         # painted double doors
        for sg in(1,-1):
            h=empty('hinge',(sg*1.60,.16,0),rt); w=1.60; dm=paper(P['door']); tn=mat('tone'+P['tone'],P['tone'],.7,bump=.15)
            shape('door',[rect(w/2,3.9,-sg*w/2,-.9)],dm,.07,.01,(0,0,0),h)
            for ins,r in((.085,.0065),(.125,.003)): stroke('dl',[(-sg*ins,-4.6),(-sg*ins,2.6),(-sg*(w-ins),2.6),(-sg*(w-ins),-4.6)],r,GOLD2,(0,-.042,0),h,False,cyc=True)
            for a in range(4):                                                      # tonal jaali of eight-petal flowers, quiet behind the words
                for b in range(15): cx,cz=-sg*(.30+a*.335),-4.3+b*.47+(.235 if a%2 else 0); shape('fl',[petal(.082,.036,2*math.pi*j/8,cx+.040*math.sin(2*math.pi*j/8),cz+.040*math.cos(2*math.pi*j/8),n=7) for j in range(8)],tn,.008,.0,(0,-.050,0),h)
            for b in(-1.9,-1.75): pass
            bpy.ops.mesh.primitive_torus_add(major_radius=.075,minor_radius=.011,major_segments=36,minor_segments=10); k_=bpy.context.object; k_.rotation_euler=(math.pi/2,0,0); k_.data.materials.append(GOLD); k_.parent=h; k_.location=(-sg*(w-.17),-.085,-2.78); [setattr(q,'use_smooth',True) for q in k_.data.polygons]
            t1=T[i+1]-MOVE; ANIM.append(lambda t,h=h,sg=sg,t1=t1:setattr(h,'rotation_euler',(0,0,-sg*math.radians(118)*ez((t-t1+.15)/1.25))))
    return rt
RM=[room(i) for i in range(N)]
for i in range(N):                                                                  # polished floor and soft light in each hall
    y0=i*GAPY; fm=bpy.data.meshes.new('floor'); fm.from_pydata([(-9,y0-8.8 if i else -12,-3.95),(9,y0-8.8 if i else -12,-3.95),(9,y0+.2,-3.95),(-9,y0+.2,-3.95)],[],[(0,1,2,3)]); fm.materials.append(mat('fl'+PAL[i]['lay'][0],PAL[i]['lay'][0],.16)); o=bpy.data.objects.new('floor',fm); COL.objects.link(o)
    if i:
        a=bpy.data.lights.new('hall','AREA'); a.size=4; a.energy=420; a.color=(1.,.88,.72); o=bpy.data.objects.new('hall',a); COL.objects.link(o); o.location=(0,y0-5.2,5.2); o.rotation_euler=(Vector((0,y0,.2))-o.location).to_track_quat('-Z','Y').to_euler(); ANIM.append(lambda t,a=a,y0=y0:setattr(a,'energy',420*(1-ez((CAM(t)[1]-(y0-10.8))/2.6))))
def halo(root,z,s):                                                                  # turning mandala of cut paper behind the lotus
    e=empty('halo',(0,-.02,z),root); 
    for n,r0,L,w,c,y in((24,.98,.30,.20,'#8a2134',.05),(24,.80,.27,.17,'#b8433a',.03),(16,.52,.34,.22,'#e39a3f',.01),(16,.30,.32,.20,'#c4552f',-.01)): ring_petals(n,r0*s,L*s,w*s,mat('h'+c,c,.8,bump=.15),y,e,.014,(.5 if n==24 and r0<.9 else 0))
    shape('hd',[circ(.74*s,n=80)],mat('hd','#5b1122',.8,bump=.15),.02,.004,(0,-.045,0),e); 
    for k in range(48): a=2*math.pi*k/48; shape('hb',[circ(.013*s,n=10)],GOLD,.012,.002,(1.02*s*math.sin(a),-.03,1.02*s*math.cos(a)),e)
    ch=list(e.children); t1=T[1]-MOVE-.35
    ANIM.append(lambda t:(setattr(e,'rotation_euler',(0,t*.10+2.2*ez((t-t1)/1.),0)),setattr(e,'scale',(max(.001,1-ez((t-t1)/.75)),)*3),[setattr(c,'hide_render',t>t1+.74) for c in ch])); return e
def satnam(root,z,t0,t1):                                                            # a white and gold lotus for the Satnam blessing
    e=empty('sat',(0,-.12,z-.30),root); a=lotus(e,(0,0,0),1.05,('#c98a2e','#e8b455','#f6dfae','#fffaf0')); ch=list(a.children)
    for k in range(9): r=math.radians(-64+k*16); stroke('ray',[(.80*math.sin(r),.80*math.cos(r)),(.93*math.sin(r),.93*math.cos(r))],.011,GOLD,(0,-.10,0),a,True); 
    ch=list(a.children)
    def f(t): k=ez((t-t0)/1.5); o=ez((t-t1)/.75); e.scale=(max(.001,(.7+.3*k)*(1-o)),)*3; [setattr(c,'hide_render',t>t1+.72) for c in ch]
    ANIM.append(f)
end=lambda i:T[i+1]-MOVE-.35 if i<N-1 else 99.
halo(RM[0],.55,1.10); satnam(RM[0],.55,.3,end(0))
text('p1',0,-1.20,RM[0],.6,end(0)); text('p1',1,-1.64,RM[0],1.2,end(0),2.36); text('p1',2,-1.92,RM[0],1.45,end(0),2.36)
def page(p,i,zs,t0,step,caps=()): [text(p,j,z,RM[i],T[i]+t0+step*j,end(i),caps[j] if j<len(caps) else 2.52) for j,z in enumerate(zs)]
def orn(root,z,i,t0,s=1.):                                                           # small lotus divider
    e=empty('orn',(0,-.28,z),root); [stroke('ol',bez((sg*.12,0),((sg*.30,.05),(sg*.42,-.05),(sg*.62,.0)),n=20),.006,GOLD,(0,0,0),e) for sg in(1,-1)]; [shape('op',[petal(.085,.045,math.radians(a),0,-.02)],GOLD,.01,.002,(0,-.002*k,0),e) for k,a in enumerate((-70,70,-35,35,0))]; [shape('od',[circ(.014,sg*.655,0,12)],GOLD,.01,.002,(0,0,0),e) for sg in(1,-1)]; ch=list(e.children)
    ANIM.append(lambda t:(setattr(e,'scale',(max(.001,s*ez((t-T[i]-t0)/.9)*(1-ez((t-end(i))/.4))),)*3),[setattr(c,'hide_render',t<T[i]+t0 or t>end(i)+.38) for c in ch]))
page('p2',1,(1.44,1.17,.90,.67,.02,-.57,-1.14,-1.80,-2.09),.1,.20,caps=(2.0,2.3,2.45,2.4)); orn(RM[1],.45,1,.9)
page('p3',2,(1.40,1.02,.80,.52,.30,.09,-.46,-.85,-1.07,-1.35,-1.57,-1.78),.1,.17,caps=(2.1,)); orn(RM[2],-.15,2,1.3,.8)
page('p4',3,(1.42,.86,.62,.30,.06,-.26,-.50,-.71,-1.03,-1.27,-1.48,-1.92,-2.14),.1,.17,caps=(1.95,)); orn(RM[3],1.12,3,.5); orn(RM[3],-1.70,3,2.4,.8)
page('p5',4,(1.40,.78,.47,.04,-.28,-.63,-.98,-1.34),.1,.24,caps=(1.84,)); orn(RM[4],1.09,4,.5)
# ------------------------------------------------ last page: moonlit lotus lake
def lake():
    r=RM[N-1]; y=0
    sk=bpy.data.meshes.new('sky'); sk.from_pydata([(-9,14,-9),(9,14,-9),(9,14,9),(-9,14,9)],[],[(0,1,2,3)]); sk.materials.append(mat('sky','#e8788a',1.,em=.55,col2='#101a45',span=(-1.0,3.5))); t=sk.materials[0].node_tree; x=next(n for n in t.nodes if n.type=='MIX'); f=next(n for n in t.nodes if n.type=='MAP_RANGE').outputs[0]
    for op,v in(('SUBTRACT',None),('POWER',2.4),('SUBTRACT',None)):                  # even dusk fade: the eye sees the mix, not the light
        n=t.nodes.new('ShaderNodeMath'); n.operation=op; k=0 if v else 1; n.inputs[1-k].default_value=v or 1.; t.links.new(f,n.inputs[k]); f=n.outputs[0]
    t.links.new(f,x.inputs[0]); o=bpy.data.objects.new('sky',sk); COL.objects.link(o); o.parent=r
    shape('moon',[circ(1.05,n=90)],mat('moon','#ffe9bf',.8,em=1.25),.03,.01,(0,12.5,.55),r); 
    for k in range(3): shape('mh',[circ(1.35+.32*k,n=90)],mat(f'mh{k}',('#8c4a78','#5d3a70','#3a2f64')[k],1.,em=.55),.01,.0,(0,12.9+.2*k,.55),r)
    for j in range(60):                                                              # four-point stars, twinkling, clear of the moon (same count of random draws keeps the petals' paths)
        q=[R.uniform(.5,1) for _ in range(4)]; x,z=R.uniform(-3.6,3.6),R.uniform(1.0,5.8); d=math.hypot(x,z-.55)
        if d<2.25 or z<1.7: continue
        if (abs(x)<2.45 and 3.4<z<4.45) or (abs(x)<3.1 and 2.4<z<3.7):                # no star behind the words: half of those rise into the dome
            if j%2: continue
            x,z=x*.42,4.55+(z-2.4)*.42
        l=.085*q[0]*(1.5 if q[1]>.88 else 1.); o=shape('star',[[((l if k%4==0 else l*.72 if k%2==0 else l*.17)*math.sin(k*math.pi/4),(l if k%4==0 else l*.72 if k%2==0 else l*.17)*math.cos(k*math.pi/4)) for k in range(8)]],mat('star','#fff0c8',1.,em=2.5),.004,0,(x,12.4,z),r)
        ANIM.append(lambda t,o=o,w=1.1+q[2]*2,f=q[3]*40:setattr(o,'scale',(.78+.22*math.sin(t*w+f),)*3))
    def skyline(z,c,y,seed,h):                                                       # palace domes
        q=random.Random(seed); P=[(-5,-6)]; x=-5.
        while x<5:
            w=q.uniform(.42,.80); H=z+q.uniform(.1,1.)*h; c_=x+w*.5; d=w*.30; e_=H+w*.22; P+=[(x,z),(x,H),(c_-d*.92,H),(c_-d*.92,e_),(c_-d*1.32,e_),(c_-d*1.05,e_+.05*w)]+[(c_-d*math.cos(a),e_+.05*w+d*1.02*math.sin(a)) for a in[math.pi*k/22 for k in range(1,11)]]+[(c_-.012,e_+.05*w+d*1.04),(c_,e_+.05*w+d*1.45),(c_+.012,e_+.05*w+d*1.04)]+[(c_-d*math.cos(a),e_+.05*w+d*1.02*math.sin(a)) for a in[math.pi*k/22 for k in range(12,22)]]+[(c_+d*1.05,e_+.05*w),(c_+d*1.32,e_),(c_+d*.92,e_),(c_+d*.92,H),(x+w,H),(x+w,z)]; x+=w+q.uniform(.02,.25)
        P+=[(5,z),(5,-6)]; shape('pal',[P],mat('pal'+c,c,.9,em=.10),.05,.008,(0,y,0),r)
    skyline(-.35,'#6a3a72',11.,4,.9); skyline(-.55,'#432a63',9.,9,.7)
    wm=bpy.data.meshes.new('water'); wm.from_pydata([(-9,-1,-3.9),(9,-1,-3.9),(9,12,-1.6),(-9,12,-1.6)],[],[(0,1,2,3)]); w=mat('water','#16305c',.12,.0,bump=.0); t=w.node_tree; n=t.nodes.new('ShaderNodeTexNoise'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.2,5,1); tc=t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],n.inputs['Vector']); n.inputs['Scale'].default_value=2.4; b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.25; b.inputs['Distance'].default_value=.05; t.links.new(n.outputs[0],b.inputs['Height']); p_=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED'); t.links.new(b.outputs[0],p_.inputs['Normal']); wm.materials.append(w); o=bpy.data.objects.new('water',wm); COL.objects.link(o); o.parent=r; ANIM.append(lambda t:setattr(mp.inputs['Location'],'default_value',(t*.10,t*.35,0)))
    wz=lambda y:-3.9+(y+1)/13*2.3
    for x,yy,s in((-1.15,1.2,.75),(1.2,1.6,.80),(.1,2.6,.62),(-1.9,3.6,.75),(1.9,4.2,.78),(-.8,5.2,.55),(.9,6.4,.55),(-2.4,7.,.7),(2.6,7.6,.7)):
        e=lotus(r,(x,yy,wz(yy)+.02),s); ANIM.append(lambda t,e=e,z=wz(yy)+.02,x=x:setattr(e,'location',(e.location.x,e.location.y,z+.02*math.sin(t*1.2+x*3)))); shape('pad',[[(s*.75*math.cos(a),s*.20*math.sin(a)) for a in[2*math.pi*(j+.5)/30 for j in range(29)]]],mat('pad','#256b54'),.01,.002,(x+.1,yy+.05,wz(yy)-.02),r)
    for x,yy in((-.45,1.0),(.62,1.9),(-1.55,2.5),(1.45,3.0),(-.2,3.9),(.55,5.2),(-1.3,6.2)):
        e=empty('diya',(x,yy,wz(yy)+.03),r); shape('dy',[bez((-.13,.05),((-.10,-.05),(.10,-.05),(.13,.05)),((.05,.03),(-.05,.03),(-.13,.05)),n=8)],mat('clay','#c4552f',.7),.10,.01,(0,0,0),e); fl=shape('fm',[petal(.15,.07,0,0,.04)],mat('flame','#ffd27a',.5,em=14.),.02,.004,(0,-.02,0),e); l=bpy.data.lights.new('dl','POINT'); l.energy=5; l.color=(1,.58,.25); l.shadow_soft_size=.05; q=bpy.data.objects.new('dl',l); COL.objects.link(q); q.parent=e; q.location=(0,-.12,.18)
        ANIM.append(lambda t,e=e,fl=fl,x=x,z=wz(yy)+.03:(setattr(e,'location',(x+.10*math.sin(t*.35+x*5),e.location.y,z+.015*math.sin(t*1.3+x*4))),setattr(fl,'scale',(1+.05*math.sin(t*9+x*7),1,1+.12*math.sin(t*7.3+x*11)))))
lake(); page('p6',5,(1.43,1.07,-.32,-.55,-.76,-.97),.5,.36,caps=(1.60,2.10))
# ------------------------------------------------ falling petals and gold dust
PT=[shape('pet0',[petal(.085,.06,0,tip=.8)],mat('pp'+c,c,.7),.002,.0,(0,-99,0)) for c in('#e2557a','#f7b52c','#f4a3b8','#f08a1d')]
for k in range(90):
    o=bpy.data.objects.new('pet',PT[k%4].data); COL.objects.link(o); a=[R.random() for _ in range(9)]; sc=.55+.6*a[7]
    def f(t,o=o,a=a,sc=sc):
        cy=CAM(t)[1]; u=(a[1]+t*(.045+.05*a[2]))%1.; y=cy+1.7+a[3]*5.4; h=.5*(y-cy)*.92+.6; sx=(a[0]-.5)*2; sx=math.copysign(.62+.42*abs(sx),sx) if y<cy+7.6 else sx; o.location=(sx*h*.62+.16*math.sin(t*(.8+a[4])+a[5]*6),y,h*1.05-2.1*h*u); o.rotation_euler=(t*(1+a[4]*2)+a[5]*6,t*(.7+a[6])+a[1]*6,a[2]*6); o.scale=(sc,)*3
    ANIM.append(f)
def CAM(t):
    y=-8.
    for i in range(N-1): y+=GAPY*ez((t-(T[i+1]-MOVE+.25))/MOVE)
    return (.05*math.sin(t*.45),y+.30*math.sin(min(1,t/T[-1])*math.pi)*0+.22*min(1,1)*(sum(((t-a)/(b-a))*(a<=t<b) for a,b in zip(T,T[1:]))-.5)*1.4,.04*math.sin(t*.38+1))
# ------------------------------------------------ light, camera, render
def area(n,l,tg,s,e,c,par=None): a=bpy.data.lights.new(n,'AREA'); a.size=s; a.energy=e; a.color=c; o=bpy.data.objects.new(n,a); COL.objects.link(o); o.parent=par; o.location=l; o.rotation_euler=(Vector(tg)-Vector(l)).to_track_quat('-Z','Y').to_euler(); return o
rig=empty('rig'); area('key',(-3.2,1.2,4.4),(0,8,.3),1.4,620,(1.,.86,.70),rig); area('fill',(3.6,.6,-1.2),(0,8,0),3.,150,(.80,.72,1.),rig); area('front',(0,-.6,.6),(0,8,0),2.4,130,(1.,.93,.84),rig); sw=area('sweep',(0,4.6,2.6),(0,8,0),.7,90,(1.,.90,.66),rig)
ANIM.append(lambda t:(setattr(rig,'location',(0,CAM(t)[1],0)),setattr(sw,'location',(3.4*math.sin(t*.9),4.8,2.2+.8*math.sin(t*.5)))))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; t=w.node_tree; bg=next(n for n in t.nodes if n.type=='BACKGROUND'); tc=t.nodes.new('ShaderNodeTexCoord'); wv=t.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value=1.1; wv.inputs['Distortion'].default_value=3.; t.links.new(tc.outputs['Generated'],wv.inputs['Vector']); cr=t.nodes.new('ShaderNodeValToRGB'); t.links.new(wv.outputs[0],cr.inputs[0]); E=cr.color_ramp.elements; E[0].position=.35; E[0].color=(.10,.055,.045,1); E[1].position=.95; E[1].color=(1.7,1.25,.75,1); t.links.new(cr.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.55
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('cam',cam); COL.objects.link(co); S.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.lens=40; cam.clip_start=.03; cam.clip_end=80; cam.dof.use_dof=True; cam.dof.aperture_fstop=1.8; cam.dof.aperture_blades=8
def focus(t):
    x,y,z=CAM(t); i=max(0,min(N-1,int(math.floor((y+8.6+GAPY*.42)/GAPY)))); f=i*GAPY-.3-y; return max(3.2,f)
ANIM.append(lambda t:(setattr(co,'location',CAM(t)),setattr(co,'rotation_euler',(math.pi/2,0,0)),setattr(cam.dof,'focus_distance',focus(t))))
def setf(t): [f(t) for f in ANIM]
pc=float(A[3]) if len(A)>3 else 50; sp=int(A[4]) if len(A)>4 else 16; S.render.engine='BLENDER_EEVEE'; S.eevee.taa_render_samples=sp; S.render.resolution_x,S.render.resolution_y=1080,1920; S.render.resolution_percentage=int(pc); S.render.fps=FPS; S.eevee.use_raytracing=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.25; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGB'
if hasattr(S.eevee,'use_shadows'): S.eevee.use_shadows=True
print('BUILT',len(COL.objects)); import time
if MODE=='still':
    for x in A[2].split(','): t0=time.time(); setf(float(x)); S.render.filepath=f'{OUT}_{float(x):05.1f}.png'; bpy.ops.render.render(write_still=True); print('STILL',x,round(time.time()-t0,1),flush=True)
else:
    a,b,st=int(A[5]),int(A[6]),int(A[7]) if len(A)>7 else 1; os.makedirs(OUT,exist_ok=True)
    for f in range(a,b+1,st):
        p=f'{OUT}/f_{f:04d}.png'
        if os.path.exists(p): continue
        setf((f-1)/FPS); S.render.filepath=p; bpy.ops.render.render(write_still=True)
        if f%50<st: print('F',f,flush=True)
