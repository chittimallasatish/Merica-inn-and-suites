# Merica Inn & Suites — marketing content

Wills Point, TX · mericainnandsuites.com · (903) 873-7500

| Folder | What's in it |
|---|---|
| `marketing/blog/` | Blog posts for mericainnandsuites.com/blog (Markdown) |
| `marketing/reels/2026-christmas/` | Finished Christmas reels (1080×1920 MP4, with sound) |
| `marketing/reels/2026-christmas/source/` | Reel source: each reel is an HTML page rendered frame by frame (`film.py`), plus sound-effect scripts |
| `marketing/reels/` | Other reels (New Year) |
| `marketing/music/` | Public-domain carol arrangements (`carol.py` builds them) and rendered tracks |
| `marketing/posts/` | Picture posts and the enhanced night photo |

## Rendering a reel

```
cd marketing/reels/2026-christmas/source
python3 film.py sleigh.html out.mp4 audio.wav
```
Needs Python, Playwright (Chromium) and ffmpeg. Music: `python3 ../../../music/carol.py jingle 15 jingle15.wav` (needs mido, fluidsynth and FluidR3_GM.sf2).

No guest data, rates sheets or passwords belong in this repository. It is public.
