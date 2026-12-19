const {chromium}=require('playwright');const {spawn}=require('child_process');
const [id,out,audio]=process.argv.slice(2);
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});
await pg.goto('file://'+__dirname+'/reel.html#'+id);await pg.evaluate('warm()');
const dur=await pg.evaluate('DUR'),FPS=30,n=Math.round(dur*FPS);
await pg.evaluate('render(COVER)');await pg.screenshot({path:out.replace(/\.mp4$/,'-cover.jpg'),type:'jpeg',quality:92});
const aud=audio?['-i',audio]:['-f','lavfi','-t',''+dur,'-i','anullsrc=r=44100:cl=stereo'];
const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',''+FPS,'-i','-',...aud,'-map','0:v','-map','1:a','-shortest','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-profile:v','high','-level','5.1','-c:a','aac','-b:a','160k','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<n;i++){await pg.evaluate(`render(${i/FPS})`);const buf=await pg.screenshot({type:'jpeg',quality:93});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('done',id,dur);})();
