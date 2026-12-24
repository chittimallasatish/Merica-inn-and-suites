# Midnight Light Show: production record

- **From:** the 30 s, 720x900 light show Satish shared on December 24, 2026. Kept his idea (real entrance photo, colored lights, fireworks); rebuilt everything else.
- **Logline:** what if the whole hotel counted down to 2027? Drones count 10 to 1 over the hotel, the lights go out for one beat, then midnight.
- **Length:** 29 s, 2160x3840, 30 fps, one continuous shot with no cuts. No AI video, no Flow credits.
- **Look:** the golden entrance photo is split into relightable plates; the sign keeps its real colors. It ends on the golden look of the real photo.
- **Sound:** 128 bpm, about -14 LUFS, true peak about -2.5 dB. Every light change, number and firework comes from the same clock (`source/timing.py`).
- **Fresh reviewer (stills and sound levels only):** story 8, look 8, brand 9; hook 7, readability 7, call to action 7. Fixed after that: windows light from the first second, blue flash at the blackout removed, town added to the card, bigger small print, one color per letter. Not scored again. Nobody has listened to it yet.

## Rebuild (from `source/`)

    python3 plates.py <Merica-Golden-Entrance-8K.jpg> work && node text.js work
    python3 show.py work frames <rubik-700.ttf> --part 0 1
    python3 music/score.py raw.wav && sh music/master.sh raw.wav mix.wav
    ffmpeg -framerate 30 -i frames/f%04d.jpg -i mix.wav -c:v libx264 -crf 19 -pix_fmt yuv420p -c:a aac -t 29 out.mp4

Needs numpy, scipy, opencv, pillow, mido, fluidsynth and the MuseScore General soundfont. Convert `fonts/rubik-latin-700-normal.woff2` to ttf with fonttools.
