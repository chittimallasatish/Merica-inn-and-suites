from fxlib import *
D=34.4;a=load('/tmp/m/country.mp3');x=load('/tmp/m/621615.mp3');u=load('/tmp/m/593084.mp3');m=Mix(D)
nr=lambda q:q*(.16/np.sqrt((q[20*SR:40*SR]**2).mean()));a,x,u=nr(a),nr(x),nr(u);h=hit(a,7.5,9.5)
def squeak(up=1):
    t=tt(.34);f=np.where(t<.16,1150+2600*t*up,1500-1900*(t-.16));p=2*np.pi*np.cumsum(f)/SR;e=np.where(t<.16,np.abs(np.sin(np.pi*t/.17))**.5,.7*np.sin(np.pi*np.clip((t-.17)/.17,0,1))**.7)
    return lp(np.sin(p)+.5*np.sin(2*p)+.25*np.sin(3*p),5200)*np.nan_to_num(e)*(1+.25*np.sin(2*np.pi*70*t))
def pant():
    t=tt(.2);return bp(rng.standard_normal(len(t)),500,3200)*np.sin(np.pi*t/.2)**2
def crunch():
    y=np.zeros(int(.3*SR))
    for k in range(16):
        i=int(rng.uniform(0,.2)*SR);c=click();y[i:i+len(c)]+=c*rng.uniform(.4,1)
    return bp(y,500,5000)
m.music(x*.7,hit(x,20,22),0,1.35,.01,.04);m.music(a,h,1.35,2.55,.01,.04);m.music(u*.75,hit(u,20,22),2.55,3.1,.02,.02)
m.add(scratch()[:int(.3*SR)],3.08,.3);m.add(squeak(),3.22,.3);m.add(boing(300,.3),3.12,.3);m.add(pop(),3.5,.2)
m.music(u*.42,hit(u,8,10),3.6,5.3,.3,.05)
m.music(x*.75,hit(x,40,42),5.35,5.68,.02,.02);m.add(squeak(1.3),5.72,.3);m.add(boing(340,.3),5.62,.3);m.add(pop(),5.95,.2)
m.music(u*.42,hit(u,12,14),6.1,7.9,.3,.05);m.music(u*.42,hit(u,8,10),8.05,17.0,.3,.1)
m.add(thud(),8.35,.5)
for i in range(9):m.add(pant(),8.25+i*.235,.16+.05*(i%2))
m.add(thud(),10.55,.55);m.add(boing(300,.35),12.2,.3);m.add(pop(),12.5,.22);m.add(pop(),15.2,.28)
for t in (13.55,13.82,14.1):m.add(crunch(),t,.55)
m.add(boing(190,.5),17.5,.35);m.add(pop(),17.75,.25);m.music(x*.3,hit(x,40,42),17.4,19.0,.1,.05);m.music(u*.42,hit(u,16,18),19.1,20.4,.15,.08);m.add(squeak(-.4),19.08,.24)
m.add(boing(150,.6),20.5,.45);m.add(thud(),20.62,.7);m.add(jingle(),20.66,.5);m.add(jingle(),20.95,.25);m.add(squeak(),20.7,.24);m.add(pop(),20.8,.2);m.music(u*.42,hit(u,12,14),21.0,22.9,.3,.08)
m.music(a*.8,h,23.3,D,.01,.02)
i=int(26.5*SR);j=int(27.1*SR);m.mu[i:j]*=.35;i=int(27.1*SR);m.mu[i:]*=.6
for t in (1.12,2.32,5.12,7.72,16.93,20.08,22.88,26.33,29.85):m.add(whoosh(),t,.3)
m.add(thud(),23.45,.7);chime(m,23.55);m.add(pop(),23.85,.2);m.add(boing(190,.5),26.67,.6);m.add(squeak(),27.05,.3);m.add(thud(),27.25,.55);m.add(thud(),28.55,.65);chime(m,30.25);m.add(squeak(),31.25,.26)
m.save('/tmp/e2/a/feed5')
