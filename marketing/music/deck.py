import mido, random
random.seed(4)
BPM=135; TPB=480
mid=mido.MidiFile(ticks_per_beat=TPB)
def track(ch,prog,name,vol=100,pan=64,rev=60):
    t=mido.MidiTrack(); mid.tracks.append(t)
    t.append(mido.MetaMessage('track_name',name=name))
    if ch!=9: t.append(mido.Message('program_change',channel=ch,program=prog,time=0))
    for cc,v in [(7,vol),(10,pan),(91,rev),(93,20)]: t.append(mido.Message('control_change',channel=ch,control=cc,value=v,time=0))
    return t
ev={}
def note(tr,ch,beat,dur,pitch,vel):
    # swing: offbeat eighths delayed
    frac=beat%1
    if abs(frac-0.5)<1e-6: beat=beat-0.5+2/3
    s=int(beat*TPB)+random.randint(-6,6); e=s+int(dur*TPB*0.92)
    ev.setdefault(id(tr),[]).append((s,'on',ch,pitch,max(1,min(127,vel+random.randint(-6,6)))))
    ev.setdefault(id(tr),[]).append((e,'off',ch,pitch,0))
N=lambda n:{'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}[n[:-1]]+12*(int(n[-1])+1)
vib=track(0,11,'vibes',112,70,70); cel=track(1,8,'celesta',70,90,80); pno=track(2,0,'piano',88,50,55)
bas=track(3,32,'bass',110,60,25); drm=track(9,0,'drums',96,64,35)
INTRO=4
mel=[('D5',1.5),('C5',.5),('B4',1),('A4',1),('G4',1),('A4',1),('B4',1),('G4',1),
     ('A4',.5),('B4',.5),('C5',.5),('A4',.5),('B4',1.5),('A4',.5),('G4',1),('F#4',1),('G4',2)]
b=INTRO
for rep in range(2):
    for p,d in mel:
        note(vib,0,b,d,N(p),96 if rep==0 else 104)
        if rep==1: note(cel,1,b,d,N(p)+12,70)
        b+=d
# chords per bar (rootless-ish voicings), comping on 1.5 / 3 (charleston) 
ch=[['B3','D4','F#4','A4'],['G3','B3','D4','E4'],['C4','E4','G4','A4'],['B3','D4','E4','G4']]
ch_b=[['B3','D4','F#4','A4'],['G3','B3','D4','E4'],['C4','E4','G4'],['F#3','C4','E4'],['B3','D4','E4','G4']]
bars=[(['B3','D4','F#4','A4'],),(['G3','B3','D4','E4'],),(['C4','E4','G4','A4'],['F#3','C4','E4','A4']),(['B3','D4','E4','G4'],)]
roots=[['G2','A2','B2','D3'],['E2','G2','B2','A2'],['A2','C3','D3','F#2'],['G2','D2','E2','F#2']]
for rep in range(2):
    for i in range(4):
        bar0=INTRO+(rep*4+i)*4
        chords=bars[i]
        hits=[(0,1.0),(1.5,0.5),(2,1.0),(3.5,0.5)] if len(chords)==1 else [(0,1.0),(1.5,0.5),(2,1.0),(3.5,0.5)]
        for k,(o,dd) in enumerate(hits):
            c=chords[0] if (len(chords)==1 or o<2) else chords[1]
            if k in (0,2) or random.random()<0.6:
                for p in c: note(pno,2,bar0+o,dd,N(p),62 if k%2 else 70)
        r=roots[i] if not (rep==1 and i==3) else ['G2','B2','D3','G2']
        for q in range(4): note(bas,3,bar0+q,1,N(r[q]),100 if q==0 else 88)
# final ring chord at end
endb=INTRO+32
for p in ['G3','B3','D4','F#4','A4']: note(pno,2,endb-2,2,N(p),66)
# intro: piano D7 pickup + bass walk up
for p in ['F#3','C4','E4','A4']: note(pno,2,0,1.5,N(p),66); note(pno,2,2,1.5,N(p),62)
for q,p in enumerate(['D2','E2','F#2','A2']): note(bas,3,q,1,N(p),90)
# drums: ride swing + hat on 2&4 + brushes snare light + jingle bells 8ths
for beat in range(int(endb)):
    note(drm,9,beat,0.5,51,70 if beat%2 else 62)            # ride
    if beat%2==1: note(drm,9,beat+0.5,0.25,51,48)             # skip note
    if beat%2==1: note(drm,9,beat,0.25,44,60)                 # hat pedal
    if beat>=INTRO and beat%2==1: note(drm,9,beat,0.25,38,34)  # soft snare
    note(drm,9,beat,0.25,83,58 if beat%2 else 72); note(drm,9,beat+0.5,0.25,83,50)  # jingle bells
    if beat%4==0 and beat>=INTRO: note(drm,9,beat,0.25,36,58)  # feathered kick
# intro tambourine roll start + crash on downbeat of melody
note(drm,9,INTRO,1,49,70); note(drm,9,INTRO+16,1,49,64); note(drm,9,endb-2,2,49,58)
TR={id(t):t for t in mid.tracks}
for tid,lst in ev.items():
    tr=TR[tid]
    lst.sort(key=lambda x:(x[0],0 if x[1]=='off' else 1)); last=0
    if tr is vib: tr.insert(1,mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(BPM),time=0))
    for s,k,c,p,v in lst:
        tr.append(mido.Message('note_on' if k=='on' else 'note_off',channel=c,note=p,velocity=v,time=max(0,s-last))); last=max(last,s)
mid.save('deck.mid'); print('beats',endb,'sec',endb*60/BPM)
