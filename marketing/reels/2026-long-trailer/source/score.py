# Original score, 120 BPM, 27 s. Video time = scene time + 1.
import mido,subprocess
B=.5;ev=[]
def n(ch,p,t,d,v,raw=0):
    if t>=17.99 and not raw:t+=1
    p=int(p);ev.append((t,mido.Message('note_on',channel=ch,note=p,velocity=max(1,min(127,int(v))))));ev.append((t+d,mido.Message('note_off',channel=ch,note=p,velocity=0)))
def pc(ch,p,vol=100,pan=64,rev=45):
    ev.append((0,mido.Message('program_change',channel=ch,program=p)))
    for c,x in((7,vol),(10,pan),(91,rev)):ev.append((0,mido.Message('control_change',channel=ch,control=c,value=x)))
def bend(ch,t,x):ev.append((t,mido.Message('pitchwheel',channel=ch,pitch=int(max(-8192,min(8191,x))))))
pc(0,32,118,64,20)   # upright bass
pc(1,28,96,44,30)    # muted guitar
pc(2,26,92,84,60)    # twangy guitar
pc(3,57,104,60,50)   # trombone
pc(4,48,86,64,80)    # strings
pc(5,45,100,76,50)   # pizzicato
pc(6,78,84,64,95)    # whistle
pc(7,0,96,60,50)     # piano
pc(8,110,96,54,60)   # fiddle
pc(10,25,92,36,50)   # steel guitar strum
pc(11,60,90,72,70)   # horns
def mel(ch,t,seq,v,l=.9):
    for p,b in seq:
        if p:n(ch,p,t,b*B*l,v)
        t+=b*B
def walk(t0,t1,notes,v=100):
    i=0;t=t0
    while t<t1-.01:n(0,notes[i%len(notes)],t,.4,v);t+=B;i+=1
def chuck(t0,t1,ch,v=66):
    t=t0
    while t<t1-.01:
        for p in ch:n(1,p,t+B/2,.12,v)
        t+=B
def strum(t,ch,v=80,d=.45):
    for k,p in enumerate(ch):n(10,p,t+k*.012,d,v-k*2)
# --- 0-5 the rig rolls in, and in, and in
n(0,28,0,1.0,112);n(2,52,0,.9,84);n(2,59,.02,.9,80);n(2,64,.25,.3,92);n(2,67,.5,.45,96)
walk(1,5,[28,31,33,34,35,34,33,31],104);chuck(1,5,(52,55,59),62)
# one very long trombone note for one very long trailer
n(3,52,1.0,2.15,100);n(3,40,1.0,2.15,70)
for k in range(44):bend(3,1.0+k*.05,(k/43)**1.6*8191)
bend(3,3.17,0)
mel(2,3.25,[(64,.5),(62,.5),(59,.5),(55,.5),(52,1)],98);n(3,52,3.25,.18,104);n(3,40,3.25,.18,96)
for k in range(4):n(5,64+[0,3,5,6][k],4.0+k*.25,.12,74+4*k)
# --- 5-9 some hotels
walk(5,7.5,[33,33,36,38,40],100);chuck(5,7.5,(57,60,64),60)
mel(5,5.25,[(69,.5),(72,.5),(71,.5),(69,.5),(68,.5),(69,.5),(0,1),(76,.5),(75,.5),(76,.5)],92)
mel(3,8.0,[(51,.5),(45,1.4)],112,.95);n(0,33,8.25,.8,112)
for k in range(8):bend(3,8.45+k*.05,-k*700)
bend(3,9.0,0)
n(2,45,8.25,.6,90)
# --- 9-13 laps: train beat, faster and faster, then the wind takes over
walk(9,11.5,[28,35,31,35,33,28],108)
roll=[64,67,71,76,71,67];t=9;i=0
while t<11.5:n(2,roll[i%6]+(2 if t>10.5 else 0),t,.16,70+(t-9)*9);t+=.125;i+=1
chuck(9,11.5,(52,55,59),70)
for t,p in((9.25,64),(10.25,67),(11.25,71)):n(7,p,t,.3,104);n(7,p-12,t,.3,92)
n(4,40,11.4,1.9,58);n(4,47,11.4,1.9,50)
mel(6,11.5,[(76,.5),(81,.5),(83,1),(81,.25),(79,.25),(76,1)],104,1)
# --- 13-16 or come to our place: hopeful build
for k in range(6):n(0,[31,31,36,36,38,38][k],13+k*.5,.42,96+3*k)
for t,ch in((13,(55,59,62)),(14,(55,60,64)),(15,(57,62,66))):
    for p in ch:n(4,p,t,1.0,66+(t-13)*14)
for t,p in((13,67),(13.25,69),(13.5,71),(13.625,72),(13.75,74)):n(7,p,t,.3,96);n(7,p-12,t,.3,84)
t=14
while t<16:n(5,[67,71,74,79,72,76,79,84][int((t-14)*4)],t,.16,72+(t-14)*20);t+=.25
# --- 16-18 it fits: full band, G major
th=[(67,.5),(71,.5),(74,1),(76,.5),(74,.5),(71,1)]
def band(t,root,ch,v=96):
    n(0,root,t,.45,v+14);n(0,root+7,t+.5,.45,v+6)
    for k in range(4):strum(t+k*.25,ch,v-12 if k%2 else v,.22)
band(16,31,(55,59,62,67),100);band(17,36,(55,60,64,67),98)
for c,o,v in((8,12,104),(11,0,88),(7,12,82)):mel(c,16,[(p+o,b) for p,b in th],v)
for p in(43,50,55):n(4,p,16,1,86)
for p in(48,55,64):n(4,p,17,1,86)
for q in range(4):
    for p in(57,62,66,69):n(10,p,18+q*.25,.22,96,1);n(9,42,18+q*.25,.05,50,1)
for q,p in((0,38),(.5,45)):n(0,p,18+q,.45,108,1)
for c,o,v in((8,12,102),(11,0,86),(7,12,82)):
    for p,q,d in((69,0,.24),(72,.25,.24),(74,.5,.24),(78,.75,.24)):n(c,p+o,18+q,d,v,1)
for p in(50,57):n(4,p,18,1,88,1)
for q in(0,.75):n(9,36,18+q,.1,96,1)
for i in range(4):n(9,38,18.5+i*.125,.1,64+i*12,1)
# --- 18-20 the entrance: wide open
for p in(43,50,55,59,62,67):n(4,p,18,1.05,92)
for p in(40,47,55,59,64):n(4,p,19,1.0,88)
mel(8,18,[(86,1.5),(83,.5),(79,1),(83,1)],100,1);n(0,31,18,1,110);n(0,28,19,1,104)
for t,ch in((18,(55,59,62,67)),(19,(52,59,64,67))):
    for k in range(4):n(7,ch[k]+12,t+k*.125,.8,80);n(7,ch[3-k]+12,t+.5+k*.125,.6,70)
# --- 20-22.5 go to bed: lullaby
for p in(48,55,60,64):n(4,p,20,1.3,64)
for p in(50,57,60,66):n(4,p,21.25,1.2,62)
mel(7,20,[(88,1),(83,.5),(84,.5),(79,1),(81,1),(78,1)],84,1.1);n(0,36,20,1.2,92);n(0,38,21.25,1.1,90)
mel(6,21,[(79,1),(78,1.6)],78,1)
for k,p in enumerate((62,66,69,74)):n(7,p,21.75+k*.17,.6,74)
# --- 22.5-27 card: theme and button ending
for k,(r,ch) in enumerate(((31,(55,59,62,67)),(36,(55,60,64,67)),(38,(57,62,66,69)))):band(22.5+k,r,ch,98)
for c,o,v in((8,12,102),(11,0,84),(7,12,84)):mel(c,22.5,[(p+o,b) for p,b in th+[(69,.5),(72,.5),(74,.5),(78,.5)]],v)
for t,ch in((22.5,(43,50,59)),(23.5,(48,55,64)),(24.5,(50,57,66))):
    for p in ch:n(4,p,t,.98,80)
for p in(31,43):n(0,p,25.5,.5,118)
strum(25.5,(43,50,55,59,62,67),112,1.2)
for p in(55,59,62,67,79):n(4,p,25.5,.5,94);n(11,p-12,25.5,.4,84)
n(7,79,25.5,.5,100);n(5,86,26.0,.1,100);n(5,91,26.25,.1,112);n(0,31,26.25,.4,112);strum(26.25,(55,59,62,67),104,.5)
# --- drums
def k(t,v=100):n(9,36,t,.1,v)
def s(t,v=80):n(9,38,t,.1,v)
def h(t,v=48):n(9,42,t,.05,v)
def groove(a,b,v=1):
    t=a
    while t<b-.01:
        q=round((t-a)/.25)%8
        if q in(0,3,4):k(t,96*v)
        if q in(2,6):s(t,84*v);n(9,37,t,.05,70*v)
        h(t,46*v+(q%2)*8);t+=.25
n(9,49,0,1.5,60);k(0,112);groove(1,4.7,.85);groove(5,7.5,.85);k(8.25,112);n(9,57,8.25,.8,70)
t=9
while t<11.5:s(t,44+(t-9)*10+(26 if round((t-9)*8)%4==2 else 0));t+=.125
for t in(9,9.5,10,10.5,11):k(t,100)
for i in range(8):n(9,41 if i<4 else 45,15+i*.125,.1,60+i*7)
n(9,49,16,1.5,100);n(9,49,18,1.8,96);n(9,49,22.5,1.5,96);n(9,49,25.5,1.4,92);n(9,81,20,1,70);n(9,81,21.25,1,60)
groove(16,18);k(18,110);groove(22.5,25.5);k(25.5,116);k(26.25,116);n(9,31,26.25,.1,90)
for i in range(4):s(25.0+i*.125,60+i*12)
f=mido.MidiFile(ticks_per_beat=480);tr=mido.MidiTrack();f.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=500000))
c=0
for t,m in sorted(ev,key=lambda e:(e[0],e[1].type!='program_change',e[1].type!='control_change',e[1].type=='note_on')):
    x=round(t*960);m.time=max(0,x-c);c=max(c,x);tr.append(m)
f.save('out/score.mid')
subprocess.run('fluidsynth -ni -g .55 -r 48000 -F out/score.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 out/score.mid',shell=True,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
