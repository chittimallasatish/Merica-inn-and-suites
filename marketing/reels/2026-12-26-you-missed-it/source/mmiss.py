from fxlib import *
D=26.0;a=load('/tmp/m/country.mp3');m=Mix(D);s=max(0,hit(a,0,1.5))
m.music(a,s,0,2.2,.01,.01)
n=int(.45*SR);sp=np.linspace(1,0,n);ix=(int((s+2.2)*SR)+np.cumsum(sp)).astype(int);i=int(2.2*SR);m.mu[i:i+n]+=a[ix]*np.linspace(1,.3,n)[:,None]
# the dog scene: same track, very low, so the joke stays quiet but never empty
m.music(a*.25,hit(a,s+3,s+5),2.75,10.3,.4,.1)
n=int(1.7*SR);ix=(int((s+12)*SR)-np.cumsum(np.full(n,2.2))).astype(int);e=np.minimum(1,np.minimum(np.arange(n),n-np.arange(n))/(.05*SR));i=int(10.32*SR);m.mu[i:i+n]+=a[ix]*(e*.8)[:,None]
h=hit(a,s+7,s+9.5);m.music(a,h,12.05,D,.005,.02)
m.mu[int(17.35*SR):int(18.0*SR)]*=.45
i=int((12.05+5.55)*SR);m.mu[i:]*=.55
for t in (.65,1.25,1.8):m.add(whoosh(),t,.3)
m.add(thud(),2.36,1.0)
m.add(boing(300,.35),4.66,.3);m.add(pop(),4.85,.3);m.add(pop(),6.8,.3);m.add(pop(),8.75,.3);m.add(thud(),8.75,.5)
for t in (10.35,10.85,11.4):m.add(whoosh(),t,.3)
m.add(thud(),12.05,.9);chime(m,12.07);m.add(pop(),12.45,.25);m.add(pop(),14.1,.25)
m.add(whoosh(),17.28,.3);m.add(boing(190,.5),17.6,.6);m.add(thud(),17.9,.6)
m.add(whoosh(),20.13,.3);chime(m,20.5);m.add(whoosh(),25.53,.3);m.save('/tmp/e2/a/miss')
