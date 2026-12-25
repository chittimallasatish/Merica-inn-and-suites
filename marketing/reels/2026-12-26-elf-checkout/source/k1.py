from keylib import *
L=dict(bye=('1798210544231-24y52v','1798210544231-cwc8b5'),pillow=('1798210544231-b4o23c','1798210544231-tz3bbt'),disguise=('1798210544231-nfsz0j','1798210544232-4qazqo'))
S=Image.new('RGB',(1950,900),(190,180,165))
for i,(k,v) in enumerate(L.items()):
    t=key(load(*v),f'img/{k}.png'); t=t.copy(); t.thumbnail((620,880)); S.paste(t,(10+i*650,10),t)
S.save('k1.jpg')
