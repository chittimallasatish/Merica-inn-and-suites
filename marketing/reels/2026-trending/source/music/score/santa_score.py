# "Operation Bag" original score, second pass (fuller orchestra). Written for Merica Inn & Suites, Dec 21 2026.
# No outside melody, recording or loop is used. One Santa theme (8 bars) carried through five 36 s cues, 120 BPM,
# so every picture cut (0.5 s grid) lands on a beat. Performed with the MuseScore General sample set (real sampled
# instruments, MIT licence) through fluidsynth, in a hall reverb, with seating (pan), swells and humanised playing.
# Setup: apt-get install fluidsynth musescore-general-soundfont ; pip install mido
# Usage: python3 santa_score.py <outdir>   -> part1-bed.wav ... part5-bed.wav (36.0 s each) + .mid files
import mido, subprocess, sys, wave, random, numpy as np
SF='/usr/share/sounds/sf3/MuseScore_General_Full.sf3'; TPB=480; SR=44100
NAMES={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def n(s):
    if not isinstance(s,str): return s
    p=NAMES[s[0]]; i=1
    while s[i] in '#b': p+=1 if s[i]=='#' else -1; i+=1
    return p+12*(int(s[i:])+1)
CELESTA,GLOCK,XYLO,TUBULAR=8,9,13,14
CELLO,BASS_ARCO,TREM,PIZZ,HARP,TIMP,STR,CHOIR=42,43,44,45,46,47,48,52
TRUMPET,TROMBONE,TUBA,HORN,BASSOON,CLAR,PICC,FLUTE=56,57,58,60,70,71,72,73
JINGLE,TAMB,TRI,WOOD_HI,WOOD_LO,CRASH,SNARE=83,54,81,76,77,49,38
PAN={CELESTA:50,GLOCK:76,XYLO:80,TUBULAR:40,CELLO:82,BASS_ARCO:92,TREM:50,PIZZ:58,HARP:28,TIMP:70,STR:54,CHOIR:64,
     TRUMPET:86,TROMBONE:94,TUBA:78,HORN:42,BASSOON:74,CLAR:66,PICC:60,FLUTE:56}
class Score:
    def __init__(s,seed): s.ev=[]; s.prog={}; s.rnd=random.Random(seed)
    def ch(s,prog):
        if prog not in s.prog:
            c=len(s.prog); c=c+1 if c>=9 else c; assert c<16,'too many instruments'; s.prog[prog]=c
        return s.prog[prog]
    def add(s,prog,beat,dur,pitch,vel=80,tight=False):
        for p in (pitch if isinstance(pitch,(list,tuple)) else [pitch]):
            c=9 if prog=='perc' else s.ch(prog)
            j=0 if tight else s.rnd.uniform(-0.012,0.012); v=vel+(0 if tight else s.rnd.uniform(-4,4))
            t0=max(0,int(round((beat+j)*TPB)))
            s.ev.append((t0,2,'on',c,n(p),int(max(1,min(127,v))))); s.ev.append((max(t0+10,int(round((beat+dur)*TPB))-1),0,'off',c,n(p),0))
    def perc(s,beat,note,vel=70): s.add('perc',beat,0.2,note,vel)
    def swell(s,prog,b0,b1,e0,e1):   # expression (CC11) ramp: how real strings and horns breathe
        c=s.ch(prog); k=max(1,int((b1-b0)/0.25))
        for i in range(k+1): s.ev.append((int(round((b0+(b1-b0)*i/k)*TPB)),1,'cc',c,11,int(e0+(e1-e0)*i/k)))
    def save(s,f):
        m=mido.MidiFile(ticks_per_beat=TPB); t=mido.MidiTrack(); m.tracks.append(t)
        t.append(mido.MetaMessage('set_tempo',tempo=500000,time=0))
        for prog,c in s.prog.items():
            t.append(mido.Message('program_change',channel=c,program=prog,time=0))
            t.append(mido.Message('control_change',channel=c,control=10,value=PAN.get(prog,64),time=0))
            t.append(mido.Message('control_change',channel=c,control=91,value=78,time=0))
            if not any(e[2]=='cc' and e[3]==c for e in s.ev): t.append(mido.Message('control_change',channel=c,control=11,value=112,time=0))
        t.append(mido.Message('control_change',channel=9,control=91,value=60,time=0))
        last=0
        for tick,_,kind,c,a,b in sorted(s.ev,key=lambda e:(e[0],e[1])):
            if kind=='cc': t.append(mido.Message('control_change',channel=c,control=a,value=b,time=tick-last))
            else: t.append(mido.Message('note_on' if kind=='on' else 'note_off',channel=c,note=a,velocity=b,time=tick-last))
            last=tick
        m.save(f)
# ---- the Santa theme: (beat inside the 8 bars, length, note). Minor = the mystery; major = Santa himself.
TH_MIN=[(0,.5,'E5'),(.5,.5,'A5'),(1,.5,'C6'),(1.5,.5,'B5'),(2,1,'A5'),(3,1,'E5'),
        (4,.5,'F5'),(4.5,.5,'A5'),(5,.5,'D6'),(5.5,.5,'C6'),(6,2,'B5'),
        (8,.5,'E5'),(8.5,.5,'A5'),(9,.5,'C6'),(9.5,.5,'B5'),(10,1,'A5'),(11,1,'C6'),
        (12,1.5,'E6'),(13.5,.5,'D6'),(14,.5,'C6'),(14.5,.5,'B5'),(15,1,'A5'),
        (16,.5,'D6'),(16.5,.5,'C6'),(17,.5,'B5'),(17.5,.5,'A5'),(18,1,'G#5'),(19,1,'E5'),
        (20,.5,'F5'),(20.5,.5,'G#5'),(21,.5,'B5'),(21.5,.5,'D6'),(22,2,'C6'),
        (24,.5,'A5'),(24.5,.5,'C6'),(25,.5,'E6'),(25.5,.5,'D6'),(26,1,'C6'),(27,1,'B5'),
        (28,3,'A5')]
def mj(p): return p if '#' in p else p.replace('C','C#').replace('F','F#')
TH_MAJ=[(b,d,mj(p)) for b,d,p in TH_MIN]
CH_MIN=[['A2','E3','A3','C4','E4'],['D3','A3','D4','F4','A4'],['A2','E3','A3','C4','E4'],['A2','E3','A3','C4','E4'],
        ['D3','A3','D4','F4','A4'],['E2','E3','G#3','B3','D4'],['A2','E3','A3','C4','E4'],['A2','E3','A3','C4','E4']]
CH_MAJ=[[mj(p) for p in c] for c in CH_MIN]
A_MAJ=[9,11,1,2,4,6,8]; A_MIN=[9,11,0,2,4,5,8]
def third_below(p,scale):   # diatonic third under a melody note: the second player of a duet
    p=n(p); pc=p%12
    if pc not in scale: return p-3
    i=scale.index(pc); q=scale[(i-2)%7]; d=(pc-q)%12
    return p-d
def theme(S,prog,bar,th,vel=78,st=0,bars=(0,8),legato=0.95,harm=None,shape=True):
    for b,d,p in th:
        if bars[0]*4<=b<bars[1]*4:
            v=vel+(6 if shape and b%4==0 else 0)+(4 if shape and n(p)>=n('C6') else 0)-(5 if shape and d<=0.5 and b%1 else 0)
            q=n(p) if harm is None else third_below(p,harm)
            S.add(prog,bar*4+(b-bars[0]*4),d*legato,q+st,v)
def tiptoe(S,bar,ch,vel=62,prog=PIZZ):
    r=n(ch[0]); f=n(ch[1])
    for i,p in enumerate([r,f,r+12,f]): S.add(prog,bar*4+i,0.45,p,vel-(0 if i==0 else 8))
def pad(S,prog,bar,ch,vel=50,beats=4,lo=1,hi=None): S.add(prog,bar*4,beats*0.98,[n(p) for p in ch[lo:hi]],vel)
def arp(S,prog,bar,ch,vel=55,st=12):
    c=[n(p) for p in ch]; seq=[c[0],c[1],c[2],c[3],c[-1],c[3],c[2],c[1]]
    for i,p in enumerate(seq): S.add(prog,bar*4+i*0.5,0.9,p+st,vel-(i%2)*6+(4 if i==0 else 0))
def sleigh(S,bar,vel=46,eighths=False):
    for i in range(8 if eighths else 4):
        S.perc(bar*4+i*(0.5 if eighths else 1),JINGLE,vel+(8 if i==0 else 0)-(12 if eighths and i%2 else 0))
def march(S,bar,vel=50):     # soft snare: Santa on the move
    for o,v in [(0,0),(1,-8),(1.5,-14),(2,-2),(3,-8),(3.5,-14)]: S.perc(bar*4+o,SNARE,vel+v)
def roll(S,b0,b1,pitch='A2',v0=30,v1=100,prog=TIMP):
    k=int((b1-b0)/0.125)
    for i in range(k): S.add(prog,b0+i*0.125,0.12,pitch,v0+(v1-v0)*i/max(1,k-1))
def snare_roll(S,b0,b1,v0=24,v1=86):
    k=int((b1-b0)/0.125)
    for i in range(k): S.perc(b0+i*0.125,SNARE,v0+(v1-v0)*i/max(1,k-1))
def stab(S,beat,ch,vel=105,crash=True,brass=False):
    c=[n(p) for p in ch]
    S.add(STR,beat,0.4,c,vel,tight=True); S.add(TIMP,beat,0.6,c[0],vel,tight=True); S.add(PIZZ,beat,0.3,c[:3],vel,tight=True)
    if brass: S.add(TRUMPET,beat,0.5,[c[-1],c[-2]],vel-8,tight=True); S.add(HORN,beat,0.6,c[2:4],vel-6,tight=True)
    if crash: S.perc(beat,CRASH,vel-22)
def harp_gliss(S,b0,b1,lo='E3',hi='E6',scale=A_MAJ,vel=60):
    ps=[p for p in range(n(lo),n(hi)+1) if p%12 in scale]
    for i,p in enumerate(ps): S.add(HARP,b0+(b1-b0)*i/len(ps),0.6,p,vel+20*i/len(ps))

def part1():   # The bag is gone: theme alone in the dark; the chase begins; the hit; Santa's march (theme in major)
    S=Score(1)
    S.add(TUBULAR,0,6,['A3','E4'],66); S.add(CELLO,0,16,'A2',58); S.add(BASS_ARCO,0,16,'A1',54); S.swell(CELLO,0,16,70,104); S.swell(BASS_ARCO,0,16,70,100)
    theme(S,CELESTA,0,TH_MIN,vel=76)
    for b in range(2,8): tiptoe(S,b,CH_MIN[b],vel=56)
    theme(S,HARP,4,TH_MIN,vel=52,st=-12,bars=(4,8))
    for b,(p1,p2) in zip(range(4,8),[('F4','E4'),('E4','D4'),('C4','E4'),('A3','A3')]): S.add(CLAR,b*4,1.95,p1,56); S.add(CLAR,b*4+2,1.95,p2,54)
    for b in range(4,8): S.perc(b*4,JINGLE,34)
    # the chase begins: bars 8-10 (16-22 s), F - G - E7, horns climbing
    S.swell(STR,32,45.4,64,127); S.swell(HORN,32,45.4,70,127)
    for b,ch,hp in [(8,['F2','C3','F3','A3','C4','F4'],['A4','C5']),(9,['G2','D3','G3','B3','D4','G4'],['B4','D5']),(10,['E2','B2','E3','G#3','B3','E4'],['E5','B4'])]:
        pad(S,STR,b,ch,vel=70); S.add(BASS_ARCO,b*4,3.9,n(ch[0]),72); arp(S,HARP,b,ch,vel=56); sleigh(S,b,vel=38+4*(b-8),eighths=True)
        S.add(HORN,b*4,1.9,hp[0],78); S.add(HORN,b*4+2,1.9,hp[1],82)
    S.add(TRUMPET,40,4.4,['E4','G#4'],62); S.swell(TRUMPET,40,45.4,60,122)
    roll(S,40,45.4,'E2',28,106); snare_roll(S,42,45.4); S.add(TREM,40,5.4,['E4','G#4','B4','E5'],72)
    A=['A2','E3','A3','C#4','E4','A4']
    stab(S,45.6,A,brass=True); S.add(TUBULAR,45.6,5,['A3','A4'],98,tight=True); S.swell(STR,45.6,46,112,112); S.swell(HORN,45.6,46,112,112); S.swell(TRUMPET,45.6,46,104,104)
    # Santa's march: bars 12-17 (24-36 s), A major
    for b in range(12,18):
        ch=CH_MAJ[b-12]; S.add(TUBA,b*4,0.5,n(ch[0])-12 if n(ch[0])>45 else n(ch[0]),70); S.add(TUBA,b*4+2,0.5,n(ch[1])-12,62)
        for i in (1,3): S.add(PIZZ,b*4+i,0.3,[n(p) for p in ch[2:5]],56)
        march(S,b,vel=46); sleigh(S,b,vel=44,eighths=True)
    theme(S,FLUTE,12,TH_MAJ,vel=78,bars=(0,6)); theme(S,GLOCK,12,TH_MAJ,vel=54,bars=(0,6),st=12); theme(S,CELESTA,12,TH_MAJ,vel=66,bars=(0,6))
    theme(S,HORN,12,TH_MAJ,vel=62,bars=(0,6),st=-12,harm=A_MAJ)
    return S
def part2():   # Undercover: a caper walk. Bassoon carries the theme, clarinet joins in thirds, stabs on 6.0 / 9.5 / 13.0 / 16.5 s
    S=Score(2)
    for b in range(0,10):
        ch=CH_MIN[(b-1)%8] if b else CH_MIN[0]; r=n(ch[0]); f=n(ch[1])
        for i,p in enumerate([r,r+12,f,r+12,r,r+12,f,f+12]): S.add(PIZZ,b*4+i*0.5,0.3,p,64-(i%2)*10)
        S.add(TUBA,b*4,0.4,r-12 if r>45 else r,58)
        for i in (1,3): S.perc(b*4+i,WOOD_HI,50); S.perc(b*4+i+0.5,WOOD_LO,38)
        sleigh(S,b,vel=40)
    theme(S,BASSOON,1,TH_MIN,vel=86,st=-24,legato=0.6); theme(S,CLAR,5,TH_MIN,vel=66,st=-12,bars=(4,8),legato=0.7,harm=A_MIN)
    for b,ps in [(2,['B5','C6']),(4,['A5','E6']),(6,['C6','D6']),(8,['E6','A6'])]:   # little glockenspiel winks at the phrase ends
        for i,p in enumerate(ps): S.add(GLOCK,b*4+3+i*0.5,0.5,p,48)
    for bt,ch in [(12,CH_MIN[2]),(19,CH_MIN[3]),(26,CH_MIN[5]),(33,CH_MIN[7])]: stab(S,bt,ch,vel=92,crash=False)
    # they check in at Santa's base: warm swell, bars 10-12 (20-26 s), F - G - A major
    S.swell(STR,40,48,70,124); S.swell(HORN,40,48,74,124); S.swell(STR,48,52,124,96); S.swell(HORN,48,52,124,96)
    for b,ch,hp in [(10,['F2','C3','F3','A3','C4','F4'],['A4','C5']),(11,['G2','D3','G3','B3','D4','G4'],['B4','D5']),(12,['A2','E3','A3','C#4','E4','A4'],['C#5','E5'])]:
        pad(S,STR,b,ch,vel=70); S.add(BASS_ARCO,b*4,3.9,n(ch[0]),70); arp(S,HARP,b,ch,vel=58); sleigh(S,b,vel=46,eighths=True)
        S.add(HORN,b*4,1.9,hp[0],78); S.add(HORN,b*4+2,1.9,hp[1],82)
    S.add(TUBULAR,48,6,['A3','E4'],80); S.add(CELESTA,48,1,['A5','C#6','E6'],60)
    for b in range(13,18):
        ch=CH_MAJ[b-13]; tiptoe(S,b,ch,vel=58); sleigh(S,b,vel=42,eighths=True)
    theme(S,CELESTA,13,TH_MAJ,vel=72,bars=(0,5)); theme(S,GLOCK,13,TH_MAJ,vel=46,bars=(0,5),st=12)
    return S
def part3():   # The gadgets: the theme turns playful, C major: xylophone, flute duet, tuba oom-pah
    S=Score(3); st=3; CMAJ=[(x+3)%12 for x in A_MAJ]
    T=[(b,d,n(p)+st) for b,d,p in TH_MAJ]
    for b in range(0,18):
        ch=[n(p)+st for p in CH_MAJ[b%8]]; r=ch[0]; f=ch[1]
        S.add(TUBA,b*4,0.5,r-12 if r>45 else r,72); S.add(TUBA,b*4+2,0.5,f-12 if f>50 else f,64)
        for i in (1,3): S.add(PIZZ,b*4+i,0.3,ch[2:5],56); S.perc(b*4+i,TAMB,40)
        sleigh(S,b,vel=38,eighths=True)
    theme(S,XYLO,0,T,vel=82,legato=0.5); theme(S,FLUTE,4,T,vel=64,st=12,bars=(4,8),legato=0.8)
    theme(S,XYLO,8,T,vel=84,legato=0.5); theme(S,PICC,8,T,vel=56,st=12,legato=0.6); theme(S,FLUTE,8,T,vel=60,legato=0.8,harm=CMAJ); theme(S,GLOCK,8,T,vel=48,st=12)
    theme(S,CLAR,0,T,vel=54,st=-12,legato=0.6,harm=CMAJ,bars=(0,8))
    for bt in (0,32): S.perc(bt,TRI,62)
    theme(S,CELESTA,16,T,vel=66,bars=(0,2))
    return S
def part4():   # Where is the thief: sparse harp, the theme in pieces, a heartbeat, then the theme comes home
    S=Score(4); Am=['A2','E3','A3','C4','E4']; F=['F2','C3','F3','A3','C4']; Dm=['D3','A3','D4','F4','A4']; E=['E2','E3','G#3','B3','D4']; cyc=[Am,F,Am,Dm,Am,Am,Dm,E,Am]
    S.add(CELLO,0,36,'A2',58); S.add(BASS_ARCO,0,36,'A1',52); S.swell(CELLO,0,36,84,100); S.swell(BASS_ARCO,0,36,80,96)
    for b in range(0,9): arp(S,HARP,b,cyc[b],vel=60,st=0)
    theme(S,CELESTA,2,TH_MIN,vel=74,bars=(0,2)); theme(S,CELESTA,6,TH_MIN,vel=74,bars=(4,6)); theme(S,CLAR,4,TH_MIN,vel=60,st=-12,bars=(2,4),legato=0.85)
    for b in range(0,9): S.perc(b*4,JINGLE,32)
    S.add(TREM,36,8,['E4','G#4','B4'],56); S.add(TREM,40,4,['E5'],62); S.swell(TREM,36,44,60,120); roll(S,40,43.5,'E2',24,72)
    for b in (11,12,13):   # 22-28 s: heartbeat only
        for o in (0,2): S.add(TIMP,b*4+o,0.3,'A2',60); S.add(TIMP,b*4+o+0.5,0.3,'A2',44)
        S.add(STR,b*4,3.9,'E6',36)
    S.add(GLOCK,52,1,'E6',62); S.add(GLOCK,52.5,1,'A6',58)
    for b in range(14,18): tiptoe(S,b,CH_MIN[(b-14)+4],vel=58); sleigh(S,b,vel=40)
    theme(S,CELESTA,14,TH_MIN,vel=78,bars=(4,8)); S.add(STR,56,15,['A3','C4','E4'],48)
    return S
def part5():   # Christmas Eve: the theme in A major for full orchestra. Tutti on MERRY CHRISTMAS (26.5 s), last chord on the call line (30.5 s)
    S=Score(5)
    S.add(TUBULAR,0,6,['A3','E4'],68); pad(S,STR,0,CH_MAJ[0],vel=60,beats=8); S.swell(STR,0,8,60,96); arp(S,HARP,0,CH_MAJ[0],vel=58); arp(S,HARP,1,CH_MAJ[0],vel=60); S.add(BASS_ARCO,0,8,'A2',58)
    S.add(CELESTA,4,1,'E6',56); S.add(CELESTA,5,1,'C#6',54); S.add(CELESTA,6,2,'A5',56)
    S.swell(STR,8,40,96,116); S.swell(HORN,8,40,92,118)
    for b in range(2,10):
        ch=CH_MAJ[b-2]; pad(S,STR,b,ch,vel=62+2*(b-2)); S.add(BASS_ARCO,b*4,3.9,n(ch[0]),64); arp(S,HARP,b,ch,vel=56); sleigh(S,b,vel=42+(b-2),eighths=True)
    theme(S,HORN,2,TH_MAJ,vel=84,st=-12); theme(S,CELESTA,2,TH_MAJ,vel=62); theme(S,FLUTE,6,TH_MAJ,vel=70,bars=(4,8))
    theme(S,CELLO,2,TH_MAJ,vel=60,st=-24,harm=A_MAJ,bars=(0,8))
    # bridge 20-26.5 s (bars 10-12 + one beat): D - E - E7, everything climbing
    S.swell(STR,40,53,96,127); S.swell(HORN,40,53,96,127); S.swell(TRUMPET,44,53,70,124)
    for b,ch in [(10,['D3','A3','D4','F#4','A4']),(11,['E2','B2','E3','G#3','B3']),(12,['E2','B2','E3','G#3','D4'])]:
        pad(S,STR,b,ch,vel=72); S.add(BASS_ARCO,b*4,3.9,n(ch[0]),72); arp(S,HARP,b,ch,vel=60); sleigh(S,b,vel=50,eighths=True); march(S,b,vel=40+6*(b-10))
        S.add(HORN,b*4,3.8,[['F#4','A4'],['G#4','B4'],['B4','D5']][b-10],80)
    S.add(TRUMPET,44,8.9,['E4','G#4'],66)
    for i,p in enumerate(['E5','F#5','G#5','A5','B5','C#6','D6','E6','F#6','G#6']): S.add(FLUTE,48+i*0.5,0.5,p,72+3*i); S.add(PICC,48+i*0.5,0.5,n(p)+12,56+3*i)
    roll(S,48,53,'E2',36,112); snare_roll(S,50,53,24,90); S.add(STR,52,1,['E3','G#3','B3','D4','E5'],96); harp_gliss(S,52,53)
    # tutti: beats 53-61
    S.swell(STR,53,53.2,124,124); S.swell(HORN,53,53.2,124,124); S.swell(TRUMPET,53,53.2,118,118)
    S.perc(53,CRASH,96); S.add(TUBULAR,53,6,['A3','A4'],104,tight=True); S.add(TIMP,53,1,'A2',112,tight=True)
    for k,ch in [(0,CH_MAJ[0]),(1,CH_MAJ[1])]:
        b0=53+k*4; c=[n(p) for p in ch]
        S.add(STR,b0,3.9,c,92); S.add(CHOIR,b0,3.9,[p+12 for p in c[2:]],80); S.add(BASS_ARCO,b0,3.9,c[0]-12 if c[0]>40 else c[0],84); S.add(TROMBONE,b0,3.9,c[1:3],80); S.add(TUBA,b0,3.9,c[0]-12 if c[0]>45 else c[0],80)
        for i in range(8): S.perc(b0+i*0.5,JINGLE,64 if i%2==0 else 48)
        march(S,53/4+k,vel=58); S.add(TIMP,b0+2,0.5,c[0],86); S.add(TIMP,b0+3,0.5,c[1],80); arp(S,HARP,53/4+k,ch,vel=64)
    theme(S,TRUMPET,53/4,TH_MAJ,vel=100,st=-12,bars=(0,2)); theme(S,HORN,53/4,TH_MAJ,vel=98,st=-12,bars=(0,2),harm=A_MAJ)
    theme(S,FLUTE,53/4,TH_MAJ,vel=92,bars=(0,2)); theme(S,GLOCK,53/4,TH_MAJ,vel=72,st=12,bars=(0,2)); theme(S,PICC,53/4,TH_MAJ,vel=70,st=12,bars=(0,2))
    # final chord on the call line: beat 61 = 30.5 s
    fin=[n(p) for p in ['A2','E3','A3','C#4','E4','A4','C#5','E5']]
    S.add(STR,61,7,fin,94,tight=True); S.add(CHOIR,61,6.5,['A4','C#5','E5'],78); S.add(HORN,61,6,['A3','E4'],88); S.add(TRUMPET,61,5.5,['C#5','E5'],86); S.add(TROMBONE,61,6,['A2','E3'],84); S.add(TUBA,61,6,'A1',84); S.add(BASS_ARCO,61,7,'A1',86)
    S.swell(STR,61,68,124,84); S.swell(HORN,61,67,122,80); S.swell(TRUMPET,61,66.5,116,76)
    S.add(TIMP,61,1,'A2',114,tight=True); roll(S,62,64,'A2',70,40); S.perc(61,CRASH,88); S.add(TUBULAR,61,7,['A3','E4','A4'],106,tight=True)
    for i,p in enumerate(['A5','C#6','E6','A6','C#7','E7','A7']): S.add(CELESTA,61+i*0.25,1.5,p,72); S.add(GLOCK,61.125+i*0.25,1,p,54)
    harp_gliss(S,61,62.5,'A2','A6',vel=58)
    for i in range(8): S.perc(61+i*0.5,JINGLE,58-4*i)
    S.add(TUBULAR,65,5,['A4'],72); S.add(CELESTA,65,2,['A6','E7'],58)
    return S
def render(S,out):
    mid=out[:-4]+'.mid'; S.save(mid)
    subprocess.run(['fluidsynth','-ni','-F','/tmp/_r.wav','-r',str(SR),'-g','0.6','-R','1','-C','0','-o','synth.reverb.room-size=0.82','-o','synth.reverb.level=0.75',
                    '-o','synth.reverb.damp=0.25','-o','synth.reverb.width=1.0','-o','synth.polyphony=512',SF,mid],check=True,capture_output=True)
    w=wave.open('/tmp/_r.wav'); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
    N=36*SR; b=np.zeros((N,2),np.float32); k=min(N,len(a)); b[:k]=a[:k]
    # gentle levelling only (solo celesta is far quieter than the tutti), then the bed level the reel builders expect (about 0.22 RMS)
    win=int(2.0*SR); env=np.sqrt(np.convolve((b**2).mean(1),np.ones(win)/win,'same'))+1e-4
    g=np.clip((float(np.median(env))/env)**0.5,0.5,4.0); g=np.convolve(g,np.ones(win)/win,'same'); b*=g[:,None]
    b*=0.22/float(np.sqrt((b**2).mean())); b=np.tanh(b*1.2)/1.2
    w=wave.open(out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes()); w.close()
    r=[20*np.log10(float(np.sqrt((b[int(t*SR):int((t+2)*SR)]**2).mean()))+1e-6) for t in range(0,36,2)]
    print(out.split('/')[-1],'rms',round(float(np.sqrt((b**2).mean())),3),'peak',round(float(np.abs(b).max()),2),' '.join(f'{x:.0f}' for x in r))
if __name__=='__main__':
    d=sys.argv[1]
    for i,f in enumerate([part1,part2,part3,part4,part5],1): render(f(),f'{d}/part{i}-bed.wav')
