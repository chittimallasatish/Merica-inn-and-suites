const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
await pg.goto('file://'+process.cwd()+'/roomsday.html');await pg.evaluate('warm()');
const dur=await pg.evaluate('DUR'),FPS=30,n=Math.round(dur*FPS);
const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',''+FPS,'-i','-','-i','sfx.wav','-map','0:v','-map','1:a','-shortest','-c:v','libx264','-crf','23','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',process.argv[2]],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<n;i++){await pg.evaluate(`render(${i/FPS})`);const buf=await pg.screenshot({type:'jpeg',quality:92});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();})();
