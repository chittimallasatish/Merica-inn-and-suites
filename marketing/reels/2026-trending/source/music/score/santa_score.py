# "Operation Bag" original score. Written for Merica Inn & Suites, Dec 21 2026. No outside melody, recording or loop is used.
# One Santa theme (8 bars) carried through five 36 s cues, 120 BPM so every picture cut (0.5 s grid) lands on a beat.
# Performed with the FluidR3 GM sample set (real sampled instruments, MIT licence) through fluidsynth.
# Usage: python3 santa_score.py <outdir>   -> part1-bed.wav ... part5-bed.wav (36.0 s each) + .mid files
import mido, subprocess, sys, wave, numpy as np
SF='/usr/share/sounds/sf2/FluidR3_GM.sf2'; TPB=480; SR=44100
NAMES={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def n(s):
    p=NAMES[s[0]]; i=1
    while s[i] in '#b': p+=1 if s[i]=='#' else -1; i+=1
    return p+12*(int(s[i:])+1)
# GM programs
CELESTA,GLOCK,MUSICBOX,XYLO,TUBULAR=8,9,10,13,14
CELLO,BASS_ARCO,TREM,PIZZ,HARP,TIMP,STR,CHOIR=42,43,44,45,46,47,48,52
TUBA,HORN,BASSOON,CLAR,PICC,FLUTE=58,60,70,71,72,73
JINGLE,TAMB,TRI,WOOD_HI,WOOD_LO,CRASH,SNARE=83,54,81,76,77,49,38
class Score:
    def __init__(s): s.ev=[]; s.prog={}
    def ch(s,prog):
        if prog not in s.prog:
            c=len(s.prog); c=c+1 if c>=9 else c; s.prog[prog]=c
        return s.prog[prog]
    def add(s,prog,beat,dur,pitch,vel=80):
        for p in (pitch if isinstance(pitch,(list,tuple)) else [pitch]):
            if isinstance(p,str): p=n(p)
            c=9 if prog=='perc' else s.ch(prog)
            s.ev.append((int(round(beat*TPB)),1,c,p,int(max(1,min(127,vel))))); s.ev.append((int(round((beat+dur)*TPB))-1,0,c,p,0))
    def perc(s,beat,note,vel=70): s.add('perc',beat,0.2,note,vel)
    def save(s,f):
        m=mido.MidiFile(ticks_per_beat=TPB); t=mido.MidiTrack(); m.tracks.append(t)
        t.append(mido.MetaMessage('set_tempo',tempo=500000,time=0))
        for prog,c in s.prog.items(): t.append(mido.Message('program_change',channel=c,program=prog,time=0))
        last=0
        for tick,on,c,p,v in sorted(s.ev,key=lambda e:(e[0],e[1])):
            t.append(mido.Message('note_on' if on else 'note_off',channel=c,note=p,velocity=v,time=tick-last)); last=tick
        m.save(f)
# ---- the Santa theme: (beat offset inside the 8 bars, length, note). Minor = mystery; major = Christmas morning.
TH_MIN=[(0,.5,'E5'),(.5,.5,'A5'),(1,.5,'C6'),(1.5,.5,'B5'),(2,1,'A5'),(3,1,'E5'),
        (4,.5,'F5'),(4.5,.5,'A5'),(5,.5,'D6'),(5.5,.5,'C6'),(6,2,'B5'),
        (8,.5,'E5'),(8.5,.5,'A5'),(9,.5,'C6'),(9.5,.5,'B5'),(10,1,'A5'),(11,1,'C6'),
        (12,1.5,'E6'),(13.5,.5,'D6'),(14,.5,'C6'),(14.5,.5,'B5'),(15,1,'A5'),
        (16,.5,'D6'),(16.5,.5,'C6'),(17,.5,'B5'),(17.5,.5,'A5'),(18,1,'G#5'),(19,1,'E5'),
        (20,.5,'F5'),(20.5,.5,'G#5'),(21,.5,'B5'),(21.5,.5,'D6'),(22,2,'C6'),
        (24,.5,'A5'),(24.5,.5,'C6'),(25,.5,'E6'),(25.5,.5,'D6'),(26,1,'C6'),(27,1,'B5'),
        (28,3,'A5')]
def major(th): return [(b,d,p.replace('C','C#').replace('F','F#') if '#' not in p else p) for b,d,p in th]
TH_MAJ=major(TH_MIN)
CH_MIN=[['A2','E3','A3','C4','E4'],['D3','A3','D4','F4'],['A2','E3','A3','C4','E4'],['A2','E3','A3','C4','E4'],
        ['D3','A3','D4','F4'],['E2','E3','G#3','B3','D4'],['A2','E3','A3','C4','E4'],['A2','E3','A3','C4','E4']]
CH_MAJ=[[p.replace('C','C#').replace('F','F#') if '#' not in p else p for p in c] for c in CH_MIN]
def tr(p,st): return (n(p) if isinstance(p,str) else p)+st
def theme(S,prog,bar,th,vel=78,st=0,bars=(0,8),stretch=1.0,legato=0.95):
    for b,d,p in th:
        if bars[0]*4<=b<bars[1]*4: S.add(prog,bar*4+(b-bars[0]*4)*stretch,d*stretch*legato,tr(p,st),vel)
def tiptoe(S,bar,ch,vel=62,st=0,prog=PIZZ):   # root, fifth, octave, fifth: the sneaking bass
    r=tr(ch[0],st); f=tr(ch[1],st)
    for i,p in enumerate([r,f,r+12,f]): S.add(prog,bar*4+i,0.45,p,vel-(0 if i==0 else 8))
def pad(S,prog,bar,ch,vel=50,beats=4,st=0,top=None):
    S.add(prog,bar*4,beats*0.98,[tr(p,st) for p in (ch[1:] if top is None else ch[1:top])],vel)
def arp(S,prog,bar,ch,vel=55,st=0):
    seq=[ch[0],ch[1],ch[2],ch[3],ch[2+ (1 if len(ch)>4 else 0)] if len(ch)>3 else ch[1],ch[3],ch[2],ch[1]]
    for i,p in enumerate(seq): S.add(prog,bar*4+i*0.5,0.9,tr(p,st)+12,vel-(i%2)*6)
def sleigh(S,bar,vel=46,eighths=False):
    for i in range(8 if eighths else 4):
        b=bar*4+i*(0.5 if eighths else 1); S.perc(b,JINGLE,vel if i%(2 if eighths else 1)==0 else vel-12)
def roll(S,b0,b1,pitch='A2',v0=30,v1=100):
    k=int((b1-b0)/0.125)
    for i in range(k): S.add(TIMP,b0+i*0.125,0.12,pitch,v0+(v1-v0)*i/max(1,k-1))
def stab(S,beat,ch,vel=105,crash=True,st=0):
    S.add(STR,beat,0.35,[tr(p,st) for p in ch],vel); S.add(TIMP,beat,0.6,tr(ch[0],st),vel); S.add(PIZZ,beat,0.3,[tr(p,st) for p in ch[:3]],vel)
    if crash: S.perc(beat,CRASH,vel-25)

def part1():   # The bag is gone: theme alone in the dark, the flight south, the hit, the theme with sleigh bells
    S=Score()
    S.add(TUBULAR,0,6,['A3','E4'],64); S.add(CELLO,0,16,'A2',44); S.add(CELLO,16,15.5,'A2',50)
    theme(S,CELESTA,0,TH_MIN,vel=74)
    for b in range(2,8): tiptoe(S,b,CH_MIN[b],vel=56)
    for b in range(4,8): theme(S,HARP,b,TH_MIN,vel=50,st=-12,bars=(b,b+1))
    # flight: bars 8-10 (16-22 s)
    for b,ch,hp in [(8,['A2','E3','A3','C4','E4'],'A4'),(9,['F2','C3','F3','A3','C4'],'C5'),(10,['E2','B2','E3','G#3','B3'],'E5')]:
        pad(S,STR,b,ch,vel=58+6*(b-8)); S.add(BASS_ARCO,b*4,3.9,tr(ch[0],0),60+6*(b-8)); S.add(HORN,b*4,3.8,hp,66+7*(b-8)); arp(S,HARP,b,ch,vel=52)
    S.add(HORN,43,1.2,'B4',84); roll(S,40,44.6,'E2',30,104); S.add(TREM,40,4.6,['E4','G#4','B4','E5'],70)
    stab(S,45.6,['A2','E3','A3','C4','E4','A4']); S.add(TUBULAR,45.6,5,['A3','A4'],96)
    # after the hit: the theme walks on, with sleigh bells
    for b in range(12,18):
        k=b-12; tiptoe(S,b,CH_MIN[k],vel=60)
        if b>12: sleigh(S,b,vel=44)
    theme(S,CELESTA,12,TH_MIN,vel=78,bars=(0,6)); theme(S,GLOCK,12,TH_MIN,vel=50,bars=(0,6),st=12)
    S.add(STR,68,3.5,['A3','C4','E4'],46)
    return S
def part2():   # Undercover: a caper walk. Bassoon carries the theme, freeze-frame stabs on 6.0 / 9.5 / 13.0 / 16.5 s
    S=Score()
    for b in range(0,10):
        ch=CH_MIN[(b-1)%8] if b else CH_MIN[0]; r=n(ch[0]); f=n(ch[1])
        for i,p in enumerate([r,r+12,f,r+12,r,r+12,f,f+12]): S.add(PIZZ,b*4+i*0.5,0.3,p,64-(i%2)*10)
        for i in (1,3): S.perc(b*4+i,WOOD_HI,52); S.perc(b*4+i+0.5,WOOD_LO,40)
        sleigh(S,b,vel=40)
    theme(S,BASSOON,1,TH_MIN,vel=84,st=-24,legato=0.6); theme(S,CLAR,5,TH_MIN,vel=62,st=-12,bars=(4,8),legato=0.7)
    for bt,ch in [(12,CH_MIN[2]),(19,CH_MIN[3]),(26,CH_MIN[5]),(33,CH_MIN[7])]: stab(S,bt,ch,vel=92,crash=False)
    # they check in at Santa's base: warm swell, bars 10-12 (20-26 s)
    for b,ch,hp in [(10,['F2','C3','F3','A3','C4'],'A4'),(11,['G2','D3','G3','B3','D4'],'B4'),(12,['A2','E3','A3','C#4','E4'],'C#5')]:
        pad(S,STR,b,ch,vel=62+5*(b-10)); S.add(BASS_ARCO,b*4,3.9,ch[0],64); S.add(HORN,b*4,3.8,hp,70+5*(b-10)); arp(S,HARP,b,ch,vel=56); sleigh(S,b,vel=44,eighths=True)
    S.add(TUBULAR,48,6,['A3','E4'],74)
    for b in range(13,18):
        ch=CH_MIN[b-13]; tiptoe(S,b,ch,vel=58); sleigh(S,b,vel=40)
    theme(S,CELESTA,13,TH_MIN,vel=70,bars=(0,4)); S.add(STR,68,3.5,['A3','C4','E4'],44)
    return S
def part3():   # The gadgets: the theme turns playful, C major, oom-pah and xylophone
    S=Score(); st=3
    for b in range(0,18):
        ch=CH_MAJ[b%8]; r=tr(ch[0],st); f=tr(ch[1],st)
        S.add(TUBA,b*4,0.5,r-12 if r>45 else r,70); S.add(TUBA,b*4+2,0.5,f-12 if f>50 else f,62)
        for i in (1,3): S.add(PIZZ,b*4+i,0.3,[tr(p,st) for p in ch[2:5]],56)
        sleigh(S,b,vel=38,eighths=True)
    theme(S,XYLO,0,TH_MAJ,vel=80,st=st,legato=0.5); theme(S,FLUTE,4,TH_MAJ,vel=62,st=st+12,bars=(4,8),legato=0.8)
    theme(S,XYLO,8,TH_MAJ,vel=82,st=st,legato=0.5); theme(S,PICC,8,TH_MAJ,vel=54,st=st+12,legato=0.6); theme(S,GLOCK,8,TH_MAJ,vel=46,st=st+12,bars=(0,8))
    for bt in (0,34): S.perc(bt,TRI,60)
    S.add(STR,68,3.5,[tr(p,st) for p in ['A3','C#4','E4']],46)
    return S
def part4():   # Where is the thief: sparse harp, theme in pieces, heartbeat, then the theme comes home
    S=Score(); Am=['A2','E3','A3','C4','E4']; F=['F2','C3','F3','A3','C4']; Dm=['D3','A3','D4','F4']; E=['E2','E3','G#3','B3','D4']; cyc=[Am,F,Am,Dm,Am,Am,Dm,E,Am]
    S.add(CELLO,0,36,'A2',46)
    for b in range(0,9): arp(S,HARP,b,cyc[b],vel=58,st=-12)
    theme(S,CELESTA,2,TH_MIN,vel=72,bars=(0,2)); theme(S,CELESTA,6,TH_MIN,vel=72,bars=(4,6)); theme(S,CLAR,4,TH_MIN,vel=56,st=-12,bars=(2,4),legato=0.8)
    S.add(TREM,36,8,['E4','G#4','B4'],52); S.add(TREM,40,4,['E5'],60); roll(S,40,43.5,'E2',24,70)
    for b in (11,12,13):   # 22-28 s: heartbeat only
        for o in (0,2): S.add(TIMP,b*4+o,0.3,'A2',58); S.add(TIMP,b*4+o+0.5,0.3,'A2',44)
        S.add(STR,b*4,3.9,'E6',30)
    S.add(GLOCK,52,1,'E6',60); S.add(GLOCK,52.5,1,'A6',56)
    for b in range(14,18): tiptoe(S,b,CH_MIN[(b-14)+4 if b<17 else 7],vel=58); sleigh(S,b,vel=40)
    theme(S,CELESTA,14,TH_MIN,vel=76,bars=(4,8)); S.add(STR,56,15,['A3','C4','E4'],44)
    return S
def part5():   # Christmas Eve: the theme in A major, horns and strings, bells, the big chord on MERRY CHRISTMAS (26.5 s) and the last chord on the call line (30.5 s)
    S=Score()
    S.add(TUBULAR,0,6,['A3','E4'],66); pad(S,STR,0,CH_MAJ[0],vel=48,beats=8); arp(S,HARP,0,CH_MAJ[0],vel=56); arp(S,HARP,1,CH_MAJ[0],vel=58); S.add(BASS_ARCO,0,8,'A2',52)
    for b in range(2,10):
        ch=CH_MAJ[b-2]; pad(S,STR,b,ch,vel=54+2*(b-2)); S.add(BASS_ARCO,b*4,3.9,ch[0],60); arp(S,HARP,b,ch,vel=54); sleigh(S,b,vel=42+ (b-2),eighths=True)
    theme(S,HORN,2,TH_MAJ,vel=80,st=-12); theme(S,CELESTA,2,TH_MAJ,vel=62); theme(S,STR,6,TH_MAJ,vel=66,bars=(4,8))
    # bridge 20-26.5 s (bars 10-12 + one beat), building
    for b,ch in [(10,['D3','A3','D4','F#4','A4']),(11,['E2','B2','E3','G#3','B3']),(12,['E2','B2','E3','G#3','D4'])]:
        pad(S,STR,b,ch,vel=64+6*(b-10)); S.add(BASS_ARCO,b*4,3.9,ch[0],66); arp(S,HARP,b,ch,vel=58); sleigh(S,b,vel=48,eighths=True); S.add(HORN,b*4,3.8,['F#4','G#4','B4'][b-10],74+5*(b-10))
    for i,p in enumerate(['E5','F#5','G#5','A5','B5','C#6','D6','E6','F#6','G#6']): S.add(STR,48+i*0.5,0.5,p,70+3*i)
    roll(S,48,53,'E2',36,110); S.add(STR,52,1,['E3','G#3','B3','D4','E5'],92); S.perc(52,JINGLE,60); S.perc(52.5,JINGLE,60)
    # tutti: beats 53-61
    S.perc(53,CRASH,92); S.add(TUBULAR,53,6,['A3','A4'],100); S.add(TIMP,53,1,'A2',110)
    for k,ch in [(0,CH_MAJ[0]),(1,CH_MAJ[1])]:
        b0=53+k*4; S.add(STR,b0,3.9,[n(p) for p in ch],88); S.add(CHOIR,b0,3.9,[n(p)+12 for p in ch[2:]],74); S.add(BASS_ARCO,b0,3.9,ch[0],80)
        for i in range(8): S.perc(b0+i*0.5,JINGLE,62 if i%2==0 else 48)
        S.add(TIMP,b0+2,0.5,ch[0],84)
    theme(S,HORN,53/4,TH_MAJ,vel=100,st=-12,bars=(0,2)); theme(S,STR,53/4,TH_MAJ,vel=92,bars=(0,2)); theme(S,GLOCK,53/4,TH_MAJ,vel=70,st=12,bars=(0,2))
    # final chord on the call line: beat 61 = 30.5 s
    fin=['A2','E3','A3','C#4','E4','A4']
    S.add(STR,61,7,[n(p) for p in fin]+[n('C#5'),n('E5')],90); S.add(CHOIR,61,6.5,['A4','C#5','E5'],72); S.add(HORN,61,6,['A3','E4'],84); S.add(BASS_ARCO,61,7,'A1',84)
    S.add(TIMP,61,1,'A2',112); S.perc(61,CRASH,84); S.add(TUBULAR,61,7,['A3','E4','A4'],104)
    for i,p in enumerate(['A5','C#6','E6','A6','C#7','E7','A7']): S.add(CELESTA,61+i*0.25,1.5,p,70); S.add(GLOCK,61.125+i*0.25,1,p,52)
    for i in range(6): S.perc(61+i*0.5,JINGLE,56-5*i)
    S.add(TUBULAR,65,5,['A4'],70); S.add(CELESTA,65,2,['A6','E7'],56)
    return S
def render(S,out):
    mid=out[:-4]+'.mid'; S.save(mid)
    subprocess.run(['fluidsynth','-ni','-F','/tmp/_r.wav','-r',str(SR),'-g','0.7','-R','1','-C','0',SF,mid],check=True,capture_output=True)
    w=wave.open('/tmp/_r.wav'); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
    N=36*SR; b=np.zeros((N,2),np.float32); k=min(N,len(a)); b[:k]=a[:k]
    # even the cue out (bars alone are much quieter than tutti), then set the bed level the reel builders expect (about 0.22 RMS)
    win=int(1.5*SR); env=np.sqrt(np.convolve((b**2).mean(1),np.ones(win)/win,'same'))+1e-4
    g=np.clip((0.2/env)**0.55,0.6,4.5); g=np.convolve(g,np.ones(win)/win,'same'); b*=g[:,None]
    b*=0.22/float(np.sqrt((b**2).mean())); b=np.tanh(b*1.2)/1.2
    w=wave.open(out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(b,-1,1)*32767).astype(np.int16).tobytes()); w.close()
    r=[20*np.log10(float(np.sqrt((b[int(t*SR):int((t+2)*SR)]**2).mean()))+1e-6) for t in range(0,36,2)]
    print(out.split('/')[-1],'rms',round(float(np.sqrt((b**2).mean())),3),'peak',round(float(np.abs(b).max()),2),' '.join(f'{x:.0f}' for x in r))
if __name__=='__main__':
    d=sys.argv[1]
    for i,f in enumerate([part1,part2,part3,part4,part5],1): render(f(),f'{d}/part{i}-bed.wav')
