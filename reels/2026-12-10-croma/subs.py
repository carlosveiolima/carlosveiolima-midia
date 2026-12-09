import json,sys,subprocess
sys.path.insert(0,'/home/claude/carlosveiolima-midia/tools/video'); import layout
O='/home/claude/croma/w'
T=json.load(open(O+'/tl.json')); TOT=T['TOT']; VO=T['VO']; AT={int(k):v for k,v in T['AT'].items()}
words=json.load(open(O+'/words.json'))
fmt=lambda x:f"0:{int(x//60):02d}:{x%60:05.2f}"
ev=[];blocks=[];LY=1150
def card(a,b,t1,t2='',st='Hook',fs1=62,fs2=48):
    n1=t1.count('\\N')+1; h1=int(fs1*1.22*n1)+48
    pop='\\t(0,140,\\fscx108\\fscy108)\\t(140,260,\\fscx100\\fscy100)'
    ev.append(f"Dialogue: 3,{fmt(a)},{fmt(b)},{st},,0,0,0,,{{\\an8\\move(640,{LY},540,{LY},0,220)\\fs{fs1}\\fad(120,140){pop}}}{t1}")
    if t2: ev.append(f"Dialogue: 3,{fmt(a+0.22)},{fmt(b)},QG,,0,0,0,,{{\\an8\\move(440,{LY+h1+10},540,{LY+h1+10},0,220)\\fs{fs2}\\fad(120,140)}}{t2}")
    blocks.append((a-0.05,b+0.05))
card(0,3.3,'UMA BASE BOA RENDE\\NVÁRIAS STOUTS','E A CROMA FAZ ISSO BEM',fs1=60,fs2=50)
for i,d,t1,t2,st in [(26,4.0,'REPLICA · BLENDA','ADJUNTOS · BARRIL','Hook'),(46,2.8,'STOUTS DE 12%','A MESMA BASE','Hook'),
  (72,3.0,'WOODWORKS 33','BARREL AGED · AVELÃ','Good'),(97,min(2.6,AT[102]-AT[97]-0.25),'PERFIL BOURBON\\NCOUNTY','','Hook'),
  (102,3.2,'THREE LITTLE BIRDS\\NCHOCOLATE FUDGE','COCO · CHOCOLATE · NIBS','Good'),(125,2.4,'ENVELHECIDA ×\\NNÃO ENVELHECIDA','','Bad')]:
    a=AT[i]; card(a,a+d,t1,t2,st)
card(3.45,min(AT[26]-0.15,3.45+3.2),'É COMUM NO MERCADO','MUITA CERVEJARIA FAZ ASSIM','Good')
q0=VO-0.6; card(q0,TOT,'QUAL ADJUNTO VOCÊ\\NQUER NA PRÓXIMA?','COMENTA STOUT',st='Q',fs1=56,fs2=50)
KEYS={'stout','croma.','12%','woodworks,','avelã,','bourbon','county.','fudge,','coco,','envelhecida','envelhecida.','adjuntos','adjuntos.'}
GOLD='&H70BAE2&'
ch=layout.caption_chunks([(w[0],w[1]) for w in words])
for ci,c in enumerate(ch):
    cend=ch[ci+1][0][1] if ci+1<len(ch) else c[-1][1]+0.8
    cend=min(cend,c[-1][1]+1.2); cs,ce=c[0][1],cend; skip=False
    for x,y in blocks:
        if cs<y and ce>x:
            if x<=cs: cs=max(cs,y)
            elif y>=ce: ce=min(ce,x)
            else: skip=True
    if skip or ce-cs<0.6: continue
    for j,w in enumerate(c):
        s=cs if j==0 else max(w[1],cs); e=min(c[j+1][1] if j+1<len(c) else cend,ce)
        if e-s<0.05: continue
        parts=[]
        for jj,x in enumerate(c):
            tx=x[0].upper().rstrip(',')
            if jj==j:
                sc=130 if x[0].lower() in KEYS else 116
                parts.append(f"{{\\c{GOLD}\\t(0,90,\\fscx{sc+8}\\fscy{sc+8})\\t(90,170,\\fscx{sc}\\fscy{sc})}}{tx}{{\\c&HFFFFFF&\\fscx100\\fscy100}}")
            else: parts.append(tx)
        ev.append(f"Dialogue: 1,{fmt(s)},{fmt(e)},Cap,,0,0,0,,{{\\an5\\pos(540,1300)}}{' '.join(parts)}")
HEAD=open('/home/claude/carlosveiolima-midia/tools/video/head.ass').read()
BAD='Style: Bad,Inter ExtraBold,94,&H00FFFFFF,&H00FFFFFF,&H002A2AB8,&H002A2AB8,0,0,0,0,100,100,0,0,3,24,0,8,70,70,170,1'
GOOD='Style: Good,Inter ExtraBold,94,&H00FFFFFF,&H00FFFFFF,&H00347A1E,&H00347A1E,0,0,0,0,100,100,0,0,3,24,0,8,70,70,170,1'
HEAD=HEAD.replace('\n[Events]','\n'+BAD+'\n'+GOOD+'\n\n[Events]',1)
open(O+'/legendas.ass','w').write(HEAD+'\n'.join(ev)+'\n')
# whoosh nos cards
starts=[float(l.split(',')[1].split(':')[1])*60+float(l.split(',')[1].split(':')[2]) for l in ev if l.startswith('Dialogue: 3') and ',QG,' not in l][1:]
subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','anoisesrc=d=0.42:c=pink:a=0.5','-af','highpass=f=700,lowpass=f=6000,afade=t=in:d=0.18,afade=t=out:st=0.2:d=0.22,volume=0.22,aresample=48000','-ac','2',O+'/wh.wav'],check=True)
inp=['-i',O+'/base.mp4']; fc=['[0:v]ass='+O+'/legendas.ass[v]']; mix=['[0:a]']
for k,a in enumerate(starts):
    inp+=['-i',O+'/wh.wav']; d=int(max(0,a-0.12)*1000); fc.append(f'[{k+1}:a]adelay={d}|{d}[w{k}]'); mix.append(f'[w{k}]')
fc.append(''.join(mix)+f'amix=inputs={len(mix)}:duration=first:normalize=0,loudnorm=I=-14:TP=-2:LRA=9,alimiter=limit=0.84:level=false[a]')
subprocess.run(['ffmpeg','-threads','2','-v','error','-y']+inp+['-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-c:v','libx264','-preset','medium','-crf','19','-maxrate','6M','-bufsize','12M','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',O+'/final.mp4'],check=True)
print('ok',len(starts))
