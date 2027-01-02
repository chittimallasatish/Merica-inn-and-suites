import json
from spec import R
css='''@font-face{font-family:M;font-weight:800;src:url(fonts/merriweather-latin-800-normal.woff2)}@font-face{font-family:R;font-weight:500;src:url(fonts/rubik-latin-500-normal.woff2)}@font-face{font-family:R;font-weight:700;src:url(fonts/rubik-latin-700-normal.woff2)}
*{box-sizing:border-box;margin:0}body{background:transparent;width:1080px}.w{display:block}
.c{display:inline-block;margin:60px 0 60px 60px;background:#fff;border-radius:34px;padding:30px 48px 36px;box-shadow:0 14px 40px rgba(0,0,0,.30);font:800 62px/1.2 M;color:#0b2a4f;white-space:nowrap;text-align:center}
.c small{display:block;font:500 40px/1.2 R;color:#33445c;margin-top:12px}.c.t{font-size:92px;padding:22px 52px 32px}.c.t small{font:500 48px/1.2 R;color:#0b2a4f;margin-top:4px}
.end{width:960px;margin:60px;background:#fff;border-radius:44px;padding:44px 54px 36px;box-shadow:0 24px 60px rgba(0,0,0,.4)}
.end h1{font:800 62px/1.18 M;color:#0b2a4f}
.end p{font:500 42px/1.34 R;color:#33445c;margin:14px 0 20px}
.row{display:flex;justify-content:space-between;align-items:center;border-top:2px solid #e4e8ee;padding:19px 0;font:500 40px R;color:#33445c}.row b{font:700 46px R;color:#0b2a4f}
.end img{display:block;height:88px;margin:16px auto 0}.end i{display:block;text-align:center;font:500 36px R;color:#33445c;border-top:2px solid #e4e8ee;padding-top:18px}'''
h='<!doctype html><meta charset=utf8><style>'+css+'</style>'
ids=[]
for n,r in R.items():
    for i,(y,a,b) in enumerate(r['cap']):
        t=a[0]=='t' and a[1].isdigit();a=a[1:] if t else a
        h+=f'<div class=w><div class="c{" t" if t else ""}" id={n}{i}>{a}{f"<small>{b}</small>" if b else ""}</div></div>';ids.append(f'{n}{i}')
    a,b,c=r['end'];h+=f'<div class=end id={n}end><h1>{a}</h1><p>{b}<br>Book direct and save 10%.<br>Subject to availability.</p><div class=row>Call now<b>(903) 873-7500</b></div><div class=row>Book now<b>mericainnandsuites.com</b></div><i>{c}</i><img src=img/logo.png></div>';ids.append(n+'end')
open('cards.html','w').write(h);json.dump(ids,open('ids.json','w'))
