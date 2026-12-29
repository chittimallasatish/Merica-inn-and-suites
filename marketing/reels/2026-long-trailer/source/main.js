import * as T from 'three';
import {RoundedBoxGeometry as RB} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const q=new URLSearchParams(location.search),S=+(q.get('s')||1),W=1080*S,H=1920*S;
const R=new T.WebGLRenderer({antialias:S<2,alpha:true,preserveDrawingBuffer:true});R.setSize(W,H,false);
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.0;
const out=document.getElementById('o');out.width=W;out.height=H;const C=out.getContext('2d');
const tmp=document.createElement('canvas');tmp.width=W;tmp.height=H;const D=tmp.getContext('2d');
const sc=new T.Scene();sc.background=new T.Color(0x05101c);
const pm=new T.PMREMGenerator(R);sc.environment=pm.fromScene(new RoomEnvironment(),.04).texture;sc.environmentIntensity=.24;
const cam=new T.PerspectiveCamera(35,9/16,1,400);
// deterministic random
let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),pr=(t,a,b)=>cl((t-a)/(b-a)),lerp=(a,b,k)=>a+(b-a)*k;
const outE=x=>x>=1?1:1-Math.pow(2,-10*x),io=x=>x<.5?16*x**5:1-Math.pow(-2*x+2,5)/2,sm=x=>x*x*(3-2*x),ioc=x=>x<.5?4*x**3:1-(-2*x+2)**3/2;
const back=x=>1+2.2*(x-1)**3+1.2*(x-1)**2;
await Promise.all(['800 80px Mw','700 80px Rb','500 80px Rb'].map(f=>document.fonts.load(f)));
const img=async s=>{const i=new Image();i.src='img/'+s;await i.decode();return i};
const [gold,goldfg,king,logo]=await Promise.all(['gold4.jpg','goldfg.png','king4.jpg','logo.png'].map(img));

// ---------- asphalt
function asphalt(){const n=2048,c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d');
 g.fillStyle='#30363f';g.fillRect(0,0,n,n);
 const wrap=(x,y,r,f)=>{for(const dx of[-n,0,n])for(const dy of[-n,0,n])if(x+dx+r>0&&x+dx-r<n&&y+dy+r>0&&y+dy-r<n)f(x+dx,y+dy)};
 for(let i=0;i<90;i++){const x=rnd()*n,y=rnd()*n,r=80+rnd()*300,k=rnd()<.5;wrap(x,y,r,(x,y)=>{const a=g.createRadialGradient(x,y,0,x,y,r);a.addColorStop(0,k?'rgba(20,24,30,.22)':'rgba(120,128,136,.10)');a.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=a;g.fillRect(x-r,y-r,2*r,2*r)})}
 const d=g.getImageData(0,0,n,n),p=d.data;for(let i=0;i<p.length;i+=4){let v=(rnd()-.5)*46;if(rnd()<.035)v+=50*rnd();if(rnd()<.05)v-=34;p[i]+=v;p[i+1]+=v;p[i+2]+=v}g.putImageData(d,0,0);
 g.strokeStyle='rgba(8,10,14,.75)';for(let i=0;i<7;i++){let x=300+rnd()*1400,y=300+rnd()*1400,a=rnd()*6.3;g.lineWidth=2+rnd()*3;g.beginPath();g.moveTo(x,y);for(let k=0;k<26;k++){a+=(rnd()-.5)*.9;x+=Math.cos(a)*22;y+=Math.sin(a)*22;g.lineTo(x,y)}g.stroke()}
 return c}
const ac=asphalt(),mk=(srgb)=>{const t=new T.CanvasTexture(ac);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(200/13,520/13);t.anisotropy=8;if(srgb)t.colorSpace=T.SRGBColorSpace;return t};
const gnd=new T.Mesh(new T.PlaneGeometry(200,520),new T.MeshStandardMaterial({map:mk(1),bumpMap:mk(0),bumpScale:1.6,roughness:.82,metalness:0,envMapIntensity:.35}));
gnd.rotation.x=-Math.PI/2;gnd.position.z=-170;gnd.receiveShadow=true;sc.add(gnd);

// ---------- paint
const wear=document.createElement('canvas');wear.width=wear.height=1024;{const g=wear.getContext('2d'),d=g.createImageData(1024,1024);for(let i=0;i<d.data.length;i+=4){const v=rnd()<.07?90+rnd()*120:0;d.data[i+3]=v}g.putImageData(d,0,0);for(let i=0;i<60;i++){g.globalAlpha=.5*rnd();g.beginPath();g.ellipse(rnd()*1024,rnd()*1024,2+rnd()*16,1+rnd()*4,rnd()*3,0,7);g.fill()}g.globalAlpha=1}
function paintTex(w,h,draw){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');draw(g);g.globalCompositeOperation='destination-out';for(let y=0;y<h;y+=1024)for(let x=0;x<w;x+=1024)g.drawImage(wear,x,y);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}
const pmat=(tex,col=0xffffff,em=.62)=>new T.MeshStandardMaterial({map:tex,color:col,emissive:col,emissiveMap:tex,emissiveIntensity:em,transparent:true,roughness:.6,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,envMapIntensity:.3});
const words=[];let ro=1;
// a word painted flat on the asphalt. size = cap-ish height in metres
function word(s,x,z,size,t0,{font='800 PXpx Mw',rot=0,anchor='c',em=.62,t1=1e9,col=0xffffff}={}){
 const px=320,m=document.createElement('canvas').getContext('2d');m.font=font.replace('PX',px);const w=Math.ceil(m.measureText(s).width)+40,h=Math.ceil(px*1.42);
 const tx=paintTex(w,h,g=>{g.font=font.replace('PX',px);g.fillStyle='#fff';g.textBaseline='alphabetic';g.fillText(s,20,px*1.05)});
 const k=size/px,me=new T.Mesh(new T.PlaneGeometry(w*k,h*k),pmat(tx,col,em));me.receiveShadow=true;me.renderOrder=ro++;
 const gr=new T.Group();me.rotation.set(-Math.PI/2,0,0);gr.add(me);gr.rotation.y=rot;const ww=(w-40)*k;
 let ox=anchor=='l'?ww/2:anchor=='r'?-ww/2:0;gr.position.set(x+ox,.02,z);sc.add(gr);words.push({gr,me,t0,t1});return{w:ww,gr,me}}
// left-to-right line of words, each stamped at its own time
function line(arr,x,z,size,o={}){const sp=size*.28,m=document.createElement('canvas').getContext('2d');m.font=(o.font||'800 PXpx Mw').replace('PX',320);
 const ws=arr.map(a=>m.measureText(a[0]).width*size/320),tot=ws.reduce((a,b)=>a+b,0)+sp*(arr.length-1);let cx=o.anchor=='l'?x:x-tot/2;arr.forEach((a,i)=>{word(a[0],cx,z,size,a[1],{...o,anchor:'l'});cx+=ws[i]+sp})}
const stripes=[];const wt=paintTex(256,1024,g=>{g.fillStyle='#fff';g.fillRect(0,0,256,1024)});
function stripe(x0,z0,x1,z1,w,t0=-9,t1=-8,em=.5){const L=Math.hypot(x1-x0,z1-z0),g=new T.PlaneGeometry(w,L);g.translate(0,L/2,0);const me=new T.Mesh(g,pmat(wt,0xffffff,em));me.receiveShadow=true;me.renderOrder=ro++;const gr=new T.Group();me.rotation.x=-Math.PI/2;gr.add(me);gr.position.set(x0,.015,z0);gr.rotation.y=-Math.atan2(x1-x0,-(z1-z0));sc.add(gr);stripes.push({me,t0,t1});return gr}

// ---------- rig
const M=(c,o={})=>new T.MeshPhysicalMaterial({color:c,roughness:.5,metalness:0,...o}),red=M(0xa00c14,{clearcoat:1,clearcoatRoughness:.15,roughness:.42,metalness:.1}),blk=M(0x15181c,{roughness:.6}),steel=M(0x8c959e,{metalness:.9,roughness:.32}),glass=M(0x0b141c,{roughness:.06,metalness:.4,clearcoat:1}),rub=M(0x0d0e10,{roughness:.9});
const E=(c,i)=>new T.MeshStandardMaterial({color:c,emissive:c,emissiveIntensity:i});
const add=(p,g,m,x=0,y=0,z=0,rx=0,ry=0,rz=0)=>{const e=new T.Mesh(g,m);e.position.set(x,y,z);e.rotation.set(rx,ry,rz);e.castShadow=e.receiveShadow=true;p.add(e);return e};
const box=(w,h,d,r=.05)=>new RB(w,h,d,3,Math.min(r,w/2.01,h/2.01,d/2.01)),cyl=(r,h,n=24)=>new T.CylinderGeometry(r,r,h,n);
const wheels=[];function wheel(p,x,z,r=.42,w=.3){const g=new T.Group();add(g,cyl(r,w,28),rub,0,0,0,0,0,Math.PI/2);add(g,cyl(r*.6,w+.02,20),steel,0,0,0,0,0,Math.PI/2);for(let i=0;i<5;i++){const a=i*1.257;add(g,box(w+.04,r*.18,r*.5,.02),blk,0,Math.sin(a)*r*.33,Math.cos(a)*r*.33,-a)}g.position.set(x,r,z);p.add(g);wheels.push({g,r});return g}
// smooth body from a side profile (z forward = -), extruded across x with bevel
function prof(pts,w,b=.09){const s=new T.Shape(pts.map(p=>new T.Vector2(p[0],p[1])));const g=new T.ExtrudeGeometry(s,{depth:w-2*b,bevelEnabled:true,bevelSize:b,bevelThickness:b,bevelSegments:5});g.translate(0,0,-(w-2*b)/2);g.rotateY(Math.PI/2);return g} // shape x -> -z
const truck=new T.Group();sc.add(truck);const brake=E(0xff1a10,2.2),hl=E(0xfff3d8,9),amber=E(0xff9a1c,2.6),blink=E(0xff9a1c,.2);
{const t=truck; // origin = rear axle / gooseneck, nose at z=-4.6
 add(t,prof([[-1.35,.55],[4.45,.5],[4.52,.95],[4.4,1.12],[2.75,1.25],[-1.4,1.25]],2.02),red);
 add(t,box(1.5,.1,1.55,.05),red,0,1.3,-3.6);add(t,box(.7,.09,1.2,.04),red,0,1.37,-3.55); // hood bulge
 add(t,prof([[.55,1.2],[2.75,1.2],[2.1,1.92],[.7,1.95]],1.78,.12),glass); // cabin
 add(t,box(1.5,.09,1.42,.04),red,0,2.02,-1.4); // roof
 for(const s of[-1,1]){for(const z of[-.62,-1.55])add(t,box(.07,.75,.1,.02),red,s*.87,1.55,z);add(t,box(.09,.8,.09,.02),red,s*.82,1.6,-2.42,.72);
  add(t,box(.3,.2,.16,.05),blk,s*1.18,1.42,-2.3);add(t,box(.07,.1,3.1,.03),steel,s*1.05,.5,-1.9);
  add(t,box(.34,.24,.1,.04),hl,s*.78,.92,-4.55);add(t,box(.12,.36,.08,.03),brake,s*.93,1.0,1.42);add(t,box(.1,.12,.08,.03),blink,s*.93,.74,1.42);
  add(t,box(.1,.14,1.05,.05),red,s*1.03,.98,-3.55);add(t,box(.22,.62,1.5,.12),red,s*1.12,.92,.0);
  wheel(t,s*.98,-3.55);wheel(t,s*1.12,0,.42,.36)}
 add(t,box(1.62,.08,1.86,.02),blk,0,1.24,.42); // bed floor
 for(const s of[-1,1])add(t,box(.1,.16,1.95,.04),red,s*.88,1.3,.42);add(t,box(1.8,.16,.09,.04),red,0,1.3,1.37);
 add(t,box(1.1,.34,.08,.04),blk,0,.9,-4.6);for(let i=0;i<4;i++)add(t,box(1.05,.03,.1,.01),steel,0,.79+i*.075,-4.62);
 add(t,box(2.02,.2,.22,.08),steel,0,.55,-4.62);add(t,box(1.9,.18,.18,.07),steel,0,.55,1.5);
 for(let i=0;i<5;i++)add(t,box(.12,.05,.07,.02),amber,-.52+i*.26,2.09,-1.95)}
const trailer=new T.Group();sc.add(trailer);const LEN=21.5;
{const t=trailer,yel=M(0xf2a516,{roughness:.4,clearcoat:.6}),wood=(()=>{const c=document.createElement('canvas');c.width=256;c.height=1024;const g=c.getContext('2d');for(let i=0;i<8;i++){g.fillStyle=`hsl(${28+rnd()*6},${28+rnd()*10}%,${30+rnd()*12}%)`;g.fillRect(i*32,0,31,1024);g.fillStyle='rgba(0,0,0,.18)';for(let k=0;k<30;k++)g.fillRect(i*32+rnd()*30,rnd()*1024,1,60+rnd()*200)}const x=new T.CanvasTexture(c);x.colorSpace=T.SRGBColorSpace;x.anisotropy=8;return new T.MeshStandardMaterial({map:x,roughness:.8})})();
 add(t,box(.22,.22,2.5,.04),blk,0,1.62,1.1);add(t,box(.2,.55,.2,.04),blk,0,1.4,0);add(t,box(.9,.75,.2,.04),blk,0,1.25,2.35);
 const L=LEN-2.2;add(t,box(2.5,.2,L,.03),blk,0,.88,2.2+L/2);add(t,box(2.3,.05,L-.1,.01),wood,0,1.0,2.2+L/2);
 for(const s of[-1,1]){add(t,box(.09,.12,L,.02),blk,s*1.24,1.03,2.2+L/2);for(let i=0;i<9;i++)add(t,box(.05,.09,.16,.02),amber,s*1.28,.9,3+i*2.2);for(const z of[13.6,14.6,15.6])wheel(t,s*1.05,z,.4,.34);add(t,box(.4,.05,3.1,.02),blk,s*1.1,.86,14.6);
  add(t,box(.3,.14,.06,.02),brake,s*.95,.86,LEN+.02);add(t,box(.14,.14,.06,.02),blink,s*.68,.86,LEN+.02)}
 // pipes
 const pv=M(0xdfe6ec,{roughness:.35}),cu=M(0x2f74b5,{roughness:.4});const P=[[-.75,0],[-.38,0],[0,0],[.38,0],[.75,0],[-.56,.33],[-.19,.33],[.19,.33],[.56,.33]];
 P.forEach((p,i)=>{const l=5.6+(i%3)*.25,g=new T.CylinderGeometry(.18,.18,l,20,1,true),m=(i<5?pv:cu).clone();m.side=T.DoubleSide;add(t,g,m,p[0],1.22+p[1],2.75+l/2,Math.PI/2)});
 for(const z of[3.6,7.4])add(t,box(1.95,.05,.1,.01),yel,0,1.76,z);
 // mini excavator
 const e=new T.Group();e.position.set(0,1.04,11);t.add(e);for(const s of[-1,1]){add(e,box(.36,.5,2.1,.22),rub,s*.72,.27,0);for(let i=0;i<9;i++)add(e,box(.4,.03,.1,.01),blk,s*.72,.535,-.85+i*.21)}
 add(e,box(1.2,.2,1.3,.05),blk,0,.45,0);add(e,box(1.5,.62,1.25,.16),yel,0,.95,.35);add(e,box(.95,1.0,1.0,.08),glass,-.22,1.62,-.15);add(e,box(1.05,.1,1.12,.05),yel,-.22,2.16,-.15);
 add(e,box(.24,.28,1.9,.06),yel,.42,1.5,-1.2,.42);add(e,box(.2,.24,1.35,.06),yel,.42,1.5,-2.35,-.62);add(e,cyl(.05,1.2,12),steel,.42,1.72,-1.25,Math.PI/2+.42);add(e,box(.62,.42,.42,.08),blk,.42,1.0,-2.86,.4);
 // lumber + ladder
 for(let y=0;y<3;y++)for(let x=0;x<5;x++)add(t,box(.26,.13,3.6,.015),M([0xc79a62,0xb98a52,0xd3a870][(x+y)%3],{roughness:.8}),-.75+x*.3,1.1+y*.15,15.2);
 for(const s of[-1,1])add(t,box(.06,.09,3.5,.01),steel,.93+s*.2,1.3,15.3);for(let i=0;i<10;i++)add(t,cyl(.025,.4,8),steel,.93,1.3,13.8+i*.33,0,0,Math.PI/2);
 // porta john
 const pj=M(0x1f63b8,{roughness:.55}),j=new T.Group();j.position.set(0,1.02,19.4);t.add(j);add(j,box(1.25,2.1,1.25,.06),pj,0,1.05,0);add(j,box(1.36,.16,1.36,.08),M(0xe9eef2,{roughness:.6}),0,2.18,0);add(j,box(.8,.2,.8,.09),M(0xe9eef2),0,2.3,0);add(j,cyl(.07,.4,12),blk,.42,2.4,-.42);add(j,box(.92,1.75,.05,.02),M(0x2f78cf),0,.98,.63);add(j,box(.16,.05,.05,.01),E(0xd8242a,1.2),.3,1.15,.67);
 for(const s of[-1,1])for(let i=0;i<3;i++)add(j,box(.05,.06,.8,.01),pj,s*.64,1.65+i*.12,0)}
const lampG=new T.Group();truck.add(lampG);const spot=new T.SpotLight(0xffe9c4,900,46,.62,.75,1.5);spot.position.set(0,1.5,-4.4);spot.target.position.set(0,0,-15);truck.add(spot,spot.target);
const tailL=new T.PointLight(0xff2418,14,9,1.8);tailL.position.set(0,1.1,LEN+.9);trailer.add(tailL);
const flagG=new T.PlaneGeometry(.5,.36,8,4),flag=new T.Mesh(flagG,new T.MeshStandardMaterial({color:0xff3b1e,side:T.DoubleSide,emissive:0xff3b1e,emissiveIntensity:.3}));flag.position.set(.56,1.6,8.7);trailer.add(flag);
function rig(x,z,yaw=0,ty=0){truck.position.set(x,0,z);truck.rotation.y=yaw;trailer.position.set(x,0,z);trailer.rotation.y=ty}

// ---------- lights
const moon=new T.DirectionalLight(0x9fc0f0,1.0);moon.castShadow=true;moon.shadow.mapSize.set(3072,3072);const sC=moon.shadow.camera;sC.near=1;sC.far=140;moon.shadow.bias=-.0006;moon.shadow.normalBias=.03;moon.shadow.radius=5;sc.add(moon,moon.target);
sc.add(new T.HemisphereLight(0x6f95c4,0x10141a,.4));
const pool=new T.SpotLight(0xffd9ae,1500,60,.62,1,1.6);sc.add(pool,pool.target);

// ---------- props
function car(x,z,col,rot=0){const g=new T.Group(),m=M(col,{clearcoat:1,roughness:.35,metalness:.3});add(g,prof([[-1.75,.35],[1.75,.35],[1.8,.72],[.95,.86],[-1.6,.92],[-1.8,.7]],1.6,.14),m);add(g,prof([[-1.35,.85],[.9,.8],[.25,1.32],[-.95,1.36]],1.34,.12),glass);add(g,box(1.05,.07,1.05,.03),m,0,1.45,.36);for(const s of[-1,1]){add(g,box(.32,.13,.08,.03),M(0xdfe8ee,{roughness:.1}),s*.55,.68,-1.88);add(g,box(.32,.12,.08,.03),M(0x7a1012),s*.55,.76,1.9);for(const q of[-1.1,1.1]){const w=add(g,cyl(.31,.2,20),rub,s*.72,.31,q,0,0,Math.PI/2)}}g.position.set(x,0,z);g.rotation.y=rot;sc.add(g);return g}
function cone(x,z){const g=new T.Group(),o=M(0xff5a14,{roughness:.55,emissive:0xff4a08,emissiveIntensity:.18}),w=M(0xffffff,{emissive:0xffffff,emissiveIntensity:.2});add(g,box(.62,.06,.62,.02),o,0,.03,0);add(g,new T.CylinderGeometry(.05,.23,.85,24),o,0,.47,0);add(g,new T.CylinderGeometry(.115,.165,.24,24),w,0,.55,0);g.position.set(x,0,z);g.scale.setScalar(1.35);sc.add(g);return g}
function tumble(r=1.25){const g=new T.Group(),m=M(0xb78a4f,{roughness:.9}),m2=M(0x8a6236,{roughness:.9});for(let i=0;i<46;i++){const pts=[];let v=new T.Vector3(rnd()-.5,rnd()-.5,rnd()-.5).normalize();const ax=new T.Vector3(rnd()-.5,rnd()-.5,rnd()-.5).normalize();for(let k=0;k<9;k++){v.applyAxisAngle(ax,.38+rnd()*.22);pts.push(v.clone().multiplyScalar(r*(.72+rnd()*.3)))}add(g,new T.TubeGeometry(new T.CatmullRomCurve3(pts),26,.018+rnd()*.022,5),i%3?m:m2)}sc.add(g);return g}
const tw=tumble();

// ================= SETS (all heading "up" = -z)
const Z2=-90,Z3=-190,Z4=-285;
// S1
line([['Long',-1.3],['day.',-.75]],0,-4.6,1.95);
{const L=['L','o','o','o','o','n','g'];let z=3.2;L.forEach((c,i)=>{const w=word(c,2.2,z,4.0,i*.25+(i>4?.25:0),{rot:-Math.PI/2,anchor:'c'});w.gr.position.z=z+w.w/2;w.gr.position.x=2.35;z+=w.w-.02;L.end=z})
 word('trailer.',.35,L.end+2.3,2.45,2.25,{anchor:'l'});console.log('long end',L.end)}
// S2 row of tiny stalls
{const w=2.85,z=Z2+1.6,h=4.4;for(let i=-3;i<=4;i++)stripe((i-.5)*w,z+h/2,(i-.5)*w,z-h/2,.13);stripe(-3.5*w,z+h/2,3.5*w,z+h/2,.13);
 word('Compact',0,z+.4,.6,-9,{font:'700 PXpx Rb'});word('only',0,z+1.15,.6,-9,{font:'700 PXpx Rb'});
 const c=[0x7f8b96,0x24476b,0xd9dde0,0x8b8f3a,0x5a2730,0xc7ccd1];[-3,-2,-1,1,2,3].forEach((i,k)=>car(i*w,z+.1,c[k],k%2?Math.PI:0));}
line([['Some',4.35],['hotels:',4.6]],0,Z2+8.4,1.5);
const cn=cone(.0,Z2+4.6),cn2=cone(-1.5,Z2+4.7),cn3=cone(1.5,Z2+4.7);
word('Nope.',0,Z2+12.9,3.7,7.0);
// S3 laps
const HW=8.8,HH=16.5,RR=7.6;
{const cs=[0x7f8b96,0x24476b,0xd9dde0,0x8b8f3a,0x5a2730,0xc7ccd1,0x3a5a4c,0x9aa3ab];let k=0;for(const q of[-1,1]){for(let i=0;i<4;i++)car((i-1.5)*2.75,Z3+q*6.3,cs[k++],q>0?Math.PI:0);for(let i=0;i<5;i++)stripe((i-2)*2.75,Z3+q*8.4,(i-2)*2.75,Z3+q*4.1,.13)}}
const lapW=[['Lap 1',8.25,9.2],['Lap 2',9.25,10.1],['Lap 9',10.25,99]].map(a=>word(a[0],0,Z3+.3,3.6,a[1],{t1:a[2]}));
const per=2*(2*(HW-RR)+2*(HH-RR))+2*Math.PI*RR;
function loop(s){s=((s%per)+per)%per;const a=2*(HH-RR),b=2*(HW-RR),c=Math.PI*RR/2;const seg=[[a,0],[c,1],[b,0],[c,1],[a,0],[c,1],[b,0],[c,1]];let x=HW,z=HH-RR,h=0;for(const [l,ar] of seg){const d=Math.min(s,l);if(!ar){x-=Math.sin(h)*d;z-=Math.cos(h)*d}else{const cx=x-Math.cos(h)*RR,cz=z+Math.sin(h)*RR,h2=h+d/RR;x=cx+Math.cos(h2)*RR;z=cz-Math.sin(h2)*RR;h=h2}s-=l;if(s<=0)break}return[x,z,h]}
// speed profile -> distance; tractrix for the trailer
const lapSp=t=>t<9.9?lerp(20,46,sm(pr(t,7.6,9.6))):lerp(46,5.5,sm(pr(t,9.9,10.7)));
const lapT=[];{const dt=1/240;let s=0;const tab=[];for(let t=6;t<12.6;t+=dt){tab.push(s);s+=lapSp(t)*dt}
 // want the nose on the right-hand straight (going up) at 10.75
 const i0=Math.round((10.75-6)/dt),off=1.0-tab[i0];let ty=null;tab.forEach((d,i)=>{const [x,z,h]=loop(d+off);const [xf,zf,hf]=loop(d+off+3);const tr=[x,z+Z3,Math.atan2(-(xf-x),-(zf-z))];if(ty===null)ty=tr[2]-.5;const [xb,zb]=loop(d+off-15);ty=Math.atan2(xb-x,zb-z);lapT.push([...tr,ty])})}
const lapAt=t=>lapT[cl(Math.round((t-6)*240),0,lapT.length-1)];
// tyre-track glow drawn by laps
const trk=[];{for(let i=0;i<150;i++){const m=new T.Mesh(new T.PlaneGeometry(1.7,1),new T.MeshBasicMaterial({color:0xffd9a0,transparent:true,opacity:0,depthWrite:false,blending:T.AdditiveBlending}));m.rotation.order='YXZ';sc.add(m);m.position.y=.012;trk.push(m)}}
// S4 + S5
line([['Or',12.0],['come',12.25],['to',12.5]],0,Z4-3.0,1.75);line([['our',12.625],['place.',12.75]],0,Z4+.0,1.95);
const Z5=Z4-72,RX=-5.4,lane=z=>RX*sm(pr(-(z-Z4),12,34));
// arrow: bends from centre to the stall lane
const arr=[];{const p=new T.CatmullRomCurve3(Array.from({length:14},(_,i)=>{const d=6.5+i*2.4;return new T.Vector3(lane(Z4-d),.018,Z4-d)}));const n=60,pt=p.getSpacedPoints(n);for(let i=0;i<n;i++){const a=pt[i],b=pt[i+1],L=a.distanceTo(b);const s=stripe(a.x,a.z,lerp(a.x,b.x,1.12),lerp(a.z,b.z,1.12),.75,12.9+i/n*.7,12.92+i/n*.7,.6)}
 const sh=new T.Shape([[0,2.4],[1.5,0],[-1.5,0]].map(a=>new T.Vector2(...a)));const hd=new T.Mesh(new T.ShapeGeometry(sh),new T.MeshStandardMaterial({color:0xffffff,emissive:0xffffff,emissiveIntensity:.6}));hd.rotation.order='YXZ';hd.rotation.x=-Math.PI/2;sc.add(hd);arr.hd=hd;arr.p=p}
// big stall drawn around the rig
const sx0=RX-2.35,sx1=RX+2.35,sB=Z5+17.2,sT=Z5-12.6;
stripe(sx0,sB,sx0,sT,.24,15.0,15.7,.7);stripe(sx1,sB,sx1,sT,.24,15.0,15.7,.7);stripe(sx0-.12,sT,sx1+.12,sT,.24,15.7,16.0,.7);
{const x=-2.2;line([['The',15.0],['whole',15.25]],x,Z5-7.6,2.3,{anchor:'l'});line([['rig',15.5],['fits.',15.75]],x,Z5-4.2,2.3,{anchor:'l'});
 const o={anchor:'l',font:'700 PXpx Rb'};line([['Free',16.0],['truck',16.125]],x+.05,Z5+.6,2.15,o);line([['and',16.25],['trailer',16.375]],x+.05,Z5+3.5,2.15,o);line([['parking.',16.5]],x+.05,Z5+6.4,2.15,o)}

// tumbleweed sprite for the closing card
let twSprite;

// ---------- timeline of the 3D world
const GL=.62; // glide length; every scene change is the same upward glide
const ez=p=>{return ioc(p)*.45+sm(p)*.55};const G=[4.0,8.0,12.0];
function camera(t){let x=0,z=0,h=17,tilt=.5;
 const st1=()=>{const p=ioc(pr(t,-.15,2.05)),o=ioc(pr(t,1.95,2.8));return[lerp(.55*p,1.6,o),lerp(lerp(-.9,16.5,p),12.3,o)-.25*Math.min(t+1,.95),lerp(lerp(17.5,20,p),41,o),lerp(.72,.42,o)]};
 const st2=()=>{const o=ioc(pr(t,6.15,6.95));return[0,lerp(Z2+3.6,Z2-1.2,o)-.12*(t-4),lerp(20.5,46,o),lerp(.75,.46,o)]};
 const st3=()=>[1.3,Z3+.6-.1*(t-8),lerp(53,50,pr(t,8,12)),.22];
 const st4=()=>{const p=ioc(pr(t,13.15,14.7));return[0,lerp(Z4-1.0,Z5+2.6,p)-.12*(t-12),lerp(20.5,45,sm(pr(t,13.2,14.8)))-.5*Math.max(0,t-15),lerp(.72,.34,p)]};
 const f=[st1,st2,st3,st4];let k=0;for(let i=0;i<3;i++){if(t>=G[i]+GL/2)k=i+1;if(Math.abs(t-G[i])<GL/2){const e=io((t-G[i])/GL+.5),a=f[i](),b=f[i+1]();return a.map((v,j)=>lerp(v,b[j],e))}}return f[k]()}
function world(t){
 const [cx,cz,h,ti]=camera(t),d=h/2/Math.tan(17.5*Math.PI/180);cam.position.set(cx,Math.cos(ti)*d,cz+Math.sin(ti)*d);cam.up.set(0,0,-1);cam.lookAt(cx,0,cz);
 const r=Math.max(16,h*.62);if(sC.right!==r){sC.left=-r;sC.right=r;sC.top=r;sC.bottom=-r;sC.updateProjectionMatrix()}
 moon.target.position.set(cx,0,cz);moon.position.set(cx-26,58,cz-24);pool.target.position.set(cx+1,0,cz-1);pool.position.set(cx+h*.12,34,cz-h*.18);
 // rig
 let dist=0,bl=0;brake.emissiveIntensity=1.2;
 if(t<G[0]){const z=lerp(7.6,3.6,1-Math.exp(-1.1*(t+1)))-.28*(t+1);rig(-1.75,z+0);dist=-z}
 else if(t<G[1]){const p=pr(t,5.15,6.55),e=p<1?sm(p):1;const zr=lerp(Z2-12.5,Z2+4.75,e);const j=t>6.55?Math.exp(-9*(t-6.55))*Math.sin(40*(t-6.55))*.12:0;rig(0,zr-LEN+j);dist=zr;brake.emissiveIntensity=p>0?3.2:1.2}
 else if(t<G[2]){const a=lapAt(t);rig(a[0],a[1],a[2],a[3]);dist=t*20}
 else{const p=pr(t,13.0,15.0),e=p;const u=lerp(Z4+15,Z5-7.0,ez(p));const x=lane(u),x2=lane(u-3),xb=lane(u+15);rig(x,u,Math.atan2(-(x2-x),3),Math.atan2(xb-x,15));const j=t>15?Math.exp(-8*(t-15))*Math.sin(30*(t-15))*.08:0;truck.position.z+=j;trailer.position.z+=j;dist=u;brake.emissiveIntensity=t>14.4?3.4:1.2;bl=t>13.3&&t<14.6&&(t*4%1)<.5?1:0}
 blink.emissiveIntensity=bl?7:.15;tailL.intensity=10*brake.emissiveIntensity;
 for(const w of wheels)w.g.rotation.x=dist/w.r;
 {const p=flagG.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i);p.setZ(i,Math.sin(t*14+x*9)*.09*(x+.25)*2)}p.needsUpdate=true}
 // words: drop in fast, land soft, tiny squash
 for(const w of words){const v=t>=w.t0-.001&&t<w.t1;w.gr.visible=v;if(!v)continue;const p=pr(t,w.t0,w.t0+.34),e=outE(p);w.gr.position.y=.02+(1-e)*3.2;const s=1+(1-e)*.35;w.gr.scale.set(s,1,s);w.me.material.opacity=cl(p*6);w.me.material.emissiveIntensity=.62+1.3*Math.exp(-7*(t-w.t0))}
 for(const s of stripes){const p=pr(t,s.t0,s.t1);s.me.visible=p>0;s.me.scale.y=Math.max(.001,p>=1?1:outE(p*1.0)*(1-0)+0)}
 // arrow head
 {const p=pr(t,12.9,13.6);arr.hd.visible=p>0;if(p>0){const a=arr.p.getPointAt(Math.min(.999,p)),b=arr.p.getTangentAt(Math.min(.999,p));arr.hd.position.set(a.x,.03,a.z);arr.hd.rotation.y=Math.atan2(-b.x,-b.z)}}
 // cone gets flattened (all three)
 for(const [c,tt] of[[cn,6.5],[cn2,9e9],[cn3,9e9]]){const p=pr(t,tt-.05,tt+.06);c.scale.set(1.35*(1+.75*p),1.35*(1-.9*p),1.35*(1+.75*p))}
 {const k=t>6.5?Math.exp(-5*(t-6.5))*Math.sin(22*(t-6.5))*.35:0;cn2.rotation.z=k;cn3.rotation.z=-k}
 // tyre glow
 const lapOn=t>7.6&&t<12.4;for(let i=0;i<trk.length;i++){const m=trk[i];m.visible=lapOn;if(!lapOn)continue;const a=lapAt(t-.0075*(i+1)*2.2);m.position.set(a[0],.012,a[1]);const a2=lapAt(t-.0075*(i+2)*2.2);m.scale.y=Math.max(.01,Math.hypot(a[0]-a2[0],a[1]-a2[1])*1.02);m.rotation.set(-Math.PI/2,a[2],0);m.material.opacity=.20*Math.pow(1-i/trk.length,1.6)*pr(lapSp(t),5,30)}
 // tumbleweed overtakes
 {const p=pr(t,10.45,11.85);tw.visible=t>10.3&&t<12.4;const z=lerp(Z3+27,Z3-29,p*.85+.15*p*p),b=Math.abs(Math.sin(p*Math.PI*4.5))*2.2;tw.position.set(12.4+Math.sin(p*7)*.4,1.6+b,z);tw.scale.setScalar(1.35);tw.rotation.set(z/1.7,.3,p*3)}
 R.setClearColor(0,1);R.render(sc,cam)}

// ---------- 2D layer: photos and card, drawn in 1080x1920 units
function cover(g,im,z,dx,dy){const s=Math.max(1080/im.width,1920/im.height)*z,w=im.width*s,h=im.height*s;g.drawImage(im,(1080-w)/2+dx,(1920-h)/2+dy,w,h)}
function txt(g,s,x,y,f,c,al='center'){g.font=f;g.fillStyle=c;g.textAlign=al;g.textBaseline='alphabetic';g.fillText(s,x,y)}
function sGold(g,t){const u=t-17,z=1.03+.018*u;cover(g,gold,z,0,10+6*u);
 const a=outE(pr(t,17.25,17.95)),b=outE(pr(t,17.45,18.15));g.save();g.beginPath();g.rect(0,0,1080,748);g.clip();g.shadowColor='rgba(0,20,50,.45)';g.shadowBlur=30;
 txt(g,'Wills Point,',540,lerp(960,430,a)-5*u,'800 132px Mw','#fff');txt(g,'Texas',540,lerp(1120,585,b)-5*u,'800 132px Mw','#fff');g.restore();
 cover(g,goldfg,z,0,10+6*u)}
function sKing(g,t){const u=t-19,z=1.04+.02*u;g.save();g.filter='none';cover(g,king,z,-8*u,20);
 const f=(px,py)=>[(px/400-.5)*1080*z+540-8*u,(py/711-.5)*1920*z+960+20];
 g.save();const p1=f(80,203.4),p2=f(360,222.5);g.beginPath();g.moveTo(-50,-50);g.lineTo(1200,-50);g.lineTo(1200,p2[1]+9);g.lineTo(p2[0],p2[1]);g.lineTo(p1[0],p1[1]);g.lineTo(-50,p1[1]-8);g.clip();
 const a=outE(pr(t,19.2,19.85)),b=outE(pr(t,20.0,20.65));
 g.transform(1,.0,0,1,0,0);txt(g,'You’re parked.',560,lerp(760,360,a)-3*u,'800 112px Mw','#012A4D');txt(g,'Go to bed.',560,lerp(900,500,b)-3*u,'800 128px Mw','#012A4D');g.restore();
 const v=g.createLinearGradient(0,1300,0,1920);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(1,20,40,.35)');g.fillStyle=v;g.fillRect(0,1300,1080,620);g.restore()}
function rr(g,x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r)}
function sCard(g,t){const T0=21.5;g.fillStyle='#fff';g.fillRect(0,0,1080,1920);
 const up=(a,d=60)=>{const p=pr(t,T0+a,T0+a+.55);g.globalAlpha=cl(p*4);return (1-outE(p))*d};
 let y=up(.1);const lw=760,lh=lw*logo.height/logo.width;g.drawImage(logo,540-lw/2,300+y,lw,lh);
 y=up(.5,90);txt(g,'Book direct',540,680+y,'800 128px Mw','#012A4D');y=up(.75,90);
 g.font='800 128px Mw';const w1=g.measureText('and save ').width,w2=g.measureText('10%').width,x0=540-(w1+w2)/2;txt(g,'and save ',x0,840+y,'800 128px Mw','#012A4D','left');txt(g,'10%',x0+w1,840+y,'800 128px Mw','#DA2E34','left');
 y=up(1.0,70);g.fillStyle='#012A4D';rr(g,130,940+y,820,150,75);g.fill();txt(g,'Call (903) 873-7500',540,1036+y,'700 66px Rb','#fff');
 y=up(1.25,70);txt(g,'mericainnandsuites.com',540,1192+y,'700 68px Rb','#012A4D');
 // tumbleweed's own stall
 const sx=300,sy=1270,sw=230,sh=215;const p=pr(t,T0+1.5,T0+2.0);g.globalAlpha=1;g.strokeStyle='#012A4D';g.lineWidth=9;g.lineCap='butt';const q1=outE(p);if(p>0){g.beginPath();g.moveTo(sx,sy);g.lineTo(sx,sy+sh*q1);g.moveTo(sx+sw,sy);g.lineTo(sx+sw,sy+sh*q1);g.stroke();const q2=outE(pr(t,T0+1.8,T0+2.1));if(q2>0){g.beginPath();g.moveTo(sx-4,sy+sh);g.lineTo(sx+(sw+4)*q2,sy+sh);g.stroke()}}
 const r=pr(t,T0+1.75,T0+2.85);if(r>0){const e=1-Math.pow(1-r,3);const x=lerp(1300,sx+sw/2,e),hop=Math.abs(Math.sin(r*Math.PI*2.5))*90*(1-r);const wob=r>=1?Math.exp(-5*(t-T0-2.85))*Math.sin(16*(t-T0-2.85))*.12:0;g.save();g.globalAlpha=.16;g.fillStyle='#012A4D';g.beginPath();g.ellipse(x,sy+sh-22,72,12,0,0,7);g.fill();g.globalAlpha=1;g.translate(x,sy+sh-112-hop);g.rotate((x-sx-sw/2)/95+wob);g.drawImage(twSprite,-105,-105,210,210);g.restore()}
 y=up(2.85,40);txt(g,'Tumbleweeds',sx+sw+40,1365+y,'700 48px Rb','#012A4D','left');txt(g,'park free too.',sx+sw+40,1425+y,'700 48px Rb','#012A4D','left');
 g.globalAlpha=1;up(1.25,0);txt(g,'Rooms and 10% off subject to availability.',540,1552,'500 32px Rb','#5B6B7C');g.globalAlpha=1}
const shots=[[18,sGold],[20,sKing],[22.5,sCard]];
function draw(t){ // into D
 D.setTransform(1,0,0,1,0,0);D.globalAlpha=1;let base=-1;for(let i=0;i<3;i++)if(t>=shots[i][0]+GL/2)base=i;
 let tr=-1,e=0;for(let i=0;i<3;i++)if(Math.abs(t-shots[i][0])<GL/2){tr=i;e=io((t-shots[i][0])/GL+.5)}
 const one=(i,off)=>{D.save();D.setTransform(S,0,0,S,0,off*H);D.beginPath();D.rect(0,0,1080,1920);D.clip();if(i<0){world(t);D.drawImage(R.domElement,0,0,1080,1920);const v=D.createRadialGradient(540,900,500,540,960,1250);v.addColorStop(0,'rgba(0,8,20,0)');v.addColorStop(1,'rgba(0,8,20,.62)');D.fillStyle=v;D.fillRect(0,0,1080,1920)}else shots[i][1](D,t-1);D.restore()};
 if(tr<0)one(base,0);else{one(tr-1,e);one(tr,e-1)}}
// sprite
{const vis=[];sc.traverse(o=>{if(o.isMesh||o.isGroup)vis.push([o,o.visible])});sc.children.forEach(o=>{if(!o.isLight&&o!==tw)o.visible=false});tw.visible=true;tw.position.set(0,0,0);tw.rotation.set(0,0,0);const bg=sc.background;sc.background=null;const c2=new T.OrthographicCamera(-1.4,1.4,1.4*16/9,-1.4*16/9,.1,50);c2.position.set(0,0,10);moon.position.set(-5,8,10);moon.target.position.set(0,0,0);sc.environmentIntensity=1.5;R.setClearColor(0,0);R.render(sc,c2);twSprite=document.createElement('canvas');twSprite.width=twSprite.height=W;twSprite.getContext('2d').drawImage(R.domElement,0,(W-H)/2);sc.background=bg;sc.environmentIntensity=.24;vis.forEach(([o,v])=>o.visible=v)}
// motion blur: how many sub-frames this frame needs
const near=(t,a,b)=>t>a&&t<b;
function subs(t){for(const g of[4,8,12,18,20,22.5])if(Math.abs(t-g)<GL*.33)return g>18?64:Math.abs(t-g)<GL*.2?28:14;if(near(t,.2,1.7)||near(t,2.1,2.7)||near(t,6.3,6.8)||near(t,13.3,14.5))return 5;if(near(t,8.4,10.6))return 3;return words.some(w=>t>=w.t0-.02&&t<w.t0+.1)?4:1}
window.frame=async(n,fps=30,blur=true)=>{const t=n/fps-1,k=blur?subs(t):1,lo=k>=5?.5:1;if(S>1&&lo!==R.lo){R.lo=lo;R.setSize(W*lo,H*lo,false)}for(let i=0;i<k;i++){draw(Math.max(-1,t+(k>1?((i+.5)/k-.5)*.55/fps:0)));C.globalAlpha=1/(i+1);C.drawImage(tmp,0,0)}C.globalAlpha=1;return out.toDataURL('image/jpeg',.95)};
window.still=t=>{draw(t);C.globalAlpha=1;C.drawImage(tmp,0,0);return out.toDataURL('image/jpeg',.9)};
window.ready=1;
