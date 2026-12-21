// Films the transition frames of bagfilm.html: for 5 frames either side of every cut it saves the outgoing shot (o_) and
// the incoming shot (n_) separately; blend-x.py dissolves them. Usage: node film-bagfilm-x.js <sourceDir> [scale] [outDir]
const {chromium}=require('playwright');
const dir=process.argv[2], scale=+(process.argv[3]||2), out=process.argv[4]||'/tmp/bfx', H=5;
(async()=>{const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:scale});
await pg.goto('file://'+dir+'/bagfilm.html');await pg.evaluate('document.fonts.ready');
const cuts=await pg.evaluate('window.CUTS');
for(const [c,a,b] of cuts){const f0=Math.round(c*30);
 for(let i=f0-H;i<f0+H;i++){const n=String(i).padStart(5,'0');
  await pg.evaluate(([t,f])=>window.render(t,f),[i/30,a]);await pg.screenshot({path:`${out}/o_${n}.jpg`,type:'jpeg',quality:95});
  await pg.evaluate(([t,f])=>window.render(t,f),[i/30,b]);await pg.screenshot({path:`${out}/n_${n}.jpg`,type:'jpeg',quality:95});}}
await br.close();console.log('cuts',JSON.stringify(cuts.map(x=>x[0])));})();
