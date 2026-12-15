"""Build a short Christmas arrangement as MIDI and render to a mastered WAV.
usage: python3 carol.py <tune> <seconds> <out.wav>"""
import mido, random, sys, subprocess
random.seed(11)
NOTE={'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11}
def N(n): return NOTE[n[:-1]]+12*(int(n[-1])+1)
TUNES={
 # melody [(note,beats)], chords per bar [(voicing, bass-walk)], bpm, swing
 'jingle':dict(bpm=150,swing=False,mel=[('B4',1),('B4',1),('B4',2),('B4',1),('B4',1),('B4',2),('B4',1),('D5',1),('G4',1.5),('A4',.5),('B4',4),
      ('C5',1),('C5',1),('C5',1.5),('C5',.5),('C5',1),('B4',1),('B4',1),('B4',.5),('B4',.5),('B4',1),('A4',1),('A4',1),('B4',1),('A4',2),('D5',2)],
      bars=[(['B3','D4','G4'],['G2','D3','G2','D3']),(['B3','D4','G4'],['G2','D3','G2','B2']),(['B3','D4','G4'],['G2','D3','G2','D3']),(['B3','D4','G4'],['G2','A2','B2','D3']),
            (['C4','E4','G4'],['C3','G2','C3','E3']),(['B3','D4','G4'],['G2','D3','G2','B2']),(['C#4','E4','G4'],['A2','E2','A2','C#3']),(['C4','D4','F#4'],['D3','A2','D3','F#2'])],
      lead=11, end=['B3','D4','G4']),
 'wish':dict(bpm=126,swing=False,timesig=3,mel=[('D4',1),('G4',1),('G4',.5),('A4',.5),('G4',.5),('F#4',.5),('E4',1),('C4',1),('E4',1),('A4',1),('A4',.5),('B4',.5),('A4',.5),('G4',.5),('F#4',1),('D4',1),('F#4',1),('B4',1),('B4',.5),('C5',.5),('B4',.5),('A4',.5),('G4',1),('E4',1),('D4',.5),('D4',.5),('E4',1),('A4',1),('F#4',1),('G4',2)],
      bars=None, lead=8, end=['B3','D4','G4']),
 'deck':dict(bpm=135,swing=True,mel=[('D5',1.5),('C5',.5),('B4',1),('A4',1),('G4',1),('A4',1),('B4',1),('G4',1),('A4',.5),('B4',.5),('C5',.5),('A4',.5),('B4',1.5),('A4',.5),('G4',1),('F#4',1),('G4',2)]*2,
      bars=[(['B3','D4','F#4','A4'],['G2','A2','B2','D3']),(['G3','B3','D4','E4'],['E2','G2','B2','A2']),(['C4','E4','G4','A4'],['A2','C3','D3','F#2']),(['B3','D4','E4','G4'],['G2','D2','E2','F#2'])]*2,
      lead=11, end=['G3','B3','D4','F#4','A4']),
 'silent':dict(bpm=84,swing=False,timesig=3,mel=[('G4',1.5),('A4',.5),('G4',1),('E4',3),('G4',1.5),('A4',.5),('G4',1),('E4',3),('D5',2),('D5',1),('B4',3),('C5',2),('C5',1),('G4',3)],
      bars=[(['C4','E4','G4'],['C3','G2','E2']),(['C4','E4','G4'],['C3','G2','C3']),(['C4','E4','G4'],['C3','G2','E2']),(['C4','E4','G4'],['C3','G2','C3']),(['B3','D4','F4','G4'],['G2','D3','B2']),(['B3','D4','G4'],['G2','D3','G2']),(['C4','E4','G4'],['C3','G2','E2']),(['C4','E4','G4'],['C3','E3','G3'])],
      lead=8, end=['C4','E4','G4','B4'], transpose=0),
}
def build(tune, seconds, out):
    T=TUNES[tune]; bpm=T['bpm']; ts=T.get('timesig',4); TPB=480
    mid=mido.MidiFile(ticks_per_beat=TPB); ev={}
    def track(ch,prog,vol,pan,rev):
        t=mido.MidiTrack(); mid.tracks.append(t)
        if ch!=9: t.append(mido.Message('program_change',channel=ch,program=prog,time=0))
        for cc,v in [(7,vol),(10,pan),(91,rev),(93,18)]: t.append(mido.Message('control_change',channel=ch,control=cc,value=v,time=0))
        return t
    def note(tr,ch,beat,dur,pitch,vel):
        if T['swing'] and abs(beat%1-0.5)<1e-6: beat=beat-0.5+2/3
        s=max(0,int(beat*TPB)+random.randint(-5,5)); e=s+int(dur*TPB*0.92)
        ev.setdefault(id(tr),[]).extend([(s,1,ch,pitch,max(1,min(127,vel+random.randint(-6,6)))),(e,0,ch,pitch,0)])
    lead=track(0,T['lead'],112,70,70); sp=track(1,8,64,92,80); pno=track(2,0,84,48,55); bas=track(3,32,108,60,25); drm=track(9,0,92,64,35)
    INTRO=ts
    beats=sum(d for _,d in T['mel']); nbars=int(round(beats/ts))
    b=INTRO
    for i,(p,d) in enumerate(T['mel']):
        note(lead,0,b,d,N(p),100); 
        if b-INTRO>=beats/2: note(sp,1,b,d,N(p)+12,62)
        b+=d
    bars=T['bars']
    if bars is None:  # simple I-IV-V harmonization for 'wish' (G major, 3/4)
        prog=['G','G','C','A','D','B','Em','C','Am','D','G','G']
        voic={'G':(['B3','D4','G4'],'G2'),'C':(['C4','E4','G4'],'C3'),'A':(['C#4','E4','A4'],'A2'),'D':(['C4','D4','F#4'],'D3'),'B':(['B3','D#4','F#4'],'B2'),'Em':(['B3','E4','G4'],'E3'),'Am':(['C4','E4','A4'],'A2')}
        bars=[(voic[c][0],[voic[c][1]]*ts) for c in prog]
    for i in range(nbars):
        v,walk=bars[i%len(bars)]; b0=INTRO+i*ts
        hits=[0,1.5,2,3.5] if ts==4 else [0,1,2]
        for k,o in enumerate(hits):
            if k==0 or random.random()<0.75:
                for p in v: note(pno,2,b0+o,0.9 if ts==4 else 0.8,N(p),66 if k==0 else 56)
        for q in range(ts): note(bas,3,b0+q,1,N(walk[q%len(walk)]),98 if q==0 else 84)
    endb=INTRO+nbars*ts
    for p in T['end']: note(pno,2,endb,3,N(p),68)
    note(bas,3,endb,3,N(bars[0][1][0]),96)
    # intro: bells shake + piano pickup chord
    for p in bars[-1][0]: note(pno,2,0,ts-0.5,N(p),58)
    for beat in [x*0.5 for x in range(int((endb+2)*2))]:
        on=beat%1==0
        if tune!='silent':
            note(drm,9,beat,0.25,83,(70 if on else 52) if beat>=0 else 0)   # jingle bell
            if on and beat>=INTRO:
                bi=int(beat-INTRO)%ts
                if bi==0: note(drm,9,beat,0.25,36,64)
                if ts==4 and bi in (1,3): note(drm,9,beat,0.25,38 if not T['swing'] else 38,46)
                note(drm,9,beat,0.25,42 if not T['swing'] else 51,50)
        else:
            if on and int(beat)%ts==0: note(drm,9,beat,0.25,83,50)
    note(drm,9,INTRO,1,49,62); note(drm,9,endb,2,49,56)
    TR={id(t):t for t in mid.tracks}
    mid.tracks[0].insert(0,mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(bpm),time=0))
    for tid,l in ev.items():
        l.sort(key=lambda x:(x[0],x[1])); last=0; tr=TR[tid]
        for s,on,c,p,v in l:
            tr.append(mido.Message('note_on' if on else 'note_off',channel=c,note=p,velocity=v,time=max(0,s-last))); last=max(last,s)
    mid.save(out+'.mid')
    subprocess.run(['fluidsynth','-ni','-g','0.7','-r','44100','-F',out+'.raw.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',out+'.mid'],capture_output=True)
    L=mid.length; fade=max(0.0,seconds-1.4)
    subprocess.run(['ffmpeg','-v','error','-y','-i',out+'.raw.wav','-af',f'atrim=0:{seconds},apad=whole_dur={seconds},afade=t=in:d=0.04,afade=t=out:st={fade}:d=1.4,highpass=f=40,acompressor=threshold=-18dB:ratio=2.5:attack=15:release=200,loudnorm=I=-14:TP=-1.5:LRA=9','-ar','44100',out])
    print(tune,'midi length',round(L,2),'->',seconds)
if __name__=='__main__': build(sys.argv[1], float(sys.argv[2]), sys.argv[3])
