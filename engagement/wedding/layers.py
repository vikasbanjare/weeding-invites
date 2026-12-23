"""Packs the masked cut-outs from shorts/art into light web layers: art/layers/<m|w>_<scene>/ and layers.js"""
import json,os,re,glob
from PIL import Image
J={};tot=0
for d in sorted(glob.glob('shorts/art/[mw]_*')):
    n=os.path.basename(d); m=json.load(open(d+'/map.json')) if os.path.exists(d+'/map.json') else None
    if not isinstance(m,dict): 
        s=open('shorts/maps.js').read(); m=json.JSONDecoder().raw_decode(s[s.index('MAPS=')+5:])[0][n]
    # approved phone pictures carry 420 of 2340 px of extra sky above the cut-out artwork
    W,H=m['w'],m['h']; P=n[0]=='m'; k=(1080/W) if P else (1900/W); T,HH=(420,2340) if P else (0,round(H*k)); o=f'art/layers/{n}'; os.makedirs(o,exist_ok=True); [os.remove(p) for p in glob.glob(o+'/*')]
    bg=Image.open(d+'/bg.jpg').convert('RGB').resize((round(W*k),round(H*k)),Image.LANCZOS); L=[]
    keep=('garL','garR') if n=='m_haldi' else () # these run on into the extra sky, so they stay in the painting
    for nm,x,y,w,h,fx,fy,z in m['o']:
        im=Image.open(f'{d}/{nm}.webp').convert('RGBA').resize((max(1,round(w*k)),max(1,round(h*k))),Image.LANCZOS)
        if nm in keep: bg.paste(im,(round(x*k),round(y*k)),im); continue
        im.save(f'{o}/{nm}.webp',quality=82,method=6); L.append([nm]+[round(q,3) for q in(x/W*100,(y*k+T)/HH*100,w/W*100,h*k/HH*100,(fx-x)/w*100,(fy-y)/h*100,z)])
    if P: full=Image.open(f'art/paint/{n[2:]}-m.webp').convert('RGB').crop((0,0,1080,2340)); full.paste(bg,(0,T)); top=Image.open(f'art/paint/{n[2:]}-m.webp').convert('RGB').crop((0,0,1080,T+24)); mk=Image.linear_gradient('L').rotate(180).resize((1080,24)); a=Image.new('L',(1080,T+24),255); a.paste(mk,(0,T)); full.paste(top,(0,0),a); bg=full
    bg.save(o+'/bg.webp',quality=80,method=6)
    s=sum(os.path.getsize(p) for p in glob.glob(o+'/*')); tot+=s; J[n]=L; print(n,len(L),s//1024,'KB',[q[0] for q in L])
open('layers.js','w').write('/* layer: [file, left%, top%, width%, height%, foot x% , foot y%, order] */\nconst LAYERS='+json.dumps(J,separators=(',',':'))+';\n'); print(tot//1024)
