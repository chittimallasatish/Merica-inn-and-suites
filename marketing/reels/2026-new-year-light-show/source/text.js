// Usage: node text.js <out dir>
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1300},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/text.html');await p.evaluate(()=>document.fonts.ready);
for(const i of['hook','card'])await p.locator('#'+i).screenshot({path:`${process.argv[2]}/${i}.png`,omitBackground:true});await b.close()})()
