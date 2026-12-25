const {chromium}=require('playwright'),{spawn}=require('child_process');const [k,N,D]=process.argv.slice(2).map(Number);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});await p.goto('file:///tmp/elf/w/reel.html');await p.evaluate('ready.then(()=>1)');
const n=Math.round(D*30),a=Math.floor(n*k/N),z=Math.floor(n*(k+1)/N);
const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-threads','2',`/tmp/elf/part${k}.mp4`],{stdio:['pipe','inherit','inherit']});
for(let i=a;i<z;i++){await p.evaluate(`render(${i/30})`);const f=await p.screenshot({type:'jpeg',quality:94});if(!ff.stdin.write(f))await new Promise(r=>ff.stdin.once('drain',r))}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('part',k,z-a)})()
