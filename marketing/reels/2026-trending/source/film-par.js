const {chromium}=require('playwright');const fs=require('fs');
const [dir,a,b]=[process.argv[2],+process.argv[3],+process.argv[4]];
(async()=>{const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});
await pg.goto('file://'+dir+'/reel.html#roomkey');await pg.evaluate('warm()');
for(let i=a;i<b;i++){await pg.evaluate(`render(${i/30})`);await pg.screenshot({path:`/tmp/frames/f${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:93});}
await br.close();console.log('seg done',a,b);})();
