"""Automatic film check. python qa.py film.mp4 [report.json] -> PASS/FAIL per rule, with the times to look at, plus a contact sheet."""
import sys,json,subprocess,numpy as np,cv2,re
F=sys.argv[1]; J=sys.argv[2] if len(sys.argv)>2 else F+'.qa.json'
pr=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',F])); v=next(s for s in pr['streams'] if s['codec_type']=='video'); a=[s for s in pr['streams'] if s['codec_type']=='audio']
W,H=v['width'],v['height']; fps=eval(v['avg_frame_rate']); dur=float(pr['format']['duration']); w,h=(432,768) if H>W else (768,432)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-i',F,'-vf',f'scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE); fr=[]
while len(b:=p.stdout.read(w*h))==w*h: fr.append(np.frombuffer(b,np.uint8).reshape(h,w).astype(np.float32))
n=len(fr); T=lambda i:round(i/fps,2); lum=np.array([f.mean() for f in fr]); d=np.array([0]+[np.abs(fr[i]-fr[i-1]).mean() for i in range(1,n)]); R={}; DIP=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else []; dip=lambda i:any(abs(i/fps-x)<.75 for x in DIP) # wanted dips through black
def rule(k,ok,val,need,at=[]): R[k]=dict(ok=bool(ok),value=val,need=need,at=at[:12])
rule('size',(W,H) in((1080,1920),(1920,1080)),f'{W}x{H}','1080p'); rule('fps',fps>=29.9,fps,'>=30'); rule('codec',v['codec_name']=='h264' and v['pix_fmt']=='yuv420p',v['codec_name']+' '+v['pix_fmt'],'h264 yuv420p plays on every phone')
blk=[T(i) for i in range(int(.8*fps),n-int(.9*fps)) if lum[i]<6 and not dip(i)]; rule('no black gaps',not blk,len(blk),'0 dark frames inside the film',blk)
fz=[T(i) for i in range(2,n-int(1.*fps)) if d[i]<.02 and lum[i]>8]; rule('no frozen frames',len(fz)<4,len(fz),'<4',fz)
med=np.array([np.median(d[max(0,i-9):i+10]) for i in range(n)]); cut=[i for i in range(2,n) if d[i]>14]; sp=[T(i) for i in range(4,n-4) if d[i]>3.2*med[i]+.9 and not dip(i) and not any(abs(i-c)<3 for c in cut)]; rule('no jumps',not sp,len(sp),'0 sudden pops outside cuts',sp)
fl=np.abs(lum[2:]-2*lum[1:-1]+lum[:-2]); bad=[T(i+1) for i in np.where(fl>2.2)[0] if 1.05*fps<i+1<n-1.05*fps and not dip(i+1) and not any(abs(i+1-c)<3 for c in cut)]; rule('no flicker',not bad,round(float(max(fl[i] for i in range(int(1.05*fps),n-int(1.05*fps)-2) if not dip(i+1))),2),'brightness jitter <2.2',bad)
# speed of the picture itself: camera moves must be even
sh=[]; pan=[]
for i in range(1,n,3):
    q=cv2.phaseCorrelate(fr[i-1][::2,::2],fr[i][::2,::2])[0]; pan.append(q)
pan=np.array(pan); jerk=np.abs(np.diff(pan,axis=0)).max(1); jb=[T(3*i+1) for i in np.where(jerk>1.6)[0] if not dip(3*i+1) and not any(abs(3*i+1-c)<8 for c in cut)]; rule('smooth camera',len(jb)<=2,round(float(np.percentile(jerk,99)),2),'<=2 uneven steps',jb)
st=[]
for i in range(int(fps),n-int(fps),int(fps*1.5)):
    raw=subprocess.check_output(['ffmpeg','-loglevel','error','-ss',str(i/fps),'-i',F,'-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-']); st.append((i,np.frombuffer(raw,np.uint8).reshape(H,W,3)))
sharp=[(T(i),round(float(np.percentile(np.abs(cv2.Laplacian(cv2.GaussianBlur(cv2.cvtColor(s,cv2.COLOR_BGR2GRAY),(0,0),.8).astype(np.float32),cv2.CV_32F)),99.5)),1)) for i,s in st]; soft=[t for t,x in sharp if x<9]; rule('sharp',len(soft)<=1,min(x for _,x in sharp),'fine detail in every still',soft)
hi=[(T(i),round(float((s.min(2)>=252).mean()*100),2)) for i,s in st]; rule('highlights kept',max(x for _,x in hi)<2.5,max(x for _,x in hi),'<2.5% pure white',[t for t,x in hi if x>=2.5])
con=[(T(i),round(float(np.percentile(g:=cv2.cvtColor(s,cv2.COLOR_BGR2GRAY),97)-np.percentile(g,3)),0)) for i,s in st]; rule('rich contrast',min(x for _,x in con)>75,min(x for _,x in con),'>75 between dark and light',[t for t,x in con if x<=75])
band=[]
for i,s in st: g=cv2.GaussianBlur(s.astype(np.float32).mean(2),(0,0),1.2); m=s.astype(np.float32).mean(2)-g; band.append(round(float(m.std()),2))
rule('no banding',min(band)>.35,min(band),'a little grain in smooth areas')
if a:
    e=subprocess.run(['ffmpeg','-hide_banner','-i',F,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]); P=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1]); rule('music level',-21<=I<=-15 and P<=-.8,f'{I} LUFS, peak {P}','calm, never loud')
rule('sound track',bool(a),len(a),'1'); rule('length',15<=dur<=60,round(dur,1),'15 to 60 s')
c=5; k=len(st); tw=240 if H>W else 380; th=tw*H//W; S=np.zeros((((k-1)//c+1)*(th+4),c*(tw+4),3),np.uint8)
for j,(i,s) in enumerate(st): y,x=j//c*(th+4),j%c*(tw+4); S[y:y+th,x:x+tw]=cv2.resize(s,(tw,th),interpolation=cv2.INTER_AREA); cv2.putText(S,f'{T(i)}s',(x+6,y+18),0,.5,(255,255,255),1,cv2.LINE_AA)
cv2.imwrite(J.replace('.json','.jpg'),S); R['verdict']='PASS' if all(q['ok'] for q in R.values()) else 'FAIL'; json.dump(R,open(J,'w'),indent=1)
for k_,q in R.items(): print(k_,q if isinstance(q,str) else f"{'ok  ' if q['ok'] else 'FAIL'} {q['value']} (need {q['need']}) {q['at'] if not q['ok'] else ''}")
