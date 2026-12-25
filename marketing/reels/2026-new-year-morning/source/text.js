// Usage: node text.js <out dir>   Saves every layer with an id in text.html as a transparent PNG.
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1300},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/text.html');await p.evaluate(()=>document.fonts.ready);
for(const i of await p.$$eval('body>[id]',e=>e.map(x=>x.id)))await p.locator('#'+i).screenshot({path:`${process.argv[2]}/${i}.png`,omitBackground:true});await b.close()})()
