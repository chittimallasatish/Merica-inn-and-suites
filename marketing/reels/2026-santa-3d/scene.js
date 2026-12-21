import * as THREE from 'three';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

const Q=new URLSearchParams(location.search), DPR=+(Q.get('dpr')||1), FAST=Q.has('fast');
const W=1080,H=1920;
const canvas=document.getElementById('gl');
const renderer=new THREE.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(DPR);renderer.setSize(W,H,false);
renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=.82;
const scene=new THREE.Scene();scene.background=new THREE.Color('#2a1d14');
const pmrem=new THREE.PMREMGenerator(renderer);scene.environment=pmrem.fromScene(new RoomEnvironment(),0.04).texture;scene.environmentIntensity=0.22;
const camera=new THREE.PerspectiveCamera(40,W/H,0.05,60);

// ---------- helpers ----------
let sd=11;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
const cl=x=>Math.min(1,Math.max(0,x)),ease=x=>{x=cl(x);return x*x*(3-2*x)},lerp=(a,b,t)=>a+(b-a)*t;
const fabric=(c,sheen='#ffffff')=>new THREE.MeshPhysicalMaterial({color:c,roughness:.82,sheen:1,sheenColor:new THREE.Color(sheen),sheenRoughness:.45});
const M={
 red:fabric('#c41b29','#ff9a9a'), redDk:fabric('#9e1420','#ff8080'),
 fur:new THREE.MeshStandardMaterial({color:'#f6f4ef',roughness:1}),
 boot:new THREE.MeshPhysicalMaterial({color:'#17171a',roughness:.35,clearcoat:.6,clearcoatRoughness:.3}),
 skinS:new THREE.MeshPhysicalMaterial({color:'#f3c3a2',roughness:.55,sheen:.6,sheenColor:new THREE.Color('#ffb4a0')}),
 skinC:new THREE.MeshPhysicalMaterial({color:'#b57a52',roughness:.5,sheen:.5,sheenColor:new THREE.Color('#e0a080')}),
 cheek:new THREE.MeshPhysicalMaterial({color:'#f0948a',roughness:.6,transparent:true,opacity:.55}),
 nose:new THREE.MeshPhysicalMaterial({color:'#ee9583',roughness:.45,clearcoat:.3}),
 eyeW:new THREE.MeshPhysicalMaterial({color:'#ffffff',roughness:.12,clearcoat:1}),
 iris:new THREE.MeshPhysicalMaterial({color:'#4a2f1d',roughness:.2,clearcoat:1}),
 irisB:new THREE.MeshPhysicalMaterial({color:'#2d6aa0',roughness:.2,clearcoat:1}),
 pupil:new THREE.MeshBasicMaterial({color:'#0b0705'}),
 spec:new THREE.MeshBasicMaterial({color:'#ffffff'}),
 gold:new THREE.MeshStandardMaterial({color:'#e3b448',metalness:1,roughness:.25}),
 black:new THREE.MeshPhysicalMaterial({color:'#151313',roughness:.4,clearcoat:.5}),
 mouth:new THREE.MeshStandardMaterial({color:'#4a0f12',roughness:.7}),
 tongue:new THREE.MeshStandardMaterial({color:'#d4636a',roughness:.6}),
 navy:fabric('#123b67','#7fa8d8'), white:fabric('#f7f7f5'), tie:fabric('#d12a33','#ff9a9a'),
 hair:new THREE.MeshPhysicalMaterial({color:'#1e140f',roughness:.55,sheen:1,sheenColor:new THREE.Color('#6b4a38')}),
 brow:new THREE.MeshStandardMaterial({color:'#1e140f',roughness:.8}),
 mitten:new THREE.MeshPhysicalMaterial({color:'#1b1b1e',roughness:.85,sheen:1,sheenColor:new THREE.Color('#555')}),
};
const S=(r,m,ws=32,hs=24)=>new THREE.Mesh(new THREE.SphereGeometry(r,ws,hs),m);
const Cap=(r,l,m)=>new THREE.Mesh(new THREE.CapsuleGeometry(r,l,10,24),m);
const add=(p,o,x=0,y=0,z=0,s)=>{o.position.set(x,y,z);if(s)o.scale.set(...s);p.add(o);return o;};
const shadowAll=o=>o.traverse(m=>{if(m.isMesh){m.castShadow=true;m.receiveShadow=true;}});
// cheap value noise for fluffy fur
const h3=(x,y,z)=>{const s=Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453;return s-Math.floor(s);};
function noise3(x,y,z){const X=Math.floor(x),Y=Math.floor(y),Z=Math.floor(z),fx=x-X,fy=y-Y,fz=z-Z,u=t=>t*t*(3-2*t);let r=0;
 for(let i=0;i<2;i++)for(let j=0;j<2;j++)for(let k=0;k<2;k++)r+=h3(X+i,Y+j,Z+k)*(i?u(fx):1-u(fx))*(j?u(fy):1-u(fy))*(k?u(fz):1-u(fz));return r;}
function fluff(geo,amp,freq){const p=geo.attributes.position,n=geo.attributes.normal,v=new THREE.Vector3();
 for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const d=(noise3(v.x*freq,v.y*freq,v.z*freq)-.5)*2*amp+(noise3(v.x*freq*3,v.y*freq*3,v.z*freq*3)-.5)*amp*.6;
  p.setXYZ(i,v.x+n.getX(i)*d,v.y+n.getY(i)*d,v.z+n.getZ(i)*d);}geo.computeVertexNormals();return geo;}
const Fur=(geo,amp=.012,f=18)=>new THREE.Mesh(fluff(geo,amp,f),M.fur);

// ---------- eye with lids ----------
function Eye(parent,x,y,z,r,skin,irisM){
 const g=add(parent,new THREE.Group(),x,y,z);
 add(g,S(r,M.eyeW));
 const look=add(g,new THREE.Group());
 const ir=add(look,S(r*.56,irisM,24,16),0,0,r*.74,[1,1,.5]);
 add(look,S(r*.3,M.pupil,20,12),0,0,r*.92,[1,1,.3]);
 add(look,S(r*.11,M.spec,12,8),r*.2,r*.24,r*1.0);
 const lidGeo=new THREE.SphereGeometry(r*1.08,28,16,0,Math.PI*2,0,Math.PI/2);
 const up=add(g,new THREE.Mesh(lidGeo,skin)),lo=add(g,new THREE.Mesh(lidGeo,skin));
 lo.rotation.x=Math.PI;
 return {g,look,set(open,lx=0,ly=0){up.rotation.x=lerp(0,-1.25,open)-0.05;lo.rotation.x=Math.PI+lerp(0,0.9,open);look.rotation.y=lx;look.rotation.x=-ly;}};
}
// ---------- two-bone arm ----------
function Arm(parent,side,sx,sy,sz,L1,L2,r,mat,cuffMat,handFn){
 const sh=add(parent,new THREE.Group(),sx,sy,sz);
 const tw=add(sh,new THREE.Group());
 add(tw,S(r*1.05,mat));
 add(tw,Cap(r,L1,mat),0,-L1/2);
 const el=add(tw,new THREE.Group(),0,-L1,0);
 add(el,S(r*.98,mat));
 add(el,Cap(r*.92,L2,mat),0,-L2/2);
 const cuff=add(el,cuffMat===M.fur?Fur(new THREE.TorusGeometry(r*1.02,r*.42,14,28),.008,30):new THREE.Mesh(new THREE.TorusGeometry(r*.9,r*.22,10,24),cuffMat),0,-L2+r*.2);
 cuff.rotation.x=Math.PI/2;
 const hand=add(el,new THREE.Group(),0,-L2-r*.55);
 handFn(hand);
 return {sh,tw,el,hand,set(rz,rx,bend,twist=0){sh.rotation.z=rz;tw.rotation.x=rx;tw.rotation.y=twist;el.rotation.x=bend;}};
}
// ---------- SANTA ----------
const santa=new THREE.Group();scene.add(santa);
const sBody=add(santa,new THREE.Group());
const legs=[];for(const x of [-.17,.17]){const lg=add(sBody,new THREE.Group(),x,.62,0);add(lg,Cap(.13,.34,M.redDk),0,-.24);
 const bt=add(lg,new THREE.Group(),0,-.52);add(bt,Cap(.12,.16,M.boot),0,0,.06).rotation.x=Math.PI/2;add(bt,Fur(new THREE.TorusGeometry(.13,.05,12,24)),0,.12).rotation.x=Math.PI/2;legs.push(lg);}
const torso=add(sBody,new THREE.Group(),0,1.02,0);
add(torso,S(.52,M.red,48,36),0,0,0,[1,1.06,.88]);
add(torso,Fur(new THREE.TorusGeometry(.47,.075,16,64)),0,-.36,0,[1,1,.86]).rotation.x=Math.PI/2;
add(torso,Fur(new THREE.BoxGeometry(.13,.78,.08,4,16,2),.012,22),0,0,.45).rotation.x=-.08;
const belt=add(torso,new THREE.Mesh(new THREE.TorusGeometry(.488,.05,12,64),M.black),0,-.08,0,[1,1,.88]);belt.rotation.x=Math.PI/2;
const buckle=add(torso,new THREE.Mesh(new THREE.TorusGeometry(.085,.02,8,4),M.gold),0,-.08,.465);buckle.rotation.z=Math.PI/4;buckle.scale.set(1.2,1,1);
add(torso,Fur(new THREE.TorusGeometry(.2,.06,12,32)),0,.5,0,[1,1,.8]).rotation.x=Math.PI/2;
const sHead=add(sBody,new THREE.Group(),0,1.72,0.02);
add(sHead,S(.25,M.skinS,48,36),0,0,0,[1,1.04,.96]);
for(const x of [-.25,.25])add(sHead,S(.06,M.skinS),x,-.01,-.02,[.6,1,.8]);
for(const x of [-.13,.13])add(sHead,S(.07,M.cheek),x,-.06,.19,[1,.8,.5]);
add(sHead,S(.065,M.nose),0,-.02,.25,[1,.9,.9]);
const sEyes=[Eye(sHead,-.085,.06,.19,.052,M.skinS,M.irisB),Eye(sHead,.085,.06,.19,.052,M.skinS,M.irisB)];
const glasses=add(sHead,new THREE.Group(),0,.06,.235);
for(const x of [-.088,.088]){const t=add(glasses,new THREE.Mesh(new THREE.TorusGeometry(.068,.006,8,40),M.gold),x,0,0);}
add(glasses,new THREE.Mesh(new THREE.TorusGeometry(.022,.005,6,16,Math.PI),M.gold),0,.005,0);
const sBrows=[];for(const x of [-.09,.09]){const b=add(sHead,Fur(new THREE.CapsuleGeometry(.03,.08,8,16),.01,40),x,.15,.2);b.rotation.z=Math.PI/2+(x<0?-.15:.15);sBrows.push(b);}
// beard: fluffy volume + curls
const beard=add(sHead,new THREE.Group(),0,-.14,.05);
add(beard,Fur(new THREE.SphereGeometry(.26,40,30),.03,9),0,-.06,0,[1.08,1.1,.82]);
for(let i=0;i<26;i++){const a=rnd()*Math.PI*.8+Math.PI*1.1,rr=.12+rnd()*.09;add(beard,Fur(new THREE.SphereGeometry(.05+rnd()*.025,16,12),.008,30),Math.cos(a)*rr*1.15,Math.sin(a)*rr-.06,.12+rnd()*.07);}
const sMouth=add(sHead,new THREE.Group(),0,-.125,.262);
add(sMouth,S(.055,M.mouth,24,16),0,0,0,[1,1,.5]);add(sMouth,S(.03,M.tongue,16,12),0,-.025,.01,[1.2,.6,.5]);
for(const x of [-1,1]){const m=add(sHead,Fur(new THREE.CapsuleGeometry(.04,.07,8,16),.008,35),x*.07,-.08,.24);m.rotation.z=x*1.25;}
// hat
const hat=add(sHead,new THREE.Group(),0,.19,0);
add(hat,Fur(new THREE.TorusGeometry(.235,.07,16,48),.014,20),0,0,0,[1,1,.95]).rotation.x=Math.PI/2;
const hatPts=[];for(let i=0;i<=10;i++){const t=i/10;hatPts.push(new THREE.Vector3(Math.pow(t,2.2)*.34,t*.4-Math.pow(t,3)*.12,-t*.06));}
const hatCurve=new THREE.CatmullRomCurve3(hatPts);
const hatGeo=new THREE.TubeGeometry(hatCurve,40,1,32,false);{const p=hatGeo.attributes.position;const v=new THREE.Vector3(),c=new THREE.Vector3();
 for(let i=0;i<p.count;i++){const seg=Math.floor(i/33)/40;c.copy(hatCurve.getPointAt(Math.min(1,seg)));v.fromBufferAttribute(p,i).sub(c);const rad=lerp(.225,.03,seg);v.multiplyScalar(rad);p.setXYZ(i,c.x+v.x,c.y+v.y,c.z+v.z);}hatGeo.computeVertexNormals();}
add(hat,new THREE.Mesh(hatGeo,M.red),0,.03,0);
const pom=add(hat,new THREE.Group(),.34,.29,-.06);add(pom,Fur(new THREE.SphereGeometry(.075,24,18),.018,22));
// santa hands + props
const SP={};
const mitten=(h,key)=>{add(h,S(.1,M.mitten),0,0,0,[1,1.1,.8]);const th=add(h,Cap(.035,.06,M.mitten),.08,.02,.02);th.rotation.z=-.6;SP[key+'thumb']=th;};
const sArmA=Arm(sBody,1,.46,1.36,0,.3,.28,.105,M.red,M.fur,h=>mitten(h,'A'));
const sArmB=Arm(sBody,-1,-.46,1.36,0,.3,.28,.105,M.red,M.fur,h=>mitten(h,'B'));
// candy cane (in B hand)
{const g=add(sArmA.hand,new THREE.Group(),0,.02,.02);const curve=new THREE.CatmullRomCurve3([new THREE.Vector3(0,-.12,0),new THREE.Vector3(0,.25,0),new THREE.Vector3(0,.34,0),new THREE.Vector3(.04,.39,0),new THREE.Vector3(.1,.37,0),new THREE.Vector3(.11,.3,0)]);
 const cv=document.createElement('canvas');cv.width=64;cv.height=512;const c=cv.getContext('2d');c.fillStyle='#fff';c.fillRect(0,0,64,512);c.fillStyle='#d81f2c';for(let y=-64;y<600;y+=56){c.beginPath();c.moveTo(0,y);c.lineTo(64,y+40);c.lineTo(64,y+64);c.lineTo(0,y+24);c.fill();}
 const tx=new THREE.CanvasTexture(cv);tx.colorSpace=THREE.SRGBColorSpace;tx.wrapS=tx.wrapT=THREE.RepeatWrapping;tx.repeat.set(1,3);
 add(g,new THREE.Mesh(new THREE.TubeGeometry(curve,48,.022,12,false),new THREE.MeshPhysicalMaterial({map:tx,roughness:.25,clearcoat:1})));g.rotation.z=Math.PI;SP.cane=g;}
// scroll list (in B hand): rolled top + long paper
{const g=add(sArmB.hand,new THREE.Group(),0,0,.08);const cv=document.createElement('canvas');cv.width=256;cv.height=1024;const c=cv.getContext('2d');
 c.fillStyle='#f3e6c4';c.fillRect(0,0,256,1024);c.fillStyle='#7a2a1a';c.font='bold 30px serif';c.fillText('NICE LIST',48,60);c.strokeStyle='#b08a5a';c.lineWidth=3;
 for(let y=100;y<1010;y+=34){c.beginPath();c.moveTo(24,y);c.lineTo(24+150+((y*37)%60),y);c.stroke();c.fillStyle='#2e8b45';c.fillText('✓',210,y+6);c.fillStyle='#7a2a1a';}
 const tx=new THREE.CanvasTexture(cv);tx.colorSpace=THREE.SRGBColorSpace;
 const paper=new THREE.Mesh(new THREE.PlaneGeometry(.26,1,1,24),new THREE.MeshStandardMaterial({map:tx,side:THREE.DoubleSide,roughness:.9}));
 paper.geometry.translate(0,-.5,0);const pp=add(g,new THREE.Group());pp.add(paper);
 add(g,new THREE.Mesh(new THREE.CylinderGeometry(.03,.03,.3,16),new THREE.MeshStandardMaterial({color:'#e8d6a8',roughness:.8})),0,0,0).rotation.z=Math.PI/2;
 SP.scroll=g;SP.paper=pp;}
// room key card (world object, moved by script)
const keyCard=new THREE.Group();scene.add(keyCard);
{const cv=document.createElement('canvas');cv.width=256;cv.height=400;const c=cv.getContext('2d');c.fillStyle='#fff';c.fillRect(0,0,256,400);c.fillStyle='#012A4D';c.fillRect(0,0,256,90);c.fillStyle='#fff';c.font='bold 44px sans-serif';c.fillText('MERICA',30,62);
 c.fillStyle='#DA2E34';c.beginPath();for(let i=0;i<10;i++){const a=i*Math.PI/5-Math.PI/2,r=i%2?32:78;c.lineTo(128+Math.cos(a)*r,235+Math.sin(a)*r);}c.fill();c.fillStyle='#c9a24a';c.fillRect(0,370,256,30);
 const tx=new THREE.CanvasTexture(cv);tx.colorSpace=THREE.SRGBColorSpace;
 add(keyCard,new THREE.Mesh(new THREE.BoxGeometry(.11,.17,.006),[M.white,M.white,M.white,M.white,new THREE.MeshPhysicalMaterial({map:tx,roughness:.2,clearcoat:1,emissive:'#ffffff',emissiveMap:tx,emissiveIntensity:0}),M.white]));}
const keyGlow=new THREE.PointLight('#ffd28a',0,1.5,2);keyCard.add(keyGlow);
shadowAll(santa);

// ---------- CLERK ----------
const clerk=new THREE.Group();scene.add(clerk);
const cBody=add(clerk,new THREE.Group());
add(cBody,Cap(.2,.5,M.navy),-.1,.55,0);add(cBody,Cap(.2,.5,M.navy),.1,.55,0);
const cTorso=add(cBody,new THREE.Group(),0,1.3,0);
add(cTorso,Cap(.3,.42,M.navy),0,0,0,[1.15,1,.72]);
{const sh=new THREE.Shape();sh.moveTo(-.11,.33);sh.lineTo(0,.02);sh.lineTo(.11,.33);sh.lineTo(-.11,.33);const m=add(cTorso,new THREE.Mesh(new THREE.ShapeGeometry(sh),M.white),0,0,.218);
 const tie=new THREE.Shape();tie.moveTo(-.025,.31);tie.lineTo(.025,.31);tie.lineTo(.035,.12);tie.lineTo(0,.07);tie.lineTo(-.035,.12);add(cTorso,new THREE.Mesh(new THREE.ShapeGeometry(tie),M.tie),0,0,.222);
 for(const x of [-1,1]){const l=add(cTorso,new THREE.Mesh(new THREE.BoxGeometry(.05,.3,.015),M.navy),x*.075,.17,.222);l.rotation.z=x*.35;}
 const tagc=document.createElement('canvas');tagc.width=128;tagc.height=48;const c=tagc.getContext('2d');c.fillStyle='#e8c46a';c.fillRect(0,0,128,48);c.fillStyle='#012A4D';c.font='bold 26px sans-serif';c.fillText('MERICA',12,33);
 const tt=new THREE.CanvasTexture(tagc);tt.colorSpace=THREE.SRGBColorSpace;add(cTorso,new THREE.Mesh(new THREE.PlaneGeometry(.1,.0375),new THREE.MeshStandardMaterial({map:tt,metalness:.3,roughness:.4})),.15,.17,.205).rotation.y=.25;}
add(cBody,Cap(.06,.06,M.skinC),0,1.62,0);
const cHead=add(cBody,new THREE.Group(),0,1.82,0.01);
add(cHead,S(.2,M.skinC,48,36),0,0,0,[.95,1.08,1]);
for(const x of [-.19,.19])add(cHead,S(.045,M.skinC),x,-.01,-.01,[.55,1,.8]);
add(cHead,S(.04,M.skinC),0,-.02,.2,[.9,1,1]);
const hairG=new THREE.SphereGeometry(.212,40,24,0,Math.PI*2,0,Math.PI*.42);fluff(hairG,.008,40);
const hair=add(cHead,new THREE.Mesh(hairG,M.hair),0,.02,-.015,[1,1.05,1.04]);hair.rotation.x=-.25;
const cEyes=[Eye(cHead,-.07,.04,.155,.042,M.skinC,M.iris),Eye(cHead,.07,.04,.155,.042,M.skinC,M.iris)];
const cBrows=[];for(const x of [-.075,.075]){const b=add(cHead,Cap(.012,.055,M.brow),x,.11,.175);b.rotation.z=Math.PI/2+(x<0?-.12:.12);cBrows.push(b);}
const cMouth=add(cHead,new THREE.Group(),0,-.09,.175);
add(cMouth,S(.045,M.mouth,24,16),0,0,0,[1,1,.45]);add(cMouth,S(.022,M.tongue),0,-.02,.008,[1.3,.6,.5]);
const cSmile=add(cHead,new THREE.Mesh(new THREE.TorusGeometry(.045,.008,8,24,Math.PI),M.mouth),0,-.075,.18);cSmile.rotation.z=Math.PI;
const CP={};
const cHandFn=key=>h=>{add(h,S(.055,M.skinC),0,0,0,[1,1.15,.6]);const f=add(h,new THREE.Group(),0,-.04,0);
 const fing=[];for(let i=0;i<4;i++){const fg=add(f,new THREE.Group(),-.033+i*.022,0,0);add(fg,Cap(.012,.05,M.skinC),0,-.03);fing.push(fg);}
 const th=add(h,Cap(.013,.04,M.skinC),.05,-.01,.02);th.rotation.z=.8;CP[key]={fing,h};};
const cArmA=Arm(cBody,1,.36,1.53,0,.28,.26,.075,M.navy,M.white,cHandFn('A'));
const cArmB=Arm(cBody,-1,-.36,1.53,0,.28,.26,.075,M.navy,M.white,cHandFn('B'));
// credit card in clerk A hand
{const cv=document.createElement('canvas');cv.width=320;cv.height=200;const c=cv.getContext('2d');const g=c.createLinearGradient(0,0,320,200);g.addColorStop(0,'#2a6fc0');g.addColorStop(1,'#0b2f5a');c.fillStyle=g;c.fillRect(0,0,320,200);c.fillStyle='#e8c46a';c.fillRect(30,60,50,38);c.fillStyle='rgba(255,255,255,.75)';c.fillRect(30,140,200,14);
 const tx=new THREE.CanvasTexture(cv);tx.colorSpace=THREE.SRGBColorSpace;CP.card=add(CP.A.h,new THREE.Mesh(new THREE.BoxGeometry(.16,.1,.004),[M.navy,M.navy,M.navy,M.navy,new THREE.MeshPhysicalMaterial({map:tx,roughness:.2,clearcoat:1}),M.navy]),0,-.09,.03);}
shadowAll(clerk);

// ---------- LOBBY ----------
const room=new THREE.Group();scene.add(room);
function canvasTex(w,h,draw,rep){const cv=document.createElement('canvas');cv.width=w;cv.height=h;draw(cv.getContext('2d'));const t=new THREE.CanvasTexture(cv);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;if(rep){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(...rep);}return t;}
const floorTex=canvasTex(1024,1024,c=>{for(let r=0;r<8;r++){let x=-((r*173)%400);while(x<1024){const w=300+((x*7+r*31)%250);const l=50+((x+r*13)%22);c.fillStyle=`hsl(26,45%,${l*0.5}%)`;c.fillRect(x,r*128,w,128);
  for(let k=0;k<18;k++){c.strokeStyle=`rgba(40,20,8,${.06+(k%3)*.03})`;c.beginPath();const yy=r*128+7*k;c.moveTo(x,yy);c.bezierCurveTo(x+w*.3,yy+4,x+w*.6,yy-4,x+w,yy+2);c.stroke();}
  c.fillStyle='rgba(20,10,4,.6)';c.fillRect(x,r*128,3,128);x+=w;}c.fillStyle='rgba(20,10,4,.7)';c.fillRect(0,r*128,1024,3);}},[3,3]);
const floor=add(room,new THREE.Mesh(new THREE.PlaneGeometry(14,10),new THREE.MeshPhysicalMaterial({map:floorTex,roughness:.45,clearcoat:.4,clearcoatRoughness:.3})),0,0,1);floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;
const wallTex=canvasTex(512,512,c=>{c.fillStyle='#d6bf9a';c.fillRect(0,0,512,512);for(let i=0;i<4000;i++){c.fillStyle=`rgba(${120+rnd()*60},${90+rnd()*40},60,${rnd()*.05})`;c.fillRect(rnd()*512,rnd()*512,2,2);}},[4,2]);
const wallM=new THREE.MeshStandardMaterial({map:wallTex,roughness:.92});
const wall=add(room,new THREE.Mesh(new THREE.PlaneGeometry(14,6),wallM),0,3,-1.9);wall.receiveShadow=true;
const sideWall=add(room,new THREE.Mesh(new THREE.PlaneGeometry(10,6),wallM),-3.2,3,2);sideWall.rotation.y=Math.PI/2;sideWall.receiveShadow=true;
const woodM=new THREE.MeshPhysicalMaterial({color:'#6e4529',roughness:.45,clearcoat:.5,clearcoatRoughness:.35});
const trimM=new THREE.MeshStandardMaterial({color:'#f6efe3',roughness:.6});
add(room,new THREE.Mesh(new THREE.BoxGeometry(14,1.0,.05),woodM),0,.5,-1.87).receiveShadow=true;
add(room,new THREE.Mesh(new THREE.BoxGeometry(14,.06,.09),trimM),0,1.02,-1.85);
add(room,new THREE.Mesh(new THREE.BoxGeometry(14,.14,.12),trimM),0,3.35,-1.84);
for(let x=-6.5;x<7;x+=.9){add(room,new THREE.Mesh(new THREE.BoxGeometry(.62,.62,.02),new THREE.MeshPhysicalMaterial({color:'#7b4f30',roughness:.5,clearcoat:.4})),x,.5,-1.84);}
// window with night scene
const nightTex=canvasTex(1024,1024,c=>{const g=c.createLinearGradient(0,0,0,1024);g.addColorStop(0,'#081631');g.addColorStop(.7,'#1f3f72');g.addColorStop(1,'#35588e');c.fillStyle=g;c.fillRect(0,0,1024,1024);
 for(let i=0;i<180;i++){c.fillStyle=`rgba(255,255,255,${rnd()*.8})`;c.fillRect(rnd()*1024,rnd()*600,2,2);}
 const mg=c.createRadialGradient(760,220,0,760,220,180);mg.addColorStop(0,'rgba(255,250,220,1)');mg.addColorStop(.35,'rgba(255,245,210,1)');mg.addColorStop(.36,'rgba(255,240,200,.25)');mg.addColorStop(1,'rgba(255,240,200,0)');c.fillStyle=mg;c.fillRect(560,20,400,400);
 c.fillStyle='#0f1d33';c.beginPath();c.moveTo(0,700);for(let x=0;x<=1024;x+=64)c.lineTo(x,640+Math.sin(x*.02)*30-(x%128?40:90));c.lineTo(1024,1024);c.lineTo(0,1024);c.fill();
 c.fillStyle='#e6eef8';c.beginPath();c.moveTo(0,800);c.quadraticCurveTo(300,760,600,790);c.quadraticCurveTo(850,810,1024,780);c.lineTo(1024,1024);c.lineTo(0,1024);c.fill();
 // parked sleigh + reindeer, lit by the hotel lights
 const sx=330,sy=800;c.fillStyle='#b0161f';c.beginPath();c.moveTo(sx+180,sy-110);c.lineTo(sx+420,sy-110);c.quadraticCurveTo(sx+470,sy-110,sx+480,sy-200);c.lineTo(sx+520,sy-200);c.quadraticCurveTo(sx+520,sy-40,sx+420,sy-30);c.lineTo(sx+200,sy-30);c.fill();
 c.strokeStyle='#e9bf4f';c.lineWidth=10;c.beginPath();c.moveTo(sx+150,sy+10);c.lineTo(sx+470,sy+10);c.quadraticCurveTo(sx+530,sy+10,sx+540,sy-30);c.stroke();
 c.fillStyle='#2f7a4a';c.fillRect(sx+230,sy-180,90,75);c.fillStyle='#e9bf4f';c.fillRect(sx+268,sy-180,14,75);c.fillStyle='#8a2b8a';c.fillRect(sx+330,sy-160,60,55);
 const deer=(x,y,s)=>{c.save();c.translate(x,y);c.scale(s,s);c.fillStyle='#7a4e2c';c.beginPath();c.ellipse(0,-60,70,32,0,0,7);c.fill();
  for(const lx of [-50,-30,35,55]){c.fillRect(lx,-40,10,60);}c.beginPath();c.moveTo(50,-80);c.lineTo(85,-140);c.lineTo(105,-130);c.lineTo(80,-70);c.fill();
  c.beginPath();c.ellipse(105,-140,28,18,.3,0,7);c.fill();c.strokeStyle='#5a3416';c.lineWidth=6;c.beginPath();c.moveTo(95,-155);c.lineTo(85,-200);c.moveTo(88,-185);c.lineTo(65,-200);c.moveTo(110,-155);c.lineTo(125,-200);c.moveTo(120,-185);c.lineTo(145,-195);c.stroke();c.restore();};
 deer(110,sy,1);deer(250,sy-10,.95);c.strokeStyle='#3a2414';c.lineWidth=4;c.beginPath();c.moveTo(200,sy-80);c.lineTo(sx+190,sy-70);c.stroke();});
const win=add(room,new THREE.Group(),-1.55,1.95,-1.86);
add(win,new THREE.Mesh(new THREE.PlaneGeometry(1.5,1.3),new THREE.MeshBasicMaterial({map:nightTex})),0,0,-.02);
const winFrame=new THREE.MeshPhysicalMaterial({color:'#f7f2ea',roughness:.4,clearcoat:.3});
for(const [w,h,x,y] of [[1.64,.08,0,.69],[1.64,.08,0,-.69],[.08,1.46,-.78,0],[.08,1.46,.78,0],[1.5,.04,0,0],[.04,1.3,0,0]])add(win,new THREE.Mesh(new THREE.BoxGeometry(w,h,.08),winFrame),x,y,.02);
add(win,new THREE.Mesh(new THREE.BoxGeometry(1.8,.06,.2),winFrame),0,-.75,.06);
const snowGeo=new THREE.BufferGeometry(),SN=260,snowP=new Float32Array(SN*3),snowS=[];for(let i=0;i<SN;i++){snowS.push([rnd()*1.5-.75,rnd()*1.3,rnd()*.4+.4,rnd()*6]);}
snowGeo.setAttribute('position',new THREE.BufferAttribute(snowP,3));
const snowTex=canvasTex(32,32,c=>{const g=c.createRadialGradient(16,16,0,16,16,16);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=g;c.fillRect(0,0,32,32);});
add(win,new THREE.Points(snowGeo,new THREE.PointsMaterial({size:.025,map:snowTex,transparent:true,depthWrite:false})),0,-.65,-.015);
// logo plaque
const logoTex=new THREE.TextureLoader().load('photos/logo.png');logoTex.colorSpace=THREE.SRGBColorSpace;logoTex.anisotropy=8;
const plaque=add(room,new THREE.Group(),.95,2.45,-1.84);
add(plaque,new THREE.Mesh(new THREE.BoxGeometry(1.35,.56,.05),new THREE.MeshPhysicalMaterial({color:'#ffffff',roughness:.3,clearcoat:.6})),0,0,0).castShadow=true;
add(plaque,new THREE.Mesh(new THREE.PlaneGeometry(1.2,.48),new THREE.MeshStandardMaterial({map:logoTex,transparent:true,roughness:.4})),0,0,.03);
const spot=new THREE.SpotLight('#ffe1b0',2.5,4,.5,.6,1.5);spot.position.set(.95,3.3,-1.3);spot.target.position.set(.95,2.3,-1.85);room.add(spot,spot.target);
// garland with bulbs
const garPts=[];for(let i=0;i<=60;i++){const x=-3.2+i*0.11;garPts.push(new THREE.Vector3(x,3.18-Math.abs(Math.sin((x+3.2)*1.6))*.16,-1.78));}
const garCurve=new THREE.CatmullRomCurve3(garPts);
add(room,new THREE.Mesh(fluff(new THREE.TubeGeometry(garCurve,240,.07,10,false),.03,25),new THREE.MeshStandardMaterial({color:'#2b6a3e',roughness:.9})));
const bulbs=[];const bc=['#ff4d4d','#ffd34d','#56c8ff','#6dff8f'];
const bulbGeo=new THREE.SphereGeometry(.028,12,10);
for(let i=0;i<34;i++){const p=garCurve.getPointAt(i/33);const m=new THREE.MeshStandardMaterial({color:bc[i%4],emissive:bc[i%4],emissiveIntensity:3});bulbs.push(add(room,new THREE.Mesh(bulbGeo,m),p.x,p.y-.07,p.z+.06));}
// christmas tree
const tree=add(room,new THREE.Group(),2.35,0,-1.25);
add(tree,new THREE.Mesh(new THREE.CylinderGeometry(.07,.09,.35,12),woodM),0,.17);
add(tree,new THREE.Mesh(new THREE.CylinderGeometry(.28,.22,.3,24),new THREE.MeshPhysicalMaterial({color:'#b8202a',roughness:.4,clearcoat:.6})),0,.15);
const tg=new THREE.MeshStandardMaterial({color:'#1d5a33',roughness:.85});
for(let i=0;i<5;i++){const r=.75-i*.13,h=.62-i*.04,y=.45+i*.36;const g=fluff(new THREE.ConeGeometry(r,h,40,8),.035,9);add(tree,new THREE.Mesh(g,tg),0,y+h/2);}
add(tree,new THREE.Mesh(new THREE.OctahedronGeometry(.1,0),new THREE.MeshStandardMaterial({color:'#ffd34d',emissive:'#ffc020',emissiveIntensity:3})),0,2.55).scale.set(1,1.3,.4);
for(let i=0;i<46;i++){const y=.55+rnd()*1.85,rr=(.78-(y-.45)*.32)*(.92),a=rnd()*Math.PI*2;if(Math.sin(a)<-.3)continue;const m=new THREE.MeshStandardMaterial({color:bc[i%4],emissive:bc[i%4],emissiveIntensity:2.5});bulbs.push(add(tree,new THREE.Mesh(bulbGeo,m),Math.cos(a)*rr,y,Math.sin(a)*rr));}
for(let i=0;i<14;i++){const y=.6+rnd()*1.6,rr=(.78-(y-.45)*.32)*.95,a=rnd()*Math.PI;add(tree,S(.05,new THREE.MeshPhysicalMaterial({color:['#c41b29','#e3b448','#2d6aa0'][i%3],metalness:.6,roughness:.2,clearcoat:1}),16,12),Math.cos(a)*rr,y,Math.sin(a)*rr);}
const treeLight=new THREE.PointLight('#ffb070',2.5,3.5,2);treeLight.position.set(2.1,1.4,-.7);room.add(treeLight);
shadowAll(tree);
// front desk
const desk=add(room,new THREE.Group(),.75,0,-.35);
const deskBody=add(desk,new THREE.Mesh(new THREE.BoxGeometry(2.3,1.05,.62),woodM),0,.525);
add(desk,new THREE.Mesh(new THREE.BoxGeometry(2.3,.1,.02),new THREE.MeshPhysicalMaterial({color:'#0e3560',roughness:.4,clearcoat:.6})),0,.72,.315);
add(desk,new THREE.Mesh(new THREE.BoxGeometry(2.3,.015,.025),M.gold),0,.78,.32);
for(let x=-.9;x<1;x+=.45)add(desk,new THREE.Mesh(new THREE.BoxGeometry(.36,.48,.02),new THREE.MeshPhysicalMaterial({color:'#7d5032',roughness:.45,clearcoat:.5})),x,.36,.315);
add(desk,new THREE.Mesh(new THREE.BoxGeometry(2.42,.06,.78),new THREE.MeshPhysicalMaterial({color:'#f2ece2',roughness:.15,clearcoat:1,clearcoatRoughness:.08})),0,1.08,0);
const bell=add(desk,new THREE.Group(),.85,1.11,.15);add(bell,new THREE.Mesh(new THREE.CylinderGeometry(.06,.06,.015,24),M.black));add(bell,new THREE.Mesh(new THREE.SphereGeometry(.055,24,12,0,Math.PI*2,0,Math.PI/2),M.gold),0,.008);add(bell,S(.012,M.gold),0,.07);
const mon=add(desk,new THREE.Group(),.55,1.11,-.18);add(mon,new THREE.Mesh(new THREE.BoxGeometry(.5,.32,.03),M.black),0,.3).rotation.y=-.5;add(mon,new THREE.Mesh(new THREE.CylinderGeometry(.02,.05,.14,12),M.black),0,.07);
const lamp=add(desk,new THREE.Group(),-.95,1.11,-.1);add(lamp,new THREE.Mesh(new THREE.CylinderGeometry(.015,.06,.42,16),M.gold),0,.21);
add(lamp,new THREE.Mesh(new THREE.CylinderGeometry(.1,.16,.18,24,1,true),new THREE.MeshStandardMaterial({color:'#fff3dc',emissive:'#ffd59a',emissiveIntensity:1.2,side:THREE.DoubleSide})),0,.5);
const lampL=new THREE.PointLight('#ffcf8a',1.6,3,2);lampL.position.set(-.2,1.6,-.4);room.add(lampL);
shadowAll(desk);deskBody.castShadow=true;
// lights
scene.add(new THREE.HemisphereLight('#ffe7c8','#3a2516',.45));
const key=new THREE.DirectionalLight('#ffe2bd',1.7);key.position.set(2.5,4.5,4);key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.camera.left=-4;key.shadow.camera.right=4;key.shadow.camera.top=4;key.shadow.camera.bottom=-2;key.shadow.radius=6;key.shadow.bias=-.0004;key.shadow.normalBias=.02;scene.add(key);
const rim=new THREE.DirectionalLight('#9fc4ff',1.3);rim.position.set(-3,3,-2);scene.add(rim);
const fill=new THREE.PointLight('#ffd7a8',1.2,8,2);fill.position.set(-1.5,2,3);scene.add(fill);

// placement
santa.position.set(-.5,0,.5);santa.rotation.y=.55;
clerk.position.set(.8,0,-.95);clerk.rotation.y=-.42;

// ---------- post ----------
const composer=new EffectComposer(renderer);composer.setPixelRatio(DPR);composer.setSize(W,H);
composer.addPass(new RenderPass(scene,camera));
const bokeh=new BokehPass(scene,camera,{focus:3,aperture:.0016,maxblur:.006});if(!FAST)composer.addPass(bokeh);
const bloom=new UnrealBloomPass(new THREE.Vector2(W/2,H/2),.35,.4,.92);composer.addPass(bloom);
composer.addPass(new OutputPass());

// ---------- animation ----------
const L=TL.lines;
const SANTA_HEAD=()=>sHead.getWorldPosition(new THREE.Vector3()),CLERK_HEAD=()=>cHead.getWorldPosition(new THREE.Vector3());
function lineAt(T){for(const l of L)if(T>=l.a&&T<l.a+l.d)return l;return null;}
function actW(T,n){let w=0;for(const l of L)if(l.act===n)w=Math.max(w,ease((T-l.a+0.05)/0.4)*ease((l.a+l.d+0.1-T)/0.4));return w;}
function talk(T,who){for(const l of L)if(l.who===who){const [a,b]=speakWin(l);if(T>=a&&T<b)return 0.25+0.75*Math.abs(Math.sin(T*16.7+a))*(0.6+0.4*Math.sin(T*5.3));}return 0;}
const blink=(T,s)=>{const x=(T+s)%3.7;return x<0.14?Math.sin(x/0.14*Math.PI):0;};
function blend(base,list){const r=base.slice();for(const [w,p] of list)for(let i=0;i<r.length;i++)r[i]+=w*(p[i]-base[i]);return r;}
const v3=(x,y,z)=>new THREE.Vector3(x,y,z);
function shotCam(name,T,p){
 const sh=SANTA_HEAD(),ch=CLERK_HEAD();
 switch(name){
  case 'wide':return {pos:v3(.2+Math.sin(T*.3)*.05,1.55,5.6-p*.25),tgt:v3(.2,1.3,-.2),fov:42};
  case 'intro':return {pos:v3(lerp(-.6,.2,ease(p)),lerp(2.1,1.55,ease(p)),lerp(6.4,5.6,ease(p))),tgt:v3(lerp(-.4,.2,ease(p)),1.3,-.2),fov:42};
  case 'santa':return {pos:v3(.95+p*.05,1.62,3.35-p*.18),tgt:v3(sh.x+.18,sh.y-.32,sh.z),fov:40};
  case 'clerk':return {pos:v3(-.55-p*.05,1.72,1.85-p*.12),tgt:v3(ch.x,ch.y-.2,ch.z),fov:38};
  case 'window':return {pos:v3(-2.0,1.95,1.5),tgt:v3(-1.5,1.85,-1.86),fov:38};
 }}
const tmpA=new THREE.Vector3(),tmpB=new THREE.Vector3();
function render(T){
 // ----- Santa walk -----
 const wk=cl((T-0.15)/3.2),walking=wk>0&&wk<1,ph=T*7.2;
 const wx=lerp(-3.4,-.5,ease(wk)),wz=lerp(1.4,.5,ease(wk));
 santa.position.set(wx,walking?Math.abs(Math.sin(ph))*.04:0,wz);
 santa.rotation.y=walking?lerp(1.25,.55,ease((wk-.6)/.4)):.55;
 legs[0].rotation.x=walking?Math.sin(ph)*.55:0;legs[1].rotation.x=walking?-Math.sin(ph)*.55:0;
 const breath=Math.sin(T*2.1)*.012;torso.scale.set(1+breath*.5,1+breath,1+breath*.5);
 const tired=actW(T,'tired'),scroll=actW(T,'scroll'),cane=actW(T,'cane'),thumbBack=actW(T,'thumbBack'),hopeful=actW(T,'hopeful'),thumbs=actW(T,'thumbs');
 const reach=ease((T-33.7)/.45)*(1-ease((T-34.4)/.45)),keyUp=ease((T-34.4)/.6);
 const sw=walking?Math.sin(ph)*.45:0;
 // [rz, rx, bend, twist]
 const A=blend([.14,sw*.8+Math.sin(T*1.3)*.03,-.25,0],[[scroll,[-.25,-1.25,-.55,0]],[hopeful,[-.55,-1.25,-1.3,0]],[cane,[-.15,-1.45,-1.25,0]],[thumbs,[-.1,-1.2,-1.35,0]],[thumbBack,[.35,-2.4,-1.9,0]],[reach,[-.25,-1.35,-.15,0]],[keyUp,[.25,-2.85,-.35,0]]]);
 const B=blend([-.14,-sw*.8+Math.sin(T*1.2)*.03,-.25,0],[[scroll,[.2,-1.3,-.45,0]],[hopeful,[.55,-1.25,-1.3,0]],[thumbBack,[-.2,-.1,-.3,0]]]);
 sArmA.set(...A);sArmB.set(...B);
 SP.cane.visible=cane>.02;SP.cane.scale.setScalar(Math.max(.01,cane));
 SP.scroll.visible=scroll>.02;SP.scroll.scale.setScalar(Math.max(.01,scroll));SP.paper.scale.y=.05+ease((T-10.3)/1.2)*1.45;SP.paper.rotation.x=.25+Math.sin(T*3)*.05;
 SP.Athumb.rotation.z=-.6+(thumbs+thumbBack)*.6;SP.Athumb.position.y=.02+(thumbs+thumbBack)*.07;SP.Bthumb.rotation.z=-.6+thumbBack*.6;SP.Bthumb.position.y=.02+thumbBack*.07;
 const shock=0;
 sHead.rotation.set(tired*.18+hopeful*.08-keyUp*.15,Math.sin(T*.7)*.06+(walking?0:.12)-thumbBack*.4,Math.sin(T*1.1)*.03+hopeful*.12);
 pom.position.y=.29+(walking?Math.abs(Math.sin(ph))*.02:0);pom.position.x=.34+Math.sin(T*2.7)*.01;
 const sOpen=talk(T,'santa');sMouth.scale.set(1,.15+sOpen*.95,1);
 const sl=blink(T,.5),open=1-sl-tired*.35+hopeful*.1;
 for(const e of sEyes)e.set(Math.max(.05,Math.min(1,open)),walking?0:.18,thumbBack*.2-keyUp*.2-scroll*.15);
 for(const [i,b] of sBrows.entries())b.position.y=.15+hopeful*.03+thumbs*.02-tired*.01;
 // ----- Clerk -----
 const welcome=actW(T,'welcome'),deadpan=actW(T,'deadpan'),card=actW(T,'card');
 const ckey=ease((T-33.0)/.5)*(1-ease((T-33.9)/.4));
 const ca=blend([.05,-.55,-1.15,0],[[welcome,[.75,-.95,-.75,0]],[card,[.15,-1.25,-1.25,0]],[ckey,[-.3,-1.45,-.08,0]]]);
 const cb=blend([-.05,-.55,-1.15,0],[[deadpan,[.25,-.9,-1.4,0]]]);
 cArmA.set(...ca);cArmB.set(...cb);
 CP.card.visible=card>.05;
 CP.A.fing.forEach((f,i)=>f.rotation.x=lerp(-.25,0,welcome)+card*-1.3);
 CP.B.fing.forEach(f=>f.rotation.x=-.35);
 cHead.rotation.set(-deadpan*.08+Math.sin(T*.9)*.02,Math.sin(T*.6)*.05+.1+deadpan*.1,welcome*.1-deadpan*.06+Math.sin(T*1.3)*.02);
 cBody.position.y=Math.sin(T*2)*.004;
 const cOpen=talk(T,'clerk');cMouth.scale.set(1,.1+cOpen*.95,1);cMouth.visible=cOpen>0;cSmile.visible=!cMouth.visible;cSmile.scale.set(1,lerp(1,.15,deadpan),1);
 const cl2=blink(T,2.1);for(const e of cEyes)e.set(Math.max(.05,1-cl2-deadpan*.45),-.22,0);
 cBrows.forEach((b,i)=>{b.position.y=.11+welcome*.015-deadpan*.012;b.rotation.z=Math.PI/2+(i?.12:-.12)+(i?deadpan*.25:-deadpan*.05);});
 // ----- key card path -----
 if(T<32.95){keyCard.visible=false;}else{keyCard.visible=true;
  const ch=CP.A.h.getWorldPosition(tmpA),sh=sArmA.hand.getWorldPosition(tmpB);
  const k=ease((T-33.75)/.5);keyCard.position.lerpVectors(ch,sh,k);keyCard.position.y+=.06;keyCard.rotation.set(0,lerp(-.4,.55,k),0);}
 const glow=ease((T-34.6)/.8);keyGlow.intensity=glow*1.2;keyCard.children[0].material[4].emissiveIntensity=glow*.35;
 // ----- decor -----
 for(let i=0;i<SN;i++){const s=snowS[i];const y=((s[1]-T*s[2]*.25)%1.3+1.3)%1.3;snowP[i*3]=s[0]+Math.sin(T+s[3])*.03;snowP[i*3+1]=y;snowP[i*3+2]=0;}snowGeo.attributes.position.needsUpdate=true;
 bulbs.forEach((b,i)=>b.material.emissiveIntensity=1.2+1.8*(0.5+0.5*Math.sin(T*2.6+i*1.9)));
 // ----- camera -----
 let l=lineAt(T),cam,p;const FORCE=Q.get('cam');
 if(T<TL.intro[1]){cam=shotCam('intro',T,T/TL.intro[1]);}
 else if(l){p=(T-l.a)/l.d;if(l.shot==='pan'){const a=shotCam('clerk',T,p),b=shotCam('window',T,p),k=ease((p-.3)/.45);cam={pos:a.pos.lerp(b.pos,k),tgt:a.tgt.lerp(b.tgt,k),fov:lerp(a.fov,b.fov,k)};}else cam=shotCam(l.shot,T,p);}
 else {const pe=(T-TL.title[0])/8;cam={pos:v3(.1,1.5+pe*.3,4.6-pe*.6),tgt:v3(-.1,1.95,-.2),fov:44};}
 if(FORCE)cam=shotCam(FORCE,T,0);
 camera.position.copy(cam.pos);camera.position.x+=Math.sin(T*1.7)*.006;camera.position.y+=Math.cos(T*1.3)*.006;camera.fov=cam.fov;camera.updateProjectionMatrix();camera.lookAt(cam.tgt);
 const focusT=l?(l.shot==='clerk'?CLERK_HEAD():l.shot==='santa'?SANTA_HEAD():l.shot==='pan'?(ease(((T-l.a)/l.d-.3)/.45)>.5?v3(-1.55,1.9,-1.86):CLERK_HEAD()):v3(.2,1.5,0)):(T<TL.intro[1]?SANTA_HEAD():v3(-.3,1.7,.3));
 bokeh.uniforms.focus.value=camera.position.distanceTo(focusT);bokeh.uniforms.aperture.value=l&&(l.shot==='santa'||l.shot==='clerk')?.0035:.0012;
 composer.render();
 overlays(T,l);
}
// ---------- overlays ----------
const $=id=>document.getElementById(id);
function overlays(T,l){
 const ti=TL.title[0],li=TL.list[0],co=TL.closer[0];
 $('intro').style.opacity=T<TL.intro[1]?ease(T/0.6)*ease((TL.intro[1]-T)/0.4):0;
 if(l){const [a,b]=speakWin(l),n=Math.ceil(l.t.length*cl((T-a+0.12)/(b-a)));$('who').textContent=l.who==='santa'?'Santa':'Front desk';
  $('line').innerHTML=l.t.slice(0,n)+'<span style="opacity:0">'+l.t.slice(n)+'</span>';$('sub').style.opacity=ease((T-l.a)/0.15)*ease((l.a+l.d-T)/0.12);}
 else $('sub').style.opacity=0;
 $('subbg').style.opacity=T<ti?1:1-ease((T-ti)/0.5);
 $('dim').style.opacity=0.72*ease((T-ti-0.7)/0.6)+0.2*ease((T-li)/0.4);
 $('title').style.opacity=ease((T-ti-0.8)/0.5)*(1-ease((T-li+0.3)/0.3));$('title').style.transform=`scale(${1.06-0.06*ease((T-ti-0.8)/3)})`;
 $('list').style.opacity=ease((T-li)/0.4)*(1-ease((T-co+0.25)/0.25));
 $('closer').style.opacity=ease((T-co)/0.45);$('closer').style.transform=`translateY(${(1-ease((T-co)/0.5))*40}px)`;
 const fx=$('flare').getContext('2d');fx.clearRect(0,0,1080,1920);const f=T-(ti+0.8);
 if(f>-0.1&&f<1.5){const a=f<0?0:Math.exp(-f*2.2);const g=fx.createLinearGradient(0,0,1080,0);g.addColorStop(0,'rgba(255,190,110,0)');g.addColorStop(.5,`rgba(255,215,160,${.8*a})`);g.addColorStop(1,'rgba(255,190,110,0)');fx.fillStyle=g;fx.fillRect(0,1080,1080,10);fx.fillStyle=`rgba(255,210,150,${.12*a})`;fx.fillRect(0,1045,1080,80);}
 const gc=$('grain').getContext('2d'),gd=gc.createImageData(540,960),d=gd.data;let q=(Math.floor(T*30)*7919+13)>>>0;
 for(let i=0;i<d.length;i+=4){q=(q*1664525+1013904223)>>>0;const v=q>>>24;d[i]=d[i+1]=d[i+2]=v;d[i+3]=255;}gc.putImageData(gd,0,0);
}
window.render=render;window.DUR=TL.dur;
window.warm=async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})));await new Promise(r=>setTimeout(r,1500));render(0);window.READY=true;};
window.MODREADY=true;
