// Films opbag.html?part=N. Usage: node film-opbag.js <sourceDir> <part> <firstFrame> <lastFrameExclusive> [scale] [outDir] [step] | times: node film-opbag.js <dir> <part> t 1.2,5.5 [scale] [outDir]
const {chromium}=require('playwright');
const [dir,part,a,b]=[process.argv[2],process.argv[3],process.argv[4],process.argv[5]];
const scale=+(process.argv[6]||2), out=process.argv[7]||'/tmp/ob'+part, step=+(process.argv[8]||1);
(async()=>{const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:scale});
pg.on('pageerror',e=>console.log('PAGE ERROR',e.message));
await pg.goto('file://'+dir+'/opbag.html?part='+part);await pg.evaluate('document.fonts.ready');
if(a==='t'){for(const t of b.split(',')){await pg.evaluate(t=>window.render(t),+t);await pg.screenshot({path:`${out}/s${t}.jpg`,type:'jpeg',quality:85});}}
else for(let i=+a;i<+b;i+=step){await pg.evaluate(t=>window.render(t),i/30);await pg.screenshot({path:`${out}/f${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:93});}
await br.close();console.log('seg done',part,a,b);})();
