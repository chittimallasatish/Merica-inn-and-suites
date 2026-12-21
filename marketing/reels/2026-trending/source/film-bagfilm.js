// Films bagfilm.html. Usage: node film-bagfilm.js <sourceDir> <firstFrame> <lastFrameExclusive> [scale] [outDir] [step]
const {chromium}=require('playwright');
const [dir,a,b]=[process.argv[2],+process.argv[3],+process.argv[4]];
const scale=+(process.argv[5]||2), out=process.argv[6]||'/tmp/bf', step=+(process.argv[7]||1);
(async()=>{const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:scale});
await pg.goto('file://'+dir+'/bagfilm.html');await pg.evaluate('document.fonts.ready');
for(let i=a;i<b;i+=step){await pg.evaluate(t=>window.render(t),i/30);await pg.screenshot({path:`${out}/f${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:93});}
await br.close();console.log('seg done',a,b);})();
