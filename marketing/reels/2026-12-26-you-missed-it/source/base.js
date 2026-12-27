const W=1080,H=1920,X=1/3,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lp=(a,b,k)=>a+(b-a)*k,es=k=>k*k*(3-2*k),eo=k=>1-(1-k)**3;
const rnd=n=>{let x=Math.sin(n*127.1)*43758.5;return (x-Math.floor(x))*2-1};
const E=(t,p,c)=>{let e=document.createElement(t);if(c)e.className=c;p.append(e);return e};
const AR={proud:719/979,coffee:622/976,sleep:1005/610,toast:729/744,caught:708/743,shrug:705/972,boss:746/977,bye:665/977,pillow:757/940,disguise:593/993};
const hop=(t,a,d,h)=>{let k=(t-a)/d;return k>0&&k<1?4*h*k*(1-k):0},sq=(t,a,am=.14)=>{let k=t-a;return k<0||k>.5?0:am*Math.exp(-k*9)*Math.cos(k*28)};
const S=[];
function scenes(bgs){bgs.forEach(b=>{let s=E('div',document.body,'sc'),c=E('div',s,'cam'),g=E('img',c,'bg');g.src=`img/${b}.jpg`;S.push({s,c,g,caps:[]})})}
function cap(i,a,b,sm,big){let c=E('div',S[i].s,'cap');c.innerHTML=(sm?`<small>${sm}</small>`:'')+`<b>${big}</b>`;S[i].caps.push([c,a,b])}
function frame(T,t){S.forEach((o,i)=>{let a=T[i],b=T[i+1]??1e9,op=i==0?1:es(cl((t-a+X/2)/X)),vis=(i==0||t>a-X/2)&&t<b+X/2;o.s.style.opacity=vis?op:0;o.s.style.visibility=vis?'visible':'hidden';let l=t-a;
 o.caps.forEach(([c,p,z])=>{let k=eo(cl((l-p)/.22)),f=1-cl((l-z)/.12);c.style.opacity=k*f;c.style.transform=`translateY(${(1-k)*40}px) scale(${lp(.94,1,k)})`})})}
function card(i,h,p){let c=E('div',S[i].s,'card');c.innerHTML=`<h1>${h}</h1><p>${p}</p><div class=row>Call now<b>(903) 873-7500</b></div><div class=row>Book now<b>mericainnandsuites.com</b></div><img src=img/logo.png>`;return c}
function gold(i,l){S[i].c.style.transform='none';S[i].g.style.transformOrigin='0 0';let z=lp(1.42,1.47,l/4);S[i].g.style.transform=`translate(${540-540*z}px,${430-855*z}px) scale(${z})`}
const up=(c,l)=>c.style.transform=`translateY(${(1-eo(cl((l-.17)/.4)))*1100}px)`;
const ready=async()=>{await Promise.all([document.fonts.load('800 40px M'),document.fonts.load('500 40px R'),document.fonts.load('700 40px R'),...[...document.images].map(i=>i.decode())])};
