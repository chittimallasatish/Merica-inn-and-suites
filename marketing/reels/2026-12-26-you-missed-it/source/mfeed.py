from fxlib import *
D=25.7;a=load('/tmp/m/country.mp3');x=load('/tmp/m/621615.mp3');u=load('/tmp/m/593084.mp3');m=Mix(D)
nr=lambda q:q*(.16/np.sqrt((q[20*SR:40*SR]**2).mean()))
a,x,u=nr(a),nr(x),nr(u)
h=hit(a,7.5,9.5)
# every reel in the feed has its own sound, cut by each swipe
m.music(x*.7,hit(x,20,22),0,.7,.01,.04);m.music(u*.7,hit(u,20,22),.7,1.4,.02,.04);m.music(a,h,1.4,2.45,.01,.04);m.music(x*.75,hit(x,40,42),2.45,3.12,.02,.04)
m.music(u*.2,hit(u,8,10),3.3,11.1,.4,.1)
m.music(x*.75,hit(x,40,42),11.2,11.95,.04,.05)
m.music(a,h,12.0,D,.01,.02);i=int(17.55*SR);j=int(18.2*SR);m.mu[i:j]*=.45
i=int(17.55*SR);m.mu[i:]*=.62
for t in (.52,1.22,2.27,2.92,10.98,11.73,17.48,20.3):m.add(whoosh(),t,.3);m.add(pop(),t,.12)
m.add(thud(),3.45,1.0);m.add(boing(300,.35),5.8,.3);m.add(pop(),6.0,.25);m.add(pop(),7.8,.25);m.add(pop(),9.5,.3);m.add(thud(),9.5,.45)
m.add(thud(),12.15,.8);chime(m,12.25);m.add(pop(),12.7,.2);m.add(pop(),14.3,.2);m.add(boing(190,.5),17.8,.6);m.add(thud(),18.15,.6);chime(m,20.7);m.save('/tmp/e2/a/feed')
