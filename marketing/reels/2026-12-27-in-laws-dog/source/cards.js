const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:3600},deviceScaleFactor:2});await p.goto('file:///tmp/e/cards.html');await p.evaluate(()=>document.fonts.ready);
for(const id of [...Array(10).keys()].map(i=>'c'+i).concat('end')){const r=await p.locator('#'+id).boundingBox();await p.screenshot({path:`/tmp/e/img/${id}.png`,omitBackground:true,clip:{x:Math.max(0,r.x-50),y:r.y-30,width:Math.min(1080,r.width+100),height:r.height+90}});console.log(id,Math.round(r.width),Math.round(r.height))}
await b.close()})()
