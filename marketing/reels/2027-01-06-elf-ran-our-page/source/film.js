const {chromium}=require('playwright'),{spawn}=require('child_process');const [f,k,N,D]=[process.argv[2],...process.argv.slice(3).map(Number)];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});await p.goto('file:///home/user/w/'+f+'.html');await p.evaluate('(async()=>{await Promise.all([document.fonts.load("800 40px M"),document.fonts.load("500 40px R"),document.fonts.load("700 40px R"),...[...document.images].filter(i=>i.src).map(i=>i.decode())])})()');
const n=Math.round(D*30),a=Math.floor(n*k/N),z=Math.floor(n*(k+1)/N);
const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-threads','2',`/home/user/w/${f}_p${k}.mp4`],{stdio:['pipe','inherit','inherit']});
for(let i=a;i<z;i++){await p.evaluate(`(async()=>{await render(${i/30})})()`);const s=await p.screenshot({type:'jpeg',quality:94});if(!ff.stdin.write(s))await new Promise(r=>ff.stdin.once('drain',r))}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log(f,'part',k,z-a)})()
