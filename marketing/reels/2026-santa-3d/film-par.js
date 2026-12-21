const {chromium}=require('playwright');
const [out,a,b,step,q]=[process.argv[2],+process.argv[3],+process.argv[4],+(process.argv[5]||1),process.argv[6]||'dpr=2'];
(async()=>{const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const pg=await br.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});
await pg.goto('http://localhost:8765/index.html?'+q);await pg.waitForFunction('window.MODREADY',null,{timeout:60000});await pg.evaluate('warm()');
for(let i=a;i<b;i+=step){await pg.evaluate(`render(${i/30})`);await pg.screenshot({path:`${out}/f${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:93,scale:'device'});}
await br.close();console.log('seg done',a,b);})();
