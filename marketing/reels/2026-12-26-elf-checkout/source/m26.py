from fxlib import *
a=load('/tmp/elf/w/bed.wav');m=Mix(27.6);s=hit(a,14.6,15.2);print('resume',s)
m.music(a,0,0,15.35);m.music(a,s,17.0,27.6,.01)
for x in (3.7,7.7,12,15,23.4):m.add(whoosh(),x-.2,.22)
for x in (1.87,5.67-.0,9.97,18.87,20.52):m.add(pop(),x,.32)
m.add(boing(150,.6),1.9,.2)
for x in (4.6,4.9):m.add(boing(260,.25),x,.14);m.add(jingle(),x+.22,.15)
x=4.3
while x<5.6:m.add(click(),x,.25,rng.uniform(-.4,.4));x+=rng.uniform(.08,.16)
x=8.3
while x<9.8:m.add(boing(180,.2),x,.1);x+=.37
x=12.4
while x<14.8:m.add(click(),x,rng.uniform(.05,.16));x+=rng.exponential(.1)+.03
m.add(scratch(),15.1,.45)
x=17.0
while x<17.7:m.add(jingle(.2),x,.22);m.add(thud(),x,.3);x+=.185
m.add(thud(),17.74,.6);m.add(boing(330),20.55,.2);m.add(jingle(),20.8,.25)
m.add(boing(),23.9,.18);chime(m,23.9);m.save('r26')
