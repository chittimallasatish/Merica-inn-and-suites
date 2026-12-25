from fxlib import *
a=load('/tmp/m/country.mp3');m=Mix(26.9);s=hit(a,0,1.5);print('start',s)
m.music(a,max(0,s),0,26.9)
L=[float(x)+.25 for x in sys.argv[1].split(',')]
for i,x in enumerate(L):
    m.add(whoosh(),x-.3,.16);m.add(thud(),x,.85)
    if i in (1,4):m.add(clang(),x,.3);m.add(boing(300,.3),x+.02,.12)
    if i==0:m.add(clang(1500),x,.12)
    if i==5:m.add(clang(330),x,.25)
m.add(whoosh(),22.0,.22);chime(m,22.6);m.save('r29')
