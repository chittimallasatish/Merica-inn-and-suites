from fxlib import *
a=load('/tmp/m/uke.mp3');m=Mix(27.0);s=hit(a,0,1.0);print('start',s)
m.music(a,max(0,s),0,27)
for t in (.75,3.2,4.7,7.9,13.3,16.7-1.3,16.7,18.2,19.8):m.add(ding(),t,.24)
for t in (11.9,13.3):m.add(pop(),t,.4)
for A,B in ((9.0,9.8),(10.4,11.8)):
    x=A
    while x<B:m.add(click(),x,.22,rng.uniform(-.2,.2));x+=rng.uniform(.07,.16)
m.add(boing(160,.6),4.9,.18);m.add(whoosh(),22.2,.22);chime(m,22.75);m.save('r27')
