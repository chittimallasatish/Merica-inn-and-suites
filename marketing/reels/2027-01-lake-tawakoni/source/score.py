# Four own original scores. General MIDI instruments from the FluidR3 soundfont.
import mido,subprocess
from mido import Message as M
from spec import R
def make(name,bpm,prog,vol,write,rev=50,gain=.6):
    ev=[];B=60/bpm
    for c,p in prog.items():ev.append((0,M('program_change',channel=c,program=p)))
    for c,v in vol.items():ev.extend([(0,M('control_change',channel=c,control=7,value=v)),(0,M('control_change',channel=c,control=91,value=rev if c!=9 else 30))])
    def n(c,p,t,d,v=84):
        ev.append((t,M('note_on',channel=c,note=p,velocity=max(1,min(127,int(v))))));ev.append((t+d,M('note_off',channel=c,note=p)))
    def mel(c,t,notes,v=88,leg=.9):
        for p,l in notes:
            if p:n(c,p,t,l*B*leg,v)
            t+=l*B
    write(n,mel,B,R[name]['cut'])
    f=mido.MidiFile(ticks_per_beat=480);tr=mido.MidiTrack();f.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=500000));k=0
    for t,m in sorted(ev,key=lambda e:(e[0],e[1].type!='program_change',e[1].type!='control_change',e[1].type=='note_on')):
        x=round(t*960);m.time=x-k;k=x;tr.append(m)
    f.save(f'a/{name}.mid');subprocess.run(f'fluidsynth -ni -g {gain} -r 48000 -F a/{name}.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 a/{name}.mid',shell=True,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
G=(43,(55,59,62,67));C=(48,(55,60,64,67));D=(50,(57,62,66,69));Em=(40,(52,59,64,67));A=(45,(57,61,64,69));Am=(45,(57,60,64,69))
# 1. sick day: lazy country shuffle, whistle and harmonica, acoustic guitar
def sick(n,mel,B,cut):
    end=cut[-1]-1.0;card=cut[-2];seq=[G,G,C,G,D,C,G,D];t=0;bar=0
    while t<end-.1:
        r,ch=seq[bar%8]
        for b in range(4):
            x=t+b*B
            if x>=end-.1:break
            n(1,(r if b%2==0 else r+7 if r<46 else r-5)-12,x,B*.8,96) if b%2==0 else None
            if b%2:
                for k,p in enumerate(ch):n(0,p,x+k*.012,B*.5,76)
                n(9,37,x,.05,58)
            else:n(0,r,x,B*.8,84)
            n(0,ch[-1],x+B*.66,B*.3,58);n(9,42,x+B*.66,.05,30)
            if t>=card:n(9,36,x,.05,70)
        t+=4*B;bar+=1
    wh=[(74,1),(71,.66),(74,.34),(79,2),(76,1),(74,.66),(71,.34),(74,2),(72,1),(76,.66),(79,.34),(76,1),(72,1),(71,3),(None,1)]
    mel(2,0,wh,88);mel(3,16*B,[(69,.66),(74,.34),(78,1),(76,.66),(74,.34),(72,1),(76,1),(72,.66),(69,.34),(67,2)],86);mel(2,24*B,wh,80);mel(3,card,[(67,.66),(71,.34),(74,1),(76,.66),(74,.34),(71,1),(72,.66),(74,.34),(69,1),(67,2)],92)
    for k,p in enumerate((31,43,50,55,59,62,67)):n(0 if p>36 else 1,p,end+k*.02,1.2,92)
make('sick',112,{0:25,1:32,2:78,3:22},{0:104,1:110,2:70,3:72,9:84},sick)
# 2. one evening: nylon guitar arpeggio, warm strings that grow as it gets dark
def night(n,mel,B,cut):
    end=cut[-1]-1.6;seq=[(40,(52,59,64,67,71)),(36,(48,55,64,67,71)),(43,(50,59,62,67,71)),(38,(50,57,62,66,69))]
    t=0;k=0
    while t<end-.1:
        r,ch=seq[k%4];lv=0 if t<cut[1] else min(1,.3+.7*t/cut[6])
        for j,i in enumerate((0,2,1,3,2,4,3,1)):
            x=t+j*B/2
            if x<end-.05:n(0,ch[i],x,B*1.6,72+14*lv)
        n(1,r,t,4*B*.95,84+12*lv)
        if t>=cut[1]-.3:
            for p in ch[1:4]:n(2,p,t,min(4*B,end-t),44+40*lv)
        if cut[4]-.3<=t<cut[8]-.3:
            for b in range(8):
                if t+b*B/2<cut[8]:n(4,r+12,t+b*B/2,B*.35,50+6*(b%4==0)+22*lv)
            for b in(0,2):n(9,36,t+b*B,.1,54);
            for b in range(8):n(9,70,t+b*B/2,.05,34+10*(b%2))
        t+=4*B;k+=1
    th=[(71,1.5),(67,.5),(69,1),(71,1),(72,1.5),(71,.5),(67,2),(74,1.5),(71,.5),(69,1),(67,1),(66,1),(69,1),(66,2)]
    mel(3,cut[1],th,70);mel(5,cut[1]+16*B,[(p and p+12,l) for p,l in th],66);mel(3,cut[8],th[:10],76)
    for p in(31,43,50,55,59,62,67):n(0,p,end+(p-31)*.003,2,84);n(2,p+12 if p<50 else p,end,1.5,54)
make('night',92,{0:24,1:32,2:48,3:71,4:45,5:40},{0:110,1:100,2:74,3:74,4:80,5:60,9:70},night,70)
# 3. the house: piano over low strings, water-cold, then warm major at the hotel
def house(n,mel,B,cut):
    h=cut[5];seq=[(33,(57,60,64)),(29,(57,60,65)),(38,(57,62,65)),(28,(56,59,64))];t=0;k=0
    while t<h-.2:
        r,ch=seq[k%4];d=min(4*B,h-t)
        n(1,r,t,d,82);n(1,r+12,t,d,70)
        for p in ch:n(2,p,t,d,52+min(34,t*2.6))
        for j in range(8):
            x=t+j*B/2
            if x<h-.1:n(0,(ch+(ch[0]+12,))[(0,1,2,3,2,1,2,1)[j]]+12,x,B*1.5,56+min(20,t*1.5))
        t+=4*B;k+=1
    mel(3,.1,[(81,2),(76,2),(77,1),(76,1),(72,2),(74,2),(77,1),(81,1),(80,3),(None,1),(81,2),(84,1),(83,1),(81,2),(77,2)],66)
    for i in range(14):n(9,36,cut[3]-.02+i*.24,.1,40+i*4)     # the water arrives
    n(9,49,cut[3],2,60);n(1,21,cut[3],3,100)
    end=cut[-1]-1.4;t=h
    for r,ch in((36,(55,60,64,67)),(41,(57,60,65,69)),(43,(55,59,62,67)),(36,(55,60,64,67))):
        if t>end-.2:break
        d=min(4*B,end-t);n(1,r,t,d,84)
        for p in ch:n(2,p,t,d,74)
        for j in range(8):
            if t+j*B/2<end-.05:n(0,ch[(0,1,2,3,2,1,2,3)[j]]+12,t+j*B/2,B*1.5,80)
        t+=4*B
    mel(3,h,[(76,1),(79,1),(84,1.5),(83,.5),(81,1),(77,1),(81,1),(79,2)],74)
    for p in(24,36,48,55,60,64,72):n(0,p,end,2,84);n(2,p+12 if p<40 else p,end,1.3,64)
make('house',84,{0:0,1:43,2:48,3:73},{0:108,1:100,2:80,3:66,9:84},house,85)
# 4. bait: quick banjo and fiddle
def bait(n,mel,B,cut):
    end=cut[-1]-.9;seq=[G,G,C,G,D,D,G,G];t=0;k=0
    while t<end-.1:
        r,ch=seq[k%8];roll=(0,2,3,1,2,3,0,3)
        for j in range(8):
            x=t+j*B/2
            if x<end-.05:n(0,ch[roll[j]]+(12 if roll[j]<1 else 0),x,B*.45,92 if j%4==0 else 76)
        for b in range(4):
            x=t+b*B
            if x<end-.05:
                if b%2==0:n(1,(r if b==0 else r+7 if r<46 else r-5)-12,x,B*.8,100)
                else:
                    for p in ch:n(2,p,x,B*.3,62)
                    n(9,37,x,.05,56)
        t+=4*B;k+=1
    f=[(79,.5),(81,.5),(83,1),(86,.5),(83,.5),(79,1),(84,.5),(83,.5),(81,.5),(79,.5),(83,2),(86,.5),(85,.5),(86,.5),(90,.5),(86,1),(81,1),(78,.5),(81,.5),(84,.5),(81,.5),(79,2)]
    mel(3,8*B,f,80);mel(3,cut[-3],f,84)
    for p in(31,43,55,59,62,67,71,79):n(0 if p>40 else 1,p,end+(p-31)*.001,.8,104)
    n(9,49,end,1,60)
make('bait',132,{0:105,1:32,2:25,3:110},{0:100,1:110,2:84,3:72,9:84},bait,40)
