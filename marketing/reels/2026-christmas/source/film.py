import sys, asyncio, subprocess
from playwright.async_api import async_playwright
html,out=sys.argv[1],sys.argv[2]; FPS=30
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1920})
    await pg.goto('file:///home/claude/xmas/'+html); await pg.evaluate("warm()")
    dur=await pg.evaluate("DUR"); n=int(dur*FPS)
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-framerate',str(FPS),'-i','-','-i',sys.argv[3] if len(sys.argv)>3 else 'anullsrc',
      '-map','0:v','-map','1:a','-shortest','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart',out+'.tmp.mp4'],stdin=subprocess.PIPE)
    for i in range(n):
      await pg.evaluate(f"render({i/FPS})")
      ff.stdin.write(await pg.screenshot(type='jpeg',quality=92))
    ff.stdin.close(); ff.wait(); await b.close()
    import os; os.replace(out+'.tmp.mp4', out)
asyncio.run(main())
