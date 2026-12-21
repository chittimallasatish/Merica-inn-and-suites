const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:0.5});
for(const id of process.argv.slice(2)){await pg.goto('file://'+__dirname+'/reel.html#'+id);await pg.reload();await pg.evaluate('warm()');
 const n=await pg.evaluate('document.querySelectorAll(".sc").length');
 for(let k=0;k<n;k++){const t=await pg.evaluate(`(()=>{const e=document.getElementById('s${k}');return 0})()`);}
 const times=await pg.evaluate(`[...document.querySelectorAll('.sc')].map((e,k)=>k)`);
 const starts=await pg.evaluate(`(()=>{let a=0,o=[];for(const s of REELS[location.hash.slice(1)].scenes){o.push(a+s.d-0.5);a+=s.d}return o})()`);
 for(let k=0;k<starts.length;k++){await pg.evaluate(`render(${starts[k]})`);await pg.screenshot({path:`/tmp/st/${id}-${k}.png`});}}
await b.close();})();
