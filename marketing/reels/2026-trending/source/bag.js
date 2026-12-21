// Operation Bag, Part 1: "The Bag Is Gone" (original Merica series inspired by a Santa heist movie's premise; no movie names or lines)
// Rendered by bag.html#bag1. Times in seconds. Uses P, CLOSER from reels.js.
const cl1=x=>Math.min(1,Math.max(0,x)), ez=x=>{x=cl1(x);return 1-Math.pow(1-x,3)};
const $=id=>document.getElementById(id);

const WALL=`<svg viewBox="0 0 900 1100" style="width:900px;display:block;margin:0 auto" class="ln">
 <defs><linearGradient id="wl" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#3a2416"/><stop offset="1" stop-color="#1c110a"/></linearGradient>
 <radialGradient id="glow" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#ffd59a" stop-opacity=".55"/><stop offset="1" stop-color="#ffd59a" stop-opacity="0"/></radialGradient>
 <linearGradient id="win" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#16384a"/><stop offset="1" stop-color="#0b1c27"/></linearGradient></defs>
 <rect width="900" height="1100" rx="48" fill="url(#wl)"/>
 ${[...Array(9)].map((_,i)=>`<rect x="${i*100}" y="0" width="98" height="1100" fill="${i%2?'#2e1c11':'#36231a'}" opacity=".9"/><line x1="${i*100}" y1="0" x2="${i*100}" y2="1100" stroke="#140b06" stroke-width="4"/>`).join('')}
 <g transform="translate(560,90)"><rect width="270" height="330" rx="10" fill="url(#win)" stroke="#6b4a30" stroke-width="16"/><line x1="135" y1="0" x2="135" y2="330" stroke="#6b4a30" stroke-width="10"/><line x1="0" y1="165" x2="270" y2="165" stroke="#6b4a30" stroke-width="10"/>
  <path d="M0 300 Q70 270 135 290 T270 280 L270 330 L0 330Z" fill="#dfe9ee" opacity=".8"/></g>
 <circle cx="330" cy="430" r="330" fill="url(#glow)"/>
 <g id="dust" opacity=".0"><path d="M215 330 Q330 280 445 330 L500 760 Q330 830 160 760 Z" fill="#000" opacity=".28"/>
  <path d="M215 330 Q330 280 445 330 L500 760 Q330 830 160 760 Z" fill="none" stroke="#f1d9b0" stroke-width="5" stroke-dasharray="18 16" opacity=".75"/></g>
 <g><rect x="300" y="250" width="60" height="26" rx="8" fill="#a77a3c"/><path d="M330 276 L330 320 Q330 352 300 352" fill="none" stroke="#d6a95a" stroke-width="14" stroke-linecap="round"/></g>
 <g id="tag" transform="translate(560,900) rotate(-12)"><rect width="250" height="120" rx="14" fill="#c8262c"/><circle cx="28" cy="60" r="10" fill="#1c110a"/>
  <text x="140" y="52" text-anchor="middle" font-family="Rubik" font-weight="700" font-size="26" fill="#fff">PROPERTY OF</text>
  <text x="140" y="90" text-anchor="middle" font-family="Rubik" font-weight="700" font-size="26" fill="#fff">THE NORTH POLE</text></g>
 <rect x="0" y="1000" width="900" height="100" fill="#120a05"/>
</svg>`;

const SANTA=`<svg viewBox="0 0 900 900" style="width:900px;display:block;margin:0 auto" class="ln">
 <defs><radialGradient id="lamp" cx=".7" cy=".3" r=".7"><stop offset="0" stop-color="#ffcf8a" stop-opacity=".5"/><stop offset="1" stop-color="#ffcf8a" stop-opacity="0"/></radialGradient></defs>
 <rect width="900" height="900" rx="48" fill="#0d1418"/><rect width="900" height="900" rx="48" fill="url(#lamp)"/>
 <rect x="80" y="560" width="740" height="170" rx="26" fill="#e9e2d6"/><rect x="80" y="520" width="740" height="70" rx="26" fill="#f6f1e8"/><rect x="60" y="720" width="780" height="40" rx="10" fill="#3b2a1e"/>
 <g id="santa" transform="translate(450,540)">
  <ellipse cx="0" cy="20" rx="170" ry="150" fill="#b3202a"/><rect x="-170" y="70" width="340" height="40" fill="#1e1410"/><rect x="-30" y="66" width="60" height="48" rx="6" fill="#d6a95a"/>
  <rect x="-150" y="140" width="110" height="170" rx="30" fill="#b3202a"/><rect x="40" y="140" width="110" height="170" rx="30" fill="#b3202a"/>
  <rect x="-170" y="290" width="140" height="50" rx="22" fill="#1e1410"/><rect x="30" y="290" width="140" height="50" rx="22" fill="#1e1410"/>
  <g id="head"><circle cx="0" cy="-150" r="78" fill="#f1c7a3"/><path d="M-82 -150 Q-90 -30 0 10 Q90 -30 82 -150 Q40 -95 0 -110 Q-40 -95 -82 -150Z" fill="#f4f1ec"/>
   <path d="M-40 -150 q10 -8 20 0 M20 -150 q10 -8 20 0" stroke="#3a2a22" stroke-width="7" fill="none" stroke-linecap="round"/>
   <path d="M-86 -175 Q-60 -280 40 -270 Q110 -250 120 -170 Z" fill="#b3202a"/><rect x="-92" y="-190" width="190" height="36" rx="18" fill="#f4f1ec"/><circle cx="124" cy="-176" r="22" fill="#f4f1ec"/></g>
  <path d="M-160 -20 Q-200 80 -120 150" stroke="#b3202a" stroke-width="56" fill="none" stroke-linecap="round"/><path d="M160 -20 Q200 80 120 150" stroke="#b3202a" stroke-width="56" fill="none" stroke-linecap="round"/>
 </g>
 <g transform="translate(250,60)"><rect width="370" height="130" rx="22" fill="none" stroke="#f3f1ec" stroke-width="8"/><rect x="370" y="40" width="22" height="50" rx="6" fill="#f3f1ec"/>
  <rect id="batt" x="14" y="14" width="342" height="102" rx="14" fill="#4cc66a"/>
  <text id="bpct" x="185" y="84" text-anchor="middle" font-family="Rubik" font-weight="700" font-size="54" fill="#071016">100%</text></g>
 <text x="435" y="240" text-anchor="middle" font-family="Rubik" font-weight="700" font-size="34" letter-spacing="8" fill="#e8b66a">SANTA'S MAGIC</text>
</svg>`;

const TX='M150 0 L262 0 L262 150 L330 168 L432 178 L520 196 L562 226 L572 360 L600 420 L560 470 L482 520 L420 600 L378 560 L332 470 L250 432 L202 360 L122 330 L62 270 L0 230 L150 230 Z';
const MAP=`<svg viewBox="0 0 900 1060" style="width:900px;display:block;margin:0 auto" class="ln">
 <rect width="900" height="1060" rx="48" fill="#0a1a22"/>
 ${[...Array(10)].map((_,i)=>`<line x1="0" y1="${i*106+53}" x2="900" y2="${i*106+53}" stroke="#163240" stroke-width="2"/><line x1="${i*100+50}" y1="0" x2="${i*100+50}" y2="1060" stroke="#163240" stroke-width="2"/>`).join('')}
 <g id="mapz" style="transform-origin:640px 770px">
  <g transform="translate(160,500) scale(.95)"><path d="${TX}" fill="#16394a" stroke="#4f8fa6" stroke-width="5"/></g>
  <text x="330" y="690" text-anchor="middle" font-family="Merri" font-weight="800" font-size="48" fill="#4f8fa6" opacity=".9">TEXAS</text>
  <g transform="translate(450,120)"><path d="M0 -40 L11 -11 L42 -11 L17 8 L26 38 L0 20 L-26 38 L-17 8 L-42 -11 L-11 -11Z" fill="#fff"/>
   <text y="90" text-anchor="middle" font-family="Rubik" font-weight="700" font-size="40" letter-spacing="6" fill="#fff">NORTH POLE</text></g>
  <path id="route" d="M450 220 C 120 360, 820 520, 640 770" fill="none" stroke="#e8b66a" stroke-width="8" stroke-dasharray="22 16"/>
  <circle id="sleigh" r="16" fill="#ff5a5f"/>
  <g id="pin" transform="translate(640,770)" opacity="0"><circle r="60" fill="#da2e34" opacity=".25"/><path d="M0 0 C-30 -40 -40 -60 -40 -80 A40 40 0 1 1 40 -80 C40 -60 30 -40 0 0Z" fill="#da2e34"/><circle cy="-80" r="15" fill="#fff"/>
   <text x="0" y="70" text-anchor="middle" font-family="Rubik" font-weight="700" font-size="40" fill="#fff">Wills Point, TX</text></g>
 </g>
</svg>`;

const KEY=`<svg id="key" viewBox="0 0 640 400" style="width:640px;display:block;margin:0 auto 70px;filter:drop-shadow(0 30px 40px rgba(0,0,0,.7))">
 <defs><linearGradient id="kg" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#0d3a63"/><stop offset="1" stop-color="#012A4D"/></linearGradient></defs>
 <rect width="640" height="400" rx="36" fill="url(#kg)" stroke="#e8b66a" stroke-width="6"/><rect y="70" width="640" height="70" fill="#0a0f14"/>
 <text x="44" y="250" font-family="Merri" font-weight="800" font-size="62" fill="#fff">MERICA</text>
 <text x="46" y="300" font-family="Rubik" font-weight="500" font-size="30" letter-spacing="6" fill="#e8b66a">INN &amp; SUITES</text>
 <text x="596" y="350" text-anchor="end" font-family="Rubik" font-weight="700" font-size="30" fill="#c8d4e1">ROOM KEY</text></svg>`;

window.setEarth=async T=>{const e=$('earth'); if(!e) return; const fi=Math.max(0,Math.min(209,Math.round((T-11.4)*30)));
  const src='file:///home/user/work/earth/frames/e'+String(fi).padStart(5,'0')+'.jpg'; if(e.dataset.src!==src){e.src=src;e.dataset.src=src;await e.decode().catch(()=>{});}};
const BAG={
 bag1:{theme:'xmas',fx:'snow',flares:[[21.8,700]],cover:1.2,
 scenes:[
 {d:3.0,lead:0,step:0,html:`<div class="ctr"><div class="who ln" style="color:#ff5a5f;font-size:46px">4 days to Christmas</div><div class="big ln"><span class="steel">Santa's bag<br>is gone.</span></div></div>`},
 {d:4.0,step:1.6,lead:0.1,style:'justify-content:flex-start;padding-top:190px',html:`${WALL}<h2 class="ln ctr" style="margin-top:40px" data-t="0.4">Somewhere up north…</h2><h2 class="ln ctr" data-t="2.0"><span class="red" style="color:#ff6b6f">somebody got naughty.</span></h2>`},
 {d:4.4,style:'justify-content:flex-start;padding-top:190px',html:`${SANTA}<div class="ctr" style="margin-top:50px"><h1 class="ln" data-t="1.0">No bag.</h1><h1 class="ln" data-t="2.0">No magic.</h1><h1 class="ln" data-t="3.0"><span style="color:#ff6b6f">No Christmas.</span></h1></div>`},
 {d:7.0,style:'padding:0;justify-content:flex-start',html:`<div id="earthwrap" style="position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden">
   <img id="earth" style="position:absolute;inset:0;width:1080px;height:1920px">
   <div style="position:absolute;left:0;right:0;bottom:0;height:720px;background:linear-gradient(180deg,rgba(0,0,0,0),rgba(0,0,0,.78) 55%,rgba(0,0,0,.9))"></div>
   <div id="lbl-np" class="elbl"><span class="dot"></span>NORTH POLE</div>
   <div id="lbl-tx" class="elbl big2">TEXAS</div>
   <div id="lbl-dfw" class="elbl sm2">Dallas</div>
   <div id="lbl-wp" class="pinw"><svg viewBox="-50 -110 100 120" width="120" height="144"><path d="M0 0 C-30 -40 -40 -60 -40 -80 A40 40 0 1 1 40 -80 C40 -60 30 -40 0 0Z" fill="#da2e34" stroke="#fff" stroke-width="5"/><circle cy="-80" r="15" fill="#fff"/></svg><div class="pint">Wills Point, TX</div></div>
   <div class="ctr" style="position:absolute;left:60px;right:60px;bottom:240px"><h2 class="ln" data-t="0.4">Every rescue needs a base.</h2><p class="s ln" data-t="3.4" style="margin-top:14px">Somewhere quiet. Somewhere central.</p><p class="s ln" data-t="5.4" style="margin-top:4px"><b class="gold">Free parking for a sleigh.</b></p></div>
 </div>`},
 {d:3.4,step:0.6,style:'justify-content:flex-start;padding-top:190px',html:`<div class="panel ln" id="bld" style="height:1020px;background-image:url(photos/building.jpg);background-position:center 55%;background-size:115%"></div><div class="who ln" style="margin-top:50px;text-align:center">Base of operations</div><h1 class="ln ctr" style="font-size:84px">Merica Inn &amp; Suites</h1>`},
 {d:4.0,cut:1,lead:0.6,step:0.6,html:`<div class="ctr">${KEY}<div class="small ln" style="letter-spacing:.3em;text-transform:uppercase;color:#e8b66a">Operation</div><div class="big ln" style="font-size:190px"><span class="steel">BAG</span></div><h2 class="ln" style="margin-top:30px">…begins.</h2></div>`},
 {d:2.6,lead:0.1,step:0.6,html:`<div class="ctr"><div class="who ln">Part 1 of 5</div><h1 class="ln">Part 2 tomorrow.</h1><p class="s ln">Follow so you don't miss it.</p></div>`},
 CLOSER('Santa picked his base.','Hot breakfast from 6 AM. Free truck and trailer parking. Book direct and save 10%.','building')],
 tick(T){
  // wall: dust outline fades in, tag sways
  const d=$('dust'); if(d) d.setAttribute('opacity', ez((T-3.4)/0.9));
  const tg=$('tag'); if(tg) tg.setAttribute('transform',`translate(560,900) rotate(${-12+Math.sin(T*2)*2})`);
  // santa: battery drains 100 -> 12 between 7.3 and 10.6, head droops
  const lv=100-88*ez((T-7.3)/3.3), b=$('batt'), p=$('bpct');
  if(b){b.setAttribute('width',342*lv/100);const r=lv>50?[76,198,106]:lv>25?[232,182,74]:[218,46,52];
    b.setAttribute('fill',`rgb(${r})`); b.setAttribute('opacity', lv<20?(0.55+0.45*(Math.sin(T*14)>0?1:0)):1);
    p.textContent=Math.round(lv)+'%'; p.setAttribute('fill', lv<35?'#fff':'#071016');}
  const h=$('head'); if(h) h.setAttribute('transform',`rotate(${10*ez((T-8)/2)} 0 -60) translate(0,${14*ez((T-8)/2)})`);
  // map: route draws 11.6 -> 14.0, sleigh rides it, pin drops, zoom in
  const rt=$('route'); if(rt){const L=rt.getTotalLength(), k=ez((T-11.6)/2.4);
    rt.style.strokeDasharray=`${L}`; rt.style.strokeDashoffset=`${L*(1-k)}`;
    const pt=rt.getPointAtLength(L*k), s=$('sleigh'); s.setAttribute('cx',pt.x); s.setAttribute('cy',pt.y); s.setAttribute('opacity',k>0.98?0:1);
    const pk=ez((T-13.9)/0.5); const pn=$('pin'); pn.setAttribute('opacity',pk); pn.setAttribute('transform',`translate(640,${770-60*(1-pk)})`);
    $('mapz').style.transform=`scale(${1+0.35*ez((T-14.2)/2.2)})`;}
  // earth fly (scene 11.4 -> 18.4): labels follow the globe
  if($('earth')&&window.EARTH_LBL){const fi=Math.max(0,Math.min(209,Math.round((T-11.4)*30))), L=EARTH_LBL[fi]||{}, tt=T-11.4;
   const place=(id,p,a)=>{const e=$(id); if(!p||a<=0.01){e.style.opacity=0;return} e.style.opacity=a; e.style.left=p[0]+'px'; e.style.top=p[1]+'px';};
   place('lbl-np',L.np, cl1(1-(tt-1.6)/0.6)*cl1(tt/0.4));
   place('lbl-tx',L.tx, L.h<4500&&L.h>250? cl1((4500-L.h)/1500)*cl1((L.h-250)/300):0);
   place('lbl-dfw',L.dfw, L.h<900&&L.h>40? cl1((900-L.h)/300)*cl1((L.h-40)/40):0);
   const pk=ez((tt-5.6)/0.5); place('lbl-wp',L.wp, pk); $('lbl-wp').style.transform=`translate(-50%,calc(-100% + ${-70*(1-pk)}px))`;}
  // building push-in
  const bl=$('bld'); if(bl) bl.style.backgroundSize=`${115+12*cl1((T-18.4)/3.4)}%`;
  // key card slam at 20.0
  const ky=$('key'); if(ky){const k=cl1((T-21.8)/0.28), sh=T>22.08&&T<22.4?Math.sin(T*90)*10*(22.4-T)/0.32:0;
    ky.style.opacity=T<21.8?0:1; ky.style.transform=`translate(${sh}px,0) scale(${3-2*ez(k)}) rotate(${-24+18*ez(k)}deg)`;}
 }}
};
