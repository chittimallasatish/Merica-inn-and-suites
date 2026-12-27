# Own original comic score, "Not my bed". 120 BPM, 1 beat = .5 s. Instruments: FluidR3 GM soundfont.
import mido,subprocess
from mido import Message as M
CUT=[0,5,9,14,18,20.5,22.5,25,30]
ev=[]  # (sec,msg)
prog={0:45,1:70,2:71,3:58,4:48,5:0,6:11,7:73}  # pizz, bassoon, clarinet, tuba, strings, piano, vibes, flute
vol={0:112,1:104,2:92,3:96,4:70,5:84,6:80,7:84,9:88}
for c,p in prog.items(): ev.append((0,M('program_change',channel=c,program=p)))
for c,v in vol.items(): ev+=[(0,M('control_change',channel=c,control=7,value=v)),(0,M('control_change',channel=c,control=91,value=55))]
def n(c,p,t,d,v=84): ev.append((t,M('note_on',channel=c,note=p,velocity=v)));ev.append((t+d,M('note_off',channel=c,note=p)))
B=.5
def oom(t0,t1,seq,v=74):
    """tuba on the beat, pizzicato chord off the beat"""
    t=t0;i=0
    while t<t1-.01:
        r,ch=seq[int((t-t0)/2)%len(seq)];b=i%4
        n(3,r if b in(0,)else r+(7 if b==2 else 0),t,.22,v) if b%2==0 else None
        if b%2==1:
            for p in ch:n(0,p,t,.2,v-4)
        t+=B;i+=1
Cm=(36,(60,63,67));G7=(31,(59,62,65));Ab=(32,(60,63,68));Fm=(29,(60,65,68))
def mel(c,t0,notes,v=88):
    t=t0
    for p,l in notes:
        if p:n(c,p,t,l*B*.82,v)
        t+=l*B
# 1. the dog finds him: sneaky bassoon theme
oom(0,5,[Cm,G7,Cm],70)
mel(1,.0,[(48,.5),(51,.5),(55,1),(54,.5),(55,.5),(51,1),(50,.5),(53,.5),(56,1),(55,.5),(53,.5),(50,1)],90)
# dog looks at the camera: stop, two dry notes
mel(0,4.0,[(67,1),(66,1)],80)
# 2. sweater: clarinet takes the theme, more smug
oom(5,9,[Ab,G7],72)
mel(2,5,[(68,.5),(72,.5),(75,1),(74,.5),(72,.5),(70,.5),(68,.5),(67,.5),(71,.5),(74,1),(77,.5),(75,.5),(74,.5),(71,.5)],82)
# 3. the mattress sinks: slide down by half steps, slower and lower
oom(9,10,[Cm],72)
for i in range(16):
    p=72-i;n(2,p,10+i*.2,.22,86-i);n(1,p-12,10+i*.2,.22,84-i)
n(3,33,13.2,.6,96)
# 4. packing: march, full band
oom(14,18,[Fm,G7],84)
mel(1,14,[(53,.5),(56,.5),(60,1),(59,.5),(60,.5),(56,1),(55,.5),(59,.5),(62,1),(65,.5),(62,.5),(59,.5),(55,.5)],96)
mel(7,14,[(77,.5),(80,.5),(84,1),(83,.5),(84,.5),(80,1),(79,.5),(83,.5),(86,1),(89,.5),(86,.5),(83,.5),(79,.5)],78)
# 5. hotel: C major, warm, the same theme straightened out
def warm(t,ch,d,v=72):
    for p in ch:n(4,p,t,d,v)
    for k,p in enumerate(ch):n(5,p+12,t+k*.03,d,v-6)
warm(18,(48,55,60,64),2.45,100)
mel(6,18,[(72,.5),(76,.5),(79,1),(78,.5),(79,.5),(76,1),(79,1)],112)
# 6a. back home: he is still in the dog bed. The sneaky theme again, small and dry
oom(20.5,22.5,[Cm],70)
mel(1,20.5,[(48,.5),(51,.5),(55,1),(54,.5),(55,.5),(51,1)],96)
# 6b. the dog has the king bed: lullaby
warm(22.5,(41,57,60,65),1.45,98);warm(24,(43,55,59,65),.98,98)
mel(6,22.5,[(81,1),(77,1),(72,1),(74,.5),(71,.5),(74,1)],110)
# 7. card: theme in full, big finish
oom(25,29,[(36,(60,64,67)),(31,(59,62,65))],86)
for c,o,v in((2,12,90),(7,24,76),(6,12,70)):
    mel(c,25,[(60+o,.5),(64+o,.5),(67+o,1),(66+o,.5),(67+o,.5),(64+o,1),(62+o,.5),(65+o,.5),(69+o,1),(67+o,.5),(65+o,.5),(62+o,.5),(59+o,.5)],v)
warm(25,(48,55,60,64),1.95,62);warm(27,(43,55,59,65),1.95,62)
for p in(36,48,55,60,64,67,72):n(5 if p>40 else 3,p,29,.35,104);n(0,p+12,29,.3,100)
# light percussion: side stick on off beats, woodblock answers, triangle for the hotel
t=0
while t<29:
    inside=not(3.9<t<5 or 10<=t<14 or 18<=t<20.5 or 22.5<=t<25)
    if inside:
        if round(t/B)%2:n(9,37,t,.05,54)
        else:n(9,42,t,.05,34)
    t+=B
for t in(4.0,8.75,13.8,17.5,22.0):n(9,76,t,.05,80);n(9,77,t+.17,.05,74)
for t in(18,22.5,25,29):n(9,81,t,.6,70)
n(9,49,25,1.5,60);n(9,49,29,1,72)
for i in range(6):n(9,38,13.62+i*.06,.05,40+i*9)
f=mido.MidiFile(ticks_per_beat=480);tr=mido.MidiTrack();f.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=500000))
k=0
for t,m in sorted(ev,key=lambda e:(e[0],e[1].type!='program_change',e[1].type!='control_change',e[1].type=='note_on')):
    x=round(t*960);m.time=x-k;k=x;tr.append(m)
f.save('a/score.mid')
subprocess.run('fluidsynth -ni -g .6 -r 48000 -F a/score.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 a/score.mid',shell=True,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
