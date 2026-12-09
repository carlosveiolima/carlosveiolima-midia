import json,subprocess,sys,numpy as np,soundfile as sf
sys.path.insert(0,'/home/claude/carlosveiolima-midia/tools/video'); import layout
D='/home/claude/croma'; O=D+'/w'
def run(a): subprocess.run(['ffmpeg','-threads','2','-v','error','-y']+a,check=True)
W=json.load(open(D+'/vo.json'))
FIX={8:'stout',39:'Croma.',43:'stouts',64:None,90:'',91:'avelã,',97:'bourbon',98:'county.',103:'Fudge,',28:'inclui,',54:'base,',55:'que',57:'eles'}
SEG=[(0,9),(14,61),(65,79),(81,99),(101,132)]
# split at gaps > .45
segs=[]
for a,b in SEG:
    s=a
    for i in range(a,b):
        if W[i+1][1]-W[i][2]>0.45: segs.append((s,i)); s=i+1
    segs.append((s,b))
x,sr=sf.read(D+'/vo.wav')
def valley(t0,t1):
    i0,i1=int(t0*sr),int(t1*sr)
    if i1-i0<400: return (t0+t1)/2
    e=np.convolve(x[i0:i1]**2,np.ones(320)/320,'same'); return t0+np.argmin(e)/sr
cuts=[];words=[];t=0.0
for a,b in segs:
    pe=W[a-1][2] if a>0 else 0; ns=W[b+1][1] if b+1<len(W) else W[b][2]+0.4
    s=valley(max(pe,W[a][1]-0.3),W[a][1]-0.02) if W[a][1]-pe>0.06 else W[a][1]-0.02
    e=valley(W[b][2]+0.02,min(ns,W[b][2]+0.35)) if ns-W[b][2]>0.06 else W[b][2]+0.02
    cuts.append((s,e))
    for i in range(a,b+1):
        tx=FIX.get(i,W[i][0])
        if tx: words.append((tx,t+W[i][1]-s,t+W[i][2]-s,i))
    t+=e-s
VO=t
fl=';'.join(f"[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={e-s-0.02:.3f}:d=0.02[c{k}]" for k,(s,e) in enumerate(cuts))
fl+=';'+''.join(f'[c{k}]' for k in range(len(cuts)))+f'concat=n={len(cuts)}:v=0:a=1,highpass=f=80,afftdn=nr=10:nf=-40,acompressor=threshold=-20dB:ratio=3[vo]'
run(['-i',D+'/in/vo.m4a','-filter_complex',fl,'-map','[vo]','-ar','48000','-ac','2',O+'/vo_edit.wav'])
json.dump(words,open(O+'/words.json','w'),ensure_ascii=False)
AT={w[3]:w[1] for w in words}
TAIL=2.8; TOT=VO+TAIL
# seções de vídeo
t1=AT[33]-0.1; t2=AT[65]-0.1; t3=AT[99]-0.1
print('VO',round(VO,2),'secs',round(t1,2),round(t2,2),round(t3,2))
VF="crop=ih*9/16:ih,scale=1080:1920,hqdn3d=2:1.5:4:3,curves=all='0/0 0.2/0.27 0.5/0.6 0.85/0.9 1/1',eq=gamma=1.04:contrast=1.06:saturation=1.08,unsharp=5:5:0.8,fps=30"
P=[]
def piece(name,src,ss,dur,speed=1.0,z=1.0):
    zf=f",scale={int(1080*z)//2*2}:{int(1920*z)//2*2},crop=1080:1920" if z>1 else ''
    run(['-ss',str(ss),'-t',f'{dur*speed:.3f}','-i',f'{D}/in/{src}.mp4','-an','-vf',f'{VF},setpts=PTS/{speed}{zf},trim=duration={dur:.3f}','-c:v','libx264','-preset','veryfast','-crf','17',f'{O}/{name}.mkv']); P.append(f'{O}/{name}.mkv')
def still(name,src,ts,dur,z0=1.0,z1=1.10):
    run(['-ss',str(ts),'-i',f'{D}/in/{src}.mp4','-frames:v','1','-vf',VF.replace(',fps=30',''),f'{O}/{name}.png'])
    n=int(dur*30)
    run(['-loop','1','-i',f'{O}/{name}.png','-vf',f"scale=2160:3840,zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps=30",'-frames:v',str(n),'-c:v','libx264','-preset','veryfast','-crf','17',f'{O}/{name}.mkv']); P.append(f'{O}/{name}.mkv')
# S1: EAP tirando (0..t1) ; S2 (t1..t2)
d1=t1; piece('p1','a',0.3,min(d1,17.0))
if d1>17.0: still('p1b','a',16.8,d1-17.0)
d2=t2-t1; s2=17.5
if d2<=21.5: piece('p2','a',s2,d2,z=1.07)
else: piece('p2','a',s2,21.5,z=1.07); still('p2b','a',38.5,d2-21.5)
# S3 Woodworks: b em câmera lenta + still
d3=t3-t2; slow=min(d3,10.8)
piece('p3','b',0.0,slow,speed=0.5)
if d3>slow: still('p3b','b',5.3,d3-slow,1.0,1.12)
# S4 Chocolate Fudge: copo no EAP
d4=TOT-t3; c=min(d4,8.0)
piece('p4','a',33.6,c,speed=0.7,z=1.07)
if d4>c: still('p4b','a',39.0,d4-c,1.0,1.10)
open(O+'/list.txt','w').write(''.join(f"file '{p}'\n" for p in P))
run(['-f','concat','-safe','0','-i',O+'/list.txt','-c','copy',O+'/v.mkv'])
# ambiente do bar baixinho por baixo
run(['-ss','0.3','-i',D+'/in/a.mp4','-vn','-af',f'aloop=loop=-1:size=2e9,atrim=0:{TOT:.3f},volume=0.10,aresample=48000','-ac','2','-t',f'{TOT:.3f}',O+'/amb.wav'])
run(['-i',O+'/v.mkv','-i',O+'/vo_edit.wav','-i',O+'/amb.wav','-filter_complex','[1:a]apad[v1];[v1][2:a]amix=inputs=2:duration=longest:normalize=0[m]','-map','0:v','-map','[m]','-t',f'{TOT:.3f}','-c:v','copy','-c:a','aac','-b:a','192k',O+'/base.mp4'])
json.dump({'TOT':TOT,'VO':VO,'AT':{str(k):v for k,v in AT.items()}},open(O+'/tl.json','w'))
print('TOT',round(TOT,2))
