# own original score "Out Here", D major, 100 bpm. Written note by note, played with the FluidR3 General MIDI instruments (one stem per family)
import mido,subprocess,random
from mido import Message as M
B=.6; random.seed(4); ST={}
def n(st,p,t,d,v): ST.setdefault(st,[]).append((t+random.uniform(0,.008),p,d,max(1,min(127,int(v+random.uniform(-4,4))))))
PROG={'gtr':25,'pno':0,'str':48,'cel':42,'bas':32,'drm':None,'fid':40,'hrn':60,'trm':44}
CH={'D':(38,(50,57,62,66,69)),'A':(37,(49,57,61,64,69)),'Bm':(35,(47,54,59,62,66)),'G':(31,(43,55,59,62,67)),'Em':(40,(52,55,59,64,67)),'As':(33,(45,57,62,64,69))}
def pick(c,t0,bars4,v,pat=(0,2,3,1,4,2,3,1)):
    r,ch=CH[c]
    for j in range(bars4*2): n('gtr',ch[pat[j%8]],t0+j*B/2,B*1.8,v+(8 if j%4==0 else 0))
# 0-6: fingerpicked guitar and a heartbeat
for k,c in enumerate(['D','A','Bm']): pick(c,k*2.4 if k<2 else 4.8,4 if k<2 else 2,78+4*k); n('bas',CH[c][0],k*2.4,2.2 if k<2 else 1.2,62+6*k)
n('cel',50,2.4,2.3,48); n('cel',54,4.8,1.3,60)
for t in (0,2.4,4.8): n('drm',36,t,.1,58)
# 6-10.3: held breath, tremolo rises while the net opens, silence just before the water
pick('G',6,4,72); n('bas',31,6,2.3,60)
for p,v in ((55,46),(59,46),(62,50)): n('trm',p,7.2,2.95,v)
for p in (67,71,74): n('trm',p,8.7,1.45,64)
for j in range(6): n('drm',41,8.6+j*.3-j*j*.006,.1,34+9*j)
# 10.3: the net lands. Title chord
for p in (26,38): n('bas',p,10.5,2.2,100)
for p in (50,57,62,66,69,74): n('str',p,10.5,2.3,92)
for p in (50,57,62): n('hrn',p,10.5,2.1,84)
for p in (38,50,62,69,74,78): n('pno',p,10.5,3,96)
n('drm',36,10.5,.3,120); n('drm',41,10.5,.3,118); n('drm',49,10.5,2,80)
# 12.6-18: only a few piano drops over the water
for t,p,v in ((12.9,78,58),(14.1,74,50),(15.3,69,54),(17.1,66,44)): n('pno',p,t,2.4,v)
n('str',57,15.0,2.9,26)
# 18-21: build
for j in range(10):
    for p in ((50,57) if j<4 else (50,57,62) if j<8 else (55,62,67)): n('gtr',p,18+j*.3,.25,62+5*j)
    n('drm',41,18+j*.3,.1,40+7*j)
    if j>5: n('drm',38,18+j*.3+.15,.05,36+6*j)
for p,v in ((50,58),(57,58),(62,66)): n('trm',p,18,2.9,v)
for p in (69,74): n('str',p,19.2,1.75,74)
n('bas',33,19.2,1.7,84)
# 21-27: the whole day at once
TH=[(74,1),(76,.5),(78,1),(81,1.5),(79,.5),(78,.5),(76,1),(74,.5),(76,.5),(78,1.5),(76,.5),(74,1)]
t=21.0
for p,l in TH:
    if t<26.9: n('fid',p,t,l*B*.95,98); n('str',p-12,t,l*B*.95,76); t+=l*B
for k,c in enumerate(['D','A','Bm','G','D']):
    t=21+k*1.2; r,ch=CH[c]
    for j in range(4):
        for m,p in enumerate(ch): n('gtr',p,t+j*.3+m*.008,.28,100 if j in(0,3) else 76)
        n('bas',r if j!=3 else r+12,t+j*.3,.27,104)
        n('drm',70,t+j*.3,.05,64); n('drm',70,t+j*.3+.15,.05,40)
    for p in ch[1:4]: n('str',p,t,1.15,82)
    n('hrn',ch[2],t,1.1,70)
    n('drm',36,t,.1,118); n('drm',36,t+.75,.1,92); n('drm',38,t+.6,.1,104); n('drm',39,t+.6,.1,58)
n('drm',49,21,2,104); n('drm',41,26.4,.1,104);n('drm',43,26.7,.1,108)
# 27-29.4: lands on the catch, rings out
for p in (38,50,57,62,66,74): n('pno',p,27,2.6,98); 
for p in (50,57,62,66): n('str',p,27,2.3,86)
for p in (50,57,62,66,69): n('gtr',p,27.0+(p-50)*.002,2.2,100)
n('bas',26,27,2.3,104); n('drm',36,27,.2,118); n('drm',49,27,2,84)
for t,p in ((28.2,81),(28.5,78),(28.8,76),(29.1,74)): n('pno',p,t,.9,70)
# 29.4-36.6 home
for k,(c,l) in enumerate((('G',2.4),('A',1.8),('Bm',1.5),('G',1.5),('D',5.4))):
    t=[29.4,31.8,33.6,35.1,36.6][k]; r,ch=CH[c]
    n('bas',r,t,l*.96,72)
    for p in ch[1:]: n('str',p,t,l*.97,54+4*k)
    for j in range(int(min(l,3.6)/.3)): n('gtr',ch[(0,2,3,1,4,2,3,1)[j%8]],t+j*.3,1.1,70)
t=29.4
for p,l in ((74,1.5),(71,.5),(67,1),(69,1),(73,1.5),(69,1.5),(74,1.5),(76,.5),(78,2),(76,1),(74,2)):
    if t<36.5: n('cel',p-12,t,l*B*.97,82); t+=l*B
for p in (50,57,62,66,69,74,81): n('pno',p,36.6+(p-50)*.004,4.5,78)
n('bas',26,36.6,4.2,80); n('drm',36,36.6,.2,74)
for t,p in ((38.4,78),(39.0,76),(39.6,74)): n('pno',p,t,2,58)
def rend(st,ev):
    f=mido.MidiFile(ticks_per_beat=480);tr=mido.MidiTrack();f.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=500000)); c=9 if st=='drm' else 0; q=[]
    if st!='drm': q.append((0,0,M('program_change',channel=0,program=PROG[st])))
    q+= [(0,1,M('control_change',channel=c,control=91,value=0)),(0,1,M('control_change',channel=c,control=93,value=0))]
    for t,p,d,v in ev: q+=[(t,3,M('note_on',channel=c,note=p,velocity=v)),(t+d,2,M('note_off',channel=c,note=p))]
    k=0
    for t,_,m in sorted(q,key=lambda e:(e[0],e[1])): x=round(t*960);m.time=x-k;k=x;tr.append(m)
    f.save(f'a/{st}.mid'); subprocess.run(f'fluidsynth -ni -g .5 -r 48000 -F a/{st}.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 a/{st}.mid',shell=True,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for s,e in ST.items(): rend(s,e)
print({s:len(e) for s,e in ST.items()})
