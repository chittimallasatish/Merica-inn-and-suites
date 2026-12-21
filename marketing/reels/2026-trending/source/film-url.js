// Films any reel page by URL query. Usage: node film-url.js <sourceDir> <page?query> <firstFrame> <lastFrameExclusive> [scale] [outDir]
const {chromium}=require('playwright');
const [dir,page,a,b]=[process.argv[2],process.argv[3],+process.argv[4],+process.argv[5]];
const scale=+(process.argv[6]||2), out=process.argv[7]||'/tmp/fu';
(async()=>{const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:scale});
pg.on('pageerror',e=>console.log('PAGE ERROR',e.message));
await pg.goto('file://'+dir+'/'+page);await pg.evaluate('document.fonts.ready');
for(let i=a;i<b;i++){await pg.evaluate(t=>window.render(t),i/30);await pg.screenshot({path:`${out}/f${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:93});}
await br.close();console.log('seg done',page,a,b);})();
