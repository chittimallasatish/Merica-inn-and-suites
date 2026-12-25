# Production notes: My 2027 resolutions (26 s, 2160x3840, 30 fps)

Logline: a guest lists four resolutions, breaks three on day 1 in the most comfortable way, and keeps the one that was easy: booking direct.

| Time | Photo | Notepad |
|---|---|---|
| 0 | Lobby | My 2027 resolutions. How day 1 went: |
| 2 | Two queen room | Wake up at 5 AM, struck out. Woke up at 8:40. |
| 6 | Breakfast room | Cook more at home, struck out. Cooked nothing. Ate a hot breakfast. |
| 10 | Two queen room | Exercise more, struck out. Walked bed to bed. Twice. |
| 14 | Front desk | Save money, ticked. Booked direct. Saved 10%. |
| 18 | Lobby | Recap of all four. 1 out of 4. I'll take it. |
| 21 | Golden entrance | Keep the easy one. Call, book, save 10%. |

- Picture: only the hotel's own photos (2026-pro set and the golden entrance). The notepad is drawn. No AI video.
- Music: original tune written for this reel (source/music/score.py), instruments from the MuseScore General soundfont, pen and page sounds made from noise. No outside recording.
- Transition: the same page flip and 10-frame photo dissolve on all six cuts.
- Paper retell test passed; "Free hot breakfast here" was changed because it read like an ad.
- Critic, before the fix round: hook 7, story 9, look 7, readability 8, brand 8, call to action 8. Fixed after: hook cut from 3 s to 2 s and the red line starts at once, recap made larger, sky banding smoothed. Not scored again.
- Transitions supervisor: all cuts OK in picture and sound level.
- Sound: -13.8 LUFS, peak -3.2 dBFS. Checked by levels only.

Build: `node source/text.js <layers>`, `python3 source/film.py <layers> <photos> <entrance 8K jpg> <frames> --part i n`, `python3 source/music/score.py a.wav`, `sh source/music/master.sh a.wav m.wav`, then ffmpeg. The photos are Merica-<room>-Pro.png in the project files.
