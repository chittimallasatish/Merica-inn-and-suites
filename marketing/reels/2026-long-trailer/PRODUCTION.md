# Production notes
Ask: Satish shared "How to Make Crazy Video Editing With Opus 5.6" (Kaye Creatives) and said yes to a test of that style on one hotel reel.
Taken from the video's transcript: fast start and soft landing, slight blur on fast moves, slow camera push with depth, every word lands on its sound, no empty backgrounds, one set of fonts and colours, smooth joins. Not used: Higgsfield (paid), her downloadable skill, her footage or designs.
Story: long day, very long trailer. Some hotels: compact only, nope. Nine laps, a tumbleweed overtakes. Our place: the whole rig fits, parking is free, go to bed. The tumbleweed gets its own space.
Picture: a 3D parking lot built in code (three.js), all words painted on the asphalt. Real photos: golden entrance, king room. The lot is an illustration, not the hotel's real lot. No AI video.
Joins: one pattern, the same upward glide with motion blur, at 5, 9, 13, 19, 21, 23.5 s.
Sound: our own score (score.py) and made effects (mix.py), -14 LUFS, peak -1.7 dB. The reverse beeps are in key and on the beat.
Checks: a fresh reader tested the script, a fresh critic tested the preview. Fixed: clear of the "Some hotels" words, parked cars inside the laps, bigger and longer free parking line.
Rebuild: in source/, npm i three, put the Merica fonts and photos in img/, serve on port 8123, run.sh 2 0 840, score.py, mix.py.
