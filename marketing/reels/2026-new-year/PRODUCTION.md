# Slept Right Through It: production record

- **Logline:** friends hunt for a missing friend at midnight; the friend was asleep in a hotel room, and now they all want one.
- **Length:** 20 s, 2160x3840, 30 fps. No AI video, no Flow credits. Photos: king room (Pro set) and golden entrance.
- **Night room:** relit from the real king room photo in `source/plates.py`; the fireworks and sparks are drawn in the page.
- **Transitions:** the same 10-frame cross-dissolve at 8.4 s and 14.5 s. Old text is gone before it starts, new text starts after it ends. A fresh reviewer passed both in picture and on the sound levels.
- **Deliberate silence:** 7.2 to 8.0 s, after "HELLO???".
- **Sound:** about -14 LUFS, true peak -1.7 dB. Nobody has listened to it yet; Satish's listen is the test.
- **Paper retell test:** passed on the third script with no confusion that broke the story.
- **Critic, first cut:** hook 8, story 9, look 7, readability 8, brand 8, call to action 8. Fixed after that: brighter night room with grain, stronger midnight light, offer terms moved up beside the 10%.

## Rebuild (from `source/`)

    python3 plates.py <Merica-King-Room-Pro.png> <Merica-Golden-Entrance-8K.jpg>
    node film.js frames frames 0 1
    python3 music/score.py raw.wav && sh music/master.sh raw.wav mix.wav 1.7
    ffmpeg -framerate 30 -i frames/f%04d.jpg -i mix.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -t 20 out.mp4

`score.py` needs fluidsynth, scipy and the MuseScore General soundfont (`apt install fluidsynth musescore-general-soundfont`).
