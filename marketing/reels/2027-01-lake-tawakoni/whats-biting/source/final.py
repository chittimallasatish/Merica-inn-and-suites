import vo,soundfile as sf,numpy as np
L=["Out here, nobody asks what you do for a living.","They just ask what's biting.","So, you throw the net.","Lake Tawakoni, Texas.","Then you wait.","You wait some more.","And then the whole day happens at once.","Then you head back in the last of the light, smiling at nothing.","There's a warm bed waiting in Wills Point."]
print(vo.t.phonemize("Lake Tawakoni","en-us"))
o=vo.t.phonemize
vo.t.phonemize=lambda x,l:__import__('re').sub(r'(lˈeɪk )\S+(,)',r'\1təwˈɑːkəni\2',o(x,l)) if 'Tawakoni' in x else o(x,l)
for i,x in enumerate(L):
    a=vo.say(x,'am_michael',.92); th=np.where(abs(a)>.02)[0]; a=a[max(0,th[0]-800):th[-1]+2400]
    sf.write(f'F{i}.wav',a,24000); print(i,round(len(a)/24000,2))
