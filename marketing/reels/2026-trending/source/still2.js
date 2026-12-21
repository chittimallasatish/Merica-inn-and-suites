const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:0.5});
await pg.goto('file://'+__dirname+'/fm2.html');await pg.evaluate('warm()');
const S=await pg.evaluate('S.map(s=>s[2]-0.3)');
for(let k=0;k<S.length;k++){await pg.evaluate(`render(${S[k]})`);await pg.screenshot({path:`/tmp/st/fm2-${k}.png`});}
await b.close();})();
