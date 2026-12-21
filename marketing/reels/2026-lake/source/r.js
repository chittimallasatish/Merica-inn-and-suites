const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});
for(let i=1;i<=6;i++){await p.goto('file:///tmp/lake/s.html#'+i);await p.reload();await p.waitForTimeout(700);await p.screenshot({path:`/tmp/lake/f/${i}.png`});}await b.close()})()
