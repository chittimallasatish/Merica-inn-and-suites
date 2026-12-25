from fxlib import *
D=17.0;a=load('/tmp/m/country.mp3');m=Mix(D);s=max(0,hit(a,0,1.5));print('start',s)
m.music(a,s,0,1.12,.01,.01)
# tape stop 1.5-1.95
n=int(.45*SR);sp=np.linspace(1,0,n);ix=(int((s+1.12)*SR)+np.cumsum(sp)).astype(int);m.mu[int(1.12*SR):int(1.12*SR)+n]+=a[ix]*np.linspace(1,.3,n)[:,None]
# rewind 6.4-7.38: fast backwards music
n=int(.98*SR);ix=(int((s+9)*SR)-np.cumsum(np.full(n,2.6))).astype(int);e=np.minimum(1,np.minimum(np.arange(n),n-np.arange(n))/(.05*SR));m.mu[int(6.0*SR):int(6.0*SR)+n]+=a[ix]*(e*.8)[:,None]
h=hit(a,s+7,s+9.5);print('in',h)
m.music(a,h,7.0,D,.005,.02)
i,j=int(10.0*SR),int(10.65*SR);m.mu[i:j]*=.45 # short dip under the snap back
i=int(12.55*SR);m.mu[i:]*=.5
t=tt(4.9);q=(lp(rng.standard_normal(len(t)),500)*.035+.03*np.sin(2*np.pi*98*t)*(1+.3*np.sin(2*np.pi*.4*t)))*np.minimum(1,np.minimum(t/.2,(4.9-t)/.3));m.add(q,1.2,1)
for t in (.2,.52,.84):m.add(whoosh(),t,.3)
m.add(thud(),1.22,1.0)
for k in range(9):  # clock ticks hold the pause
    m.add(click(),1.7+k*.5,.5 if k%2 else .7)
m.add(boing(300,.35),3.32,.3);m.add(pop(),3.35,.25);m.add(pop(),4.7,.35);m.add(thud(),4.7,.5)
m.add(whoosh(),6.0,.3);m.add(whoosh(),6.5,.3);m.add(thud(),7.0,.9);chime(m,7.02)
m.add(pop(),7.95,.25);m.add(whoosh(),9.93,.3);m.add(boing(190,.5),10.24,.6);m.add(thud(),10.35,.6)
m.add(whoosh(),11.78,.3);chime(m,12.15);m.add(whoosh(),16.53,.3)
m.save('/tmp/e2/a/miss')
