# "Operation Bag" original score, third pass: built up from a four-note idea (E A C B), the way a modern film score
# is built: ticking pulse, a string pattern that never stops, low brass swells, big drums, slow simple chords, one long
# climb, silence before the hit, a single piano at the end. All notes are ours; no outside melody, recording or loop.
# Uses the classes and the gadgets cue (part 3) from santa_score.py.  Usage: python3 santa_score_epic.py <outdir>
import sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from santa_score import *
PIANO=0; PAN[PIANO]=60
KICK,RIM,TOM_LO,TOM_MID=36,37,41,45
Am=['A2','E3','A3','C4','E4']; F=['F2','C3','F3','A3','C4']; C=['C3','G3','C4','E4','G4']; G=['G2','D3','G3','B3','D4']
E=['E2','B2','E3','G#3','B3']; A=['A2','E3','A3','C#4','E4']; Fsm=['F#2','C#3','F#3','A3','C#4']; D=['D3','A3','D4','F#4','A4']
def ost(S,bar,ch,vel=60,sixteenths=False,prog=STR,st=0):      # the string pattern that never stops
    c=[n(p)+st for p in ch]; seq=[c[2],c[2],c[3],c[2],c[4],c[2],c[3],c[2]]
    if sixteenths: seq=[x for p in seq for x in (p,p)]
    d=0.25 if sixteenths else 0.5
    for i,p in enumerate(seq): S.add(prog,bar*4+i*d,d*0.55,p,vel+(8 if i%(4 if sixteenths else 2)==0 else 0)-(4 if i%2 else 0))
def tick(S,bar,vel=34):
    for i in range(8): S.perc(bar*4+i*0.5,RIM,vel+(6 if i%2==0 else 0))
def drums(S,bar,vel=80,fill=False):
    for o in (0,1.5,2.5): S.perc(bar*4+o,KICK,vel); S.add(TIMP,bar*4+o,0.4,'A1' if o==0 else 'E2',vel-10)
    for o in ((3,3.25,3.5,3.75) if fill else (3,3.5)): S.perc(bar*4+o,TOM_LO if o<3.5 else TOM_MID,vel-12)
def low_brass(S,bar,ch,vel=76,beats=4):
    c=[n(p) for p in ch]; S.add(TROMBONE,bar*4,beats*0.97,[c[0],c[1]],vel); S.add(TUBA,bar*4,beats*0.97,c[0]-12 if c[0]>40 else c[0],vel); S.add(BASS_ARCO,bar*4,beats*0.97,c[0]-12 if c[0]>40 else c[0],vel)
def line(S,prog,bar,notes,vel=80,st=0):
    b=bar*4
    for p,d in notes: S.add(prog,b,d*0.96,n(p)+st,vel); b+=d
HERO={'Am':[('E4',2),('A4',2),('C5',3),('B4',1)],'F':[('A4',4),('C5',2),('A4',2)],'C':[('E4',2),('G4',2),('C5',3),('D5',1)],'G':[('B4',4),('D5',2),('B4',2)]}
def part1():   # The bag is gone
    S=Score(11)
    S.add(CELLO,0,45,'A2',60); S.add(BASS_ARCO,0,45,'A1',58); S.swell(CELLO,0,45,64,120); S.swell(BASS_ARCO,0,45,64,120)
    for b in range(0,11): tick(S,b,vel=44+2*b)
    line(S,PIANO,0,[('E5',1),('A5',1),('C6',1),('B5',5)],vel=98); line(S,PIANO,0,[('E4',1),('A4',1),('C5',1),('B4',5)],vel=84); line(S,PIANO,2,[('E5',1),('A5',1),('C6',1),('B5',1),('A5',4)],vel=98); line(S,PIANO,2,[('E4',1),('A4',1),('C5',1),('B4',1),('A4',4)],vel=84); S.add(TUBULAR,0,6,['A2','A3'],96); S.perc(0,KICK,100)
    prog=[Am,Am,Am,Am,F,F,C,C,G,G,E]
    S.swell(STR,8,45.4,60,127); S.swell(HORN,16,45.4,70,127); S.swell(TROMBONE,24,45.4,64,127); S.swell(TUBA,24,45.4,64,124)
    for b in range(2,11):
        ost(S,b,prog[b],vel=52+3*b,sixteenths=b>=8)
        if b>=4: sleigh(S,b,vel=34+2*b,eighths=True)
        if b>=6: low_brass(S,b,prog[b],vel=66+3*b); drums(S,b,vel=62+4*b,fill=b>=9)
    line(S,HORN,4,HERO['F']+HERO['C']+HERO['G'],vel=84); line(S,CELESTA,4,HERO['F']+HERO['C'],vel=58,st=24)
    line(S,HORN,10,[('E4',1),('G#4',1),('B4',1),('E5',1.4)],vel=96); line(S,TRUMPET,10,[('E4',1),('G#4',1),('B4',1),('E5',1.4)],vel=84); S.swell(TRUMPET,40,45.4,80,124)
    snare_roll(S,40,45.4,24,96); roll(S,42,45.4,'E2',40,110)
    # silence, then the hit at 22.8 s (beat 45.6)
    for p in (STR,HORN,TROMBONE,TUBA,TRUMPET,CELLO,BASS_ARCO): S.swell(p,45.6,45.8,124,124)
    S.add(TROMBONE,45.6,2.2,['A1','A2','E3'],112,tight=True); S.add(TUBA,45.6,2.2,'A1',112,tight=True); S.add(HORN,45.6,2.2,['A3','E4'],108,tight=True); S.add(TRUMPET,45.6,1.6,['A4','E5'],100,tight=True)
    S.add(STR,45.6,2.2,[n(p) for p in Am]+[n('A4')],108,tight=True); S.add(TIMP,45.6,1,'A1',118,tight=True); S.perc(45.6,KICK,120); S.perc(45.6,CRASH,100); S.add(TUBULAR,45.6,5,['A3','A4'],100,tight=True)
    # Santa follows: full pattern, the four notes on horns and trumpets
    P2=[Am,Am,F,F,C,G]
    for i,b in enumerate(range(12,18)):
        ost(S,b,P2[i],vel=78,sixteenths=True); low_brass(S,b,P2[i],vel=88); drums(S,b,vel=92,fill=i%2==1); sleigh(S,b,vel=52,eighths=True); tick(S,b,vel=40)
    line(S,HORN,12,HERO['Am']+HERO['F']+[('E4',2),('G4',2),('B4',2),('D5',2)],vel=100); line(S,TRUMPET,12,HERO['Am']+HERO['F']+[('E4',2),('G4',2),('B4',2),('D5',2)],vel=88)
    S.add(CHOIR,48,8,['A4','C5','E5'],70); S.add(CHOIR,56,8,['A4','C5','F5'],72); S.add(CHOIR,64,4,['G4','C5','E5'],74); S.add(CHOIR,68,4,['G4','B4','D5'],74)
    return S
def part2():   # Undercover: a low pulse, the four notes in the basses, stabs on the freeze frames, a warm lift at the base
    S=Score(12); prog=[Am,Am,Am,Am,F,F,C,C,G,G]
    for b in range(0,10):
        tick(S,b,vel=38); ost(S,b,prog[b],vel=58+2*b,prog=PIZZ); sleigh(S,b,vel=40)
        r=n(prog[b][0]); r=r-12 if r>40 else r
        for i in range(8): S.add(CELLO,b*4+i*0.5,0.3,r+12,62+(8 if i%4==0 else 0))
        if b>=4: ost(S,b,prog[b],vel=50+2*b); drums(S,b,vel=60+2*b)
    S.swell(STR,16,40,70,110)
    line(S,BASSOON,1,[('E3',1),('A3',1),('C4',1),('B3',1),('A3',4)],vel=88); line(S,BASSOON,4,HERO['F'],vel=84,st=-12); line(S,HORN,6,HERO['C']+HERO['G'],vel=80); line(S,CLAR,6,HERO['C']+HERO['G'],vel=62,st=12)
    line(S,PIANO,0,[('E5',1),('A5',1),('C6',1),('B5',1)],vel=66)
    for bt,ch in [(12,Am),(19,F),(26,C),(33,G)]:
        c=[n(p) for p in ch]; S.add(TROMBONE,bt,0.6,c[:2],100,tight=True); S.add(PIZZ,bt,0.3,c,100,tight=True); S.perc(bt,KICK,112); S.add(TIMP,bt,0.6,c[0],104,tight=True)
    # they check in at Santa's base (20-26 s): F - G - A major, everything opens up
    S.swell(STR,40,48,80,127); S.swell(HORN,40,48,80,127); S.swell(STR,48,52,127,100); S.swell(HORN,48,52,127,100)
    for b,ch,hp in [(10,F+['F4'],['A4','C5']),(11,G+['G4'],['B4','D5']),(12,A+['A4'],['C#5','E5'])]:
        pad(S,STR,b,ch,vel=76); low_brass(S,b,ch,vel=76); arp(S,HARP,b,ch,vel=58); sleigh(S,b,vel=48,eighths=True); S.add(HORN,b*4,1.9,hp[0],84); S.add(HORN,b*4+2,1.9,hp[1],88)
    S.add(TUBULAR,48,6,['A3','E4'],84); S.perc(48,CRASH,70); S.add(CHOIR,48,4,['A4','C#5','E5'],70)
    for b in range(13,18): ost(S,b,A if b%2 else Fsm,vel=58,prog=PIZZ); tick(S,b,vel=34); sleigh(S,b,vel=42,eighths=True)
    line(S,PIANO,13,[('E5',1),('A5',1),('C#6',1),('B5',1),('A5',4)],vel=70)
    return S
def part4():   # Where is the thief: a clock, a piano, the strings climbing one layer at a time, then only a heartbeat
    S=Score(14); prog=[Am,Am,F,F,C,C,G,G,E,E]
    S.add(CELLO,0,44,'A2',58); S.add(BASS_ARCO,0,44,'A1',54); S.swell(CELLO,0,44,70,118); S.swell(BASS_ARCO,0,44,70,116)
    for b in range(0,11): tick(S,b,vel=34+2*b)
    line(S,PIANO,0,[('E5',1),('A5',1),('C6',1),('B5',5)],vel=72); line(S,PIANO,2,[('A5',1),('C6',1),('E6',1),('D6',1),('C6',4)],vel=72); line(S,PIANO,4,[('E5',1),('G5',1),('C6',1),('B5',1),('G5',4)],vel=74); line(S,PIANO,6,[('D5',1),('G5',1),('B5',1),('A5',1),('G5',4)],vel=74)
    S.swell(STR,8,44,56,124)
    for b in range(2,10):
        ost(S,b,prog[b],vel=50+3*b,sixteenths=b>=8); S.perc(b*4,JINGLE,34)
        if b>=4: pad(S,TREM,b,prog[b],vel=46+3*b,lo=2)
        if b>=6: low_brass(S,b,prog[b],vel=60+3*b); S.perc(b*4,KICK,70+4*b); S.perc(b*4+2.5,KICK,60+4*b)
    S.swell(TREM,16,44,60,124); S.swell(TROMBONE,24,44,64,120); S.swell(TUBA,24,44,64,118)
    line(S,HORN,6,HERO['G']+[('E4',2),('G#4',2),('B4',4)],vel=84); S.swell(HORN,24,44,70,124); roll(S,40,43.5,'E2',30,96); ost(S,10,E,vel=84,sixteenths=True)
    for b in (11,12,13):   # 22-28 s: heartbeat only
        for o in (0,2): S.perc(b*4+o,KICK,84); S.perc(b*4+o+0.5,KICK,62); S.add(TIMP,b*4+o,0.3,'A1',56)
        S.add(STR,b*4,3.9,'E6',44)
    S.swell(STR,44,56,60,60); line(S,PIANO,12,[('E5',1),('A5',1),('C6',1),('B5',5)],vel=60)
    for b in range(14,18): ost(S,b,Am if b<16 else F,vel=64); tick(S,b,vel=38); sleigh(S,b,vel=42)
    S.swell(STR,56,72,80,110); line(S,HORN,14,HERO['Am']+HERO['F'],vel=80)
    return S
def part5():   # Christmas Eve: one piano, then the whole orchestra lifts the same four notes. Tutti 26.5 s, last chord 30.5 s
    S=Score(15); MAJ={'A':[('E4',1),('A4',1),('C#5',1.5),('B4',.5)],'Fsm':[('A4',2),('C#5',2)],'D':[('F#4',1),('A4',1),('D5',1.5),('C#5',.5)],'E':[('B4',2),('E5',2)]}
    full=MAJ['A']+MAJ['Fsm']+MAJ['D']+MAJ['E']; prog=[A,Fsm,D,E]
    line(S,PIANO,0,[('E5',1),('A5',1),('C#6',1),('B5',1),('A5',4)],vel=98); line(S,PIANO,0,[('E4',1),('A4',1),('C#5',1),('B4',1),('A4',4)],vel=84); S.add(STR,0,8,['A2','A3','E4'],70); S.swell(STR,0,8,80,104); S.add(TUBULAR,0,6,'A3',84)
    S.swell(STR,8,53,84,127); S.swell(HORN,24,53,80,127); S.swell(TROMBONE,24,53,70,127); S.swell(TUBA,24,53,70,124); S.swell(CELLO,8,53,84,124)
    for b in range(2,13):
        ch=prog[(b-2)%4] if b<12 else E
        if b<6: line(S,PIANO,b,MAJ[['A','Fsm','D','E'][(b-2)%4]],vel=96,st=12); line(S,PIANO,b,MAJ[['A','Fsm','D','E'][(b-2)%4]],vel=80)
        ost(S,b,ch,vel=50+3*b,sixteenths=b>=10); arp(S,HARP,b,ch,vel=54); sleigh(S,b,vel=38+2*b,eighths=True); S.add(CELLO,b*4,3.9,n(ch[0]),64)
        if b>=6: low_brass(S,b,ch,vel=62+3*b); drums(S,b,vel=58+4*b,fill=b>=10); tick(S,b,vel=36)
    line(S,HORN,6,full,vel=86); line(S,CELESTA,6,full,vel=60,st=24); line(S,HORN,10,MAJ['A']+MAJ['Fsm'],vel=94); line(S,TRUMPET,10,MAJ['A']+MAJ['Fsm'],vel=80); S.swell(TRUMPET,40,53,76,124)
    line(S,HORN,12,[('E4',1),('G#4',1),('B4',1),('D5',1),('E5',1)],vel=100); line(S,TRUMPET,12,[('E4',1),('G#4',1),('B4',1),('D5',1),('E5',1)],vel=90)
    snare_roll(S,48,53,24,98); roll(S,50,53,'E2',40,114); harp_gliss(S,52,53)
    # tutti: beats 53-61 (26.5-30.5 s): A then D
    S.perc(53,CRASH,100); S.perc(53,KICK,120); S.add(TUBULAR,53,6,['A3','A4'],106,tight=True)
    for k,ch in [(0,A),(1,D)]:
        b0=53+k*4; c=[n(p) for p in ch]; bb=53/4+k
        S.add(STR,b0,3.9,c+[c[-1]+12],96); S.add(CHOIR,b0,3.9,[p+12 for p in c[2:]],84); low_brass(S,bb,ch,vel=100); ost(S,bb,ch,vel=84,sixteenths=True,st=12); drums(S,bb,vel=104,fill=True)
        for i in range(8): S.perc(b0+i*0.5,JINGLE,66 if i%2==0 else 50)
    line(S,TRUMPET,53/4,MAJ['A']+MAJ['D'],vel=104,st=12); line(S,HORN,53/4,MAJ['A']+MAJ['D'],vel=104); line(S,GLOCK,53/4,MAJ['A']+MAJ['D'],vel=70,st=24)
    # last chord on the call line, then the piano alone again
    fin=[n(p) for p in ['A2','E3','A3','C#4','E4','A4','C#5','E5']]
    for p in (STR,HORN,TROMBONE,TUBA,TRUMPET): S.swell(p,61,68,124,70)
    S.add(STR,61,7,fin,96,tight=True); S.add(CHOIR,61,6.5,['A4','C#5','E5'],80); S.add(HORN,61,6,['A3','E4'],92); S.add(TRUMPET,61,5.5,['C#5','E5'],88); S.add(TROMBONE,61,6,['A2','E3'],90); S.add(TUBA,61,6,'A1',90); S.add(BASS_ARCO,61,7,'A1',88)
    S.add(TIMP,61,1,'A1',116,tight=True); S.perc(61,KICK,122); S.perc(61,CRASH,92); S.add(TUBULAR,61,7,['A3','E4','A4'],108,tight=True); roll(S,62,64,'A2',70,36)
    for i in range(8): S.perc(61+i*0.5,JINGLE,60-4*i)
    line(S,PIANO,65/4,[('E6',1),('A6',1),('C#7',1),('B6',1),('A6',2)],vel=66); harp_gliss(S,61,62.5,'A2','A6',vel=58)
    return S
if __name__=='__main__':
    import santa_score as base
    d=sys.argv[1]
    for i,f in enumerate([part1,part2,base.part3,part4,part5],1): render(f(),f'{d}/part{i}-bed.wav')
