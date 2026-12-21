import mido, random, subprocess, sys
import os
KEY=int(os.environ.get('KEY','0'))
def N(n):
    return {'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11}[n[:-1]]+12*(int(n[-1])+1)+KEY
Q={'M':[0,4,7],'m':[0,3,7],'M7':[0,4,7,11],'m7':[0,3,7,10],'7':[0,4,7,10],'sus':[0,5,7]}
class Song:
    def __init__(s,bpm,seed=1):
        s.bpm=bpm;s.tpb=480;s.mid=mido.MidiFile(ticks_per_beat=480);s.ev={};s.tr={};random.seed(seed)
    def track(s,name,ch,prog,vol=100,pan=64,rev=50,cho=10):
        t=mido.MidiTrack();s.mid.tracks.append(t);s.tr[name]=(t,ch)
        if ch!=9:t.append(mido.Message('program_change',channel=ch,program=prog,time=0))
        for cc,v in [(7,vol),(10,pan),(91,rev),(93,cho)]:t.append(mido.Message('control_change',channel=ch,control=cc,value=v,time=0))
    def n(s,name,beat,dur,p,vel,hum=6):
        t,ch=s.tr[name];a=int(beat*s.tpb)+random.randint(-hum,hum);a=max(0,a);b=a+max(10,int(dur*s.tpb))
        v=max(1,min(127,vel+random.randint(-5,5)))
        s.ev.setdefault(name,[]).extend([(a,1,ch,p,v),(b,0,ch,p,0)])
    def save(s,fn):
        first=True
        for name,(t,ch) in s.tr.items():
            if first:t.insert(0,mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(s.bpm),time=0));first=False
            last=0
            for a,on,c,p,v in sorted(s.ev.get(name,[]),key=lambda x:(x[0],x[1])):
                t.append(mido.Message('note_on' if on else 'note_off',channel=c,note=p,velocity=v,time=a-last));last=a
        s.mid.save(fn)
def render(mid,out,sec,gain=0.6,fadein=0.3):
    subprocess.run(['fluidsynth','-ni','-g',str(gain),'-r','44100','-F',out+'.raw.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',mid],capture_output=True,check=True)
    fade=max(0,sec-1.8)
    subprocess.run(['ffmpeg','-v','error','-y','-i',out+'.raw.wav','-af',f'atrim=0:{sec},apad=whole_dur={sec},afade=t=in:d={fadein},afade=t=out:st={fade}:d=1.8,highpass=f=35,acompressor=threshold=-18dB:ratio=2.5:attack=15:release=200,loudnorm=I=-15:TP=-1.5:LRA=9','-ar','44100','-ac','2',out],check=True)

def chords(prog):  # "C4:M" -> notes
    return [[N(r)+i for i in Q[q]] for r,q in (c.split(':') for c in prog)]

def style(kind,sec,out):
    if kind=='cozy':   # warm holiday pop, piano + glock + sleigh bells
        s=Song(100,3);prog=chords(['C4:M','A3:m7','F3:M7','G3:7']);bars=int(sec*100/60/4)+2
        s.track('pno',0,0,96,54,60);s.track('glk',1,9,74,80,70);s.track('bas',2,33,100,64,20);s.track('str',3,48,58,64,80);s.track('dr',9,9,0,90,64,30)
        for b in range(bars):
            c=prog[b%4];t=b*4
            for k,o in enumerate([0,1.5,2,3,3.5]): 
                for p in c: s.n('pno',t+o,0.45 if o%1 else 0.9,p,70 if k==0 else 58)
            s.n('bas',t,1.5,c[0]-12,96);s.n('bas',t+2,1,c[0]-12,88);s.n('bas',t+3,1,c[2]-24,84)
            for p in c: s.n('str',t,4,p+12,42,0)
            if b>=1:
                mel=[c[2]+12,c[1]+12,c[0]+12,c[1]+12] if b%2 else [c[0]+12,c[1]+12,c[2]+12,c[2]+14 if b%4==3 else c[1]+12]
                for k,p in enumerate(mel): s.n('glk',t+k,0.9,p+12,72)
            for q in range(8): s.n('dr',t+q*0.5,0.2,83,60 if q%2==0 else 44)   # jingle bell
            s.n('dr',t,0.3,36,70);s.n('dr',t+2,0.3,36,60);s.n('dr',t+1,0.3,39,52);s.n('dr',t+3,0.3,39,58)  # kick + clap
    elif kind=='upbeat':  # country-pop drive for crews / trade days
        s=Song(118+int(os.environ.get('BPMX','0')),5);prog=chords(os.environ.get('PROG','G3:M,D3:M,E3:m,C3:M').split(','));bars=int(sec*118/60/4)+2
        s.track('gtr',0,25,100,44,40);s.track('ban',1,105,70,84,30);s.track('bas',2,33,110,64,15);s.track('org',3,16,50,64,50);s.track('dr',9,9,0,100,64,25)
        for b in range(bars):
            c=prog[b%4];t=b*4
            for q,(o,dn) in enumerate([(0,1),(1,1),(1.5,0),(2,1),(2.5,0),(3,1),(3.5,0)]):
                for k,p in enumerate(c+[c[0]+12]): s.n('gtr',t+o+(k*0.012 if dn else (3-k)*0.012),0.4,p+12,76 if q in (0,3) else 60,0)
            for q in range(8): s.n('ban',t+q*0.5,0.3,[c[0],c[1],c[2],c[1]][q%4]+24,62 if q%2==0 else 50)
            for q,o in enumerate([0,1,2,3]): s.n('bas',t+o,0.8,c[0]-12 if q%2==0 else c[2]-12,100)
            for p in c: s.n('org',t,4,p+12,36,0)
            for q in range(4): s.n('dr',t+q,0.3,36,96)
            s.n('dr',t+1,0.3,38,90);s.n('dr',t+3,0.3,38,92);s.n('dr',t+1,0.3,39,60);s.n('dr',t+3,0.3,39,60)
            for q in range(8): s.n('dr',t+q*0.5,0.2,42,56 if q%2 else 70)
            if b%4==0: s.n('dr',t,1,49,80)
    elif kind=='chill':  # lo-fi keys for recap / lake
        s=Song(84,7);prog=chords(['F3:M7','E3:m7','D3:m7','C3:M7']);bars=int(sec*84/60/4)+2
        s.track('ep',0,4,100,54,70,30);s.track('bel',1,11,66,82,80);s.track('bas',2,32,104,64,20);s.track('pad',3,89,62,64,90);s.track('dr',9,9,0,80,64,30)
        for b in range(bars):
            c=prog[b%4];t=b*4
            for o,d in [(0,1.4),(1.5,0.4),(2.5,1.2)]:
                for k,p in enumerate(c): s.n('ep',t+o+k*0.03,d,p+12,62,0)
            s.n('bas',t,1.8,c[0]-12,92);s.n('bas',t+2.5,1.2,c[2]-12,80)
            for p in c: s.n('pad',t,4,p,38,0)
            if b>=1:
                for k,o in enumerate([0.5,1,2,3.5]): s.n('bel',t+o,0.8,[c[3],c[2],c[1],c[2]][k]+24,58)
            s.n('dr',t,0.3,36,80);s.n('dr',t+2.5,0.3,36,64);s.n('dr',t+1,0.3,38,50);s.n('dr',t+3,0.3,38,54)
            for q in range(8): s.n('dr',t+q*0.5+(0.08 if q%2 else 0),0.2,42,44 if q%2 else 56)
    elif kind=='bouncy':  # comedic pizzicato for in-laws
        s=Song(112,9);prog=chords(['C4:M','F3:M','G3:7','C4:M','A3:m','D3:7','G3:M','G3:7']);bars=int(sec*112/60/4)+2
        s.track('piz',0,45,100,50,40);s.track('cla',1,71,88,78,40);s.track('tba',2,58,90,64,20);s.track('glk',3,9,60,90,60);s.track('dr',9,9,0,70,64,20)
        for b in range(bars):
            c=prog[b%8];t=b*4
            for q in range(4): s.n('tba',t+q,0.35,(c[0] if q%2==0 else c[2])-24,90)
            for q in (1,3):
                for p in c: s.n('piz',t+q,0.3,p+12,70)
            if b>=1:
                m=[c[0],c[1],c[2],c[1],c[2]+5 if b%2 else c[0]+12,c[2],c[1],c[0]]
                for k,p in enumerate(m): s.n('cla',t+k*0.5,0.3,p+12,74 if k%2==0 else 62)
            if b%2==1: s.n('glk',t+3.5,0.4,c[2]+36,70)
            s.n('dr',t,0.2,76,60);s.n('dr',t+2,0.2,77,60)  # wood blocks
    elif kind=='jingle':  # public-domain Jingle Bells chorus
        s=Song(126,11);bars=int(sec*126/60/4)+2
        s.track('glk',0,9,94,70,70);s.track('pno',1,0,84,54,50);s.track('bas',2,33,100,64,20);s.track('brs',3,61,52,64,60);s.track('dr',9,9,0,96,64,30)
        E,D,C,G,F,A,B=[N(x) for x in ['E5','D5','C5','G5','F5','A4','B4']]
        mel=[(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G,1),(C,1.5),(D,.5),(E,4),(F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(E,1),(D,1),(D,1),(E,1),(D,2),(G,2),
             (E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G,1),(C,1.5),(D,.5),(E,4),(F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(G,1),(G,1),(F,1),(D,1),(C,4)]
        prog=chords(['C3:M','C3:M','C3:M','C3:M','F3:M','C3:M','D3:7','G3:7','C3:M','C3:M','C3:M','C3:M','F3:M','C3:M','G3:7','C3:M'])
        t=4;tot=sum(d for _,d in mel)
        while t<bars*4:
            x=t
            for p,d in mel:
                if x<bars*4: s.n('glk',x,d*0.9,p,84)
                x+=d
            t+=tot
        for b in range(bars):
            c=prog[(b-1)%16] if b>=1 else prog[0];tt=b*4
            for q in range(4):
                s.n('bas',tt+q,0.4,(c[0] if q%2==0 else c[2])-12,92)
                if q%2==1:
                    for p in c: s.n('pno',tt+q,0.35,p+12,62)
            if b%2==0:
                for p in c: s.n('brs',tt,2,p+12,40,0)
            for q in range(8): s.n('dr',tt+q*0.5,0.2,83,74 if q%2==0 else 56)
            s.n('dr',tt,0.3,36,74);s.n('dr',tt+2,0.3,36,66);s.n('dr',tt+1,0.3,38,58);s.n('dr',tt+3,0.3,38,62)
    s.save(out+'.mid');render(out+'.mid',out,sec)

if __name__=='__main__':
    style(sys.argv[1],float(sys.argv[2]),sys.argv[3])
