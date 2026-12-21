// Transition frames for opbag.html?part=N: 5 frames either side of every cut, outgoing (o_) and incoming (n_) shots separately; blend-x.py dissolves them.
// Usage: node film-opbag-x.js <sourceDir> <part> [scale] [outDir]
const {chromium}=require('playwright');
const dir=process.argv[2], part=process.argv[3], scale=+(process.argv[4]||2), out=process.argv[5]||'/tmp/obx'+part, H=5;
(async()=>{const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:scale});
await pg.goto('file://'+dir+'/opbag.html?part='+part);await pg.evaluate('document.fonts.ready');
const cuts=await pg.evaluate('window.CUTS');
for(const [c,a,b] of cuts){const f0=Math.round(c*30);
 for(let i=f0-H;i<f0+H;i++){const n=String(i).padStart(5,'0');
  await pg.evaluate(([t,f])=>window.render(t,f),[i/30,a]);await pg.screenshot({path:`${out}/o_${n}.jpg`,type:'jpeg',quality:95});
  await pg.evaluate(([t,f])=>window.render(t,f),[i/30,b]);await pg.screenshot({path:`${out}/n_${n}.jpg`,type:'jpeg',quality:95});}}
await br.close();console.log('cuts',part,JSON.stringify(cuts.map(x=>x[0])));})();
