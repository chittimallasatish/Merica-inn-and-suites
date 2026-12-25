# Production notes: Good morning, 2027 (24 s, 2160x3840, 30 fps)

Logline: the hotel celebrates at midnight, is asleep by 12:20, and one guest makes breakfast two minutes before it closes.

| Time | Picture | Clock and words |
|---|---|---|
| 0 | Entrance at night, windows lit, confetti | 12:01 AM. Happy New Year! |
| 3 | Windows go dark one by one | 12:20 AM. And everyone's asleep. |
| 6 | Night turns to sunrise | clock spins to 7:26 AM. Good morning, 2027. |
| 12 | Two queen room | 9:41 AM. Breakfast ends at 10. Five more minutes. |
| 15 | Breakfast room | 9:58 AM. Made it. |
| 18 | Entrance in the morning | Sleep in. It's New Year's. Free hot breakfast until 10 AM. Call, book, save 10%. |

- Picture: the real golden entrance photo split into light layers (source/plates.py), with a drawn sky. Sunrise time worked out for Wills Point on Jan 1 (about 7:27 AM). No fireworks or light show in this one. No AI video.
- Music: our own arrangement of "Auld Lang Syne" (traditional, public domain) in source/music/score.py. Effects made from noise and tones.
- Transition: the same 10-frame dissolve on all three cuts, words out before, words in after.
- Paper retell test: the 10 AM deadline was moved to the bed scene so the last joke lands.
- Critic, before the fix round: hook 7, story 8, look 7, readability 8, brand 9, call to action 6. Fixed after: end card clear of the building sign, morning light on the building, softer window light, darker shade behind the words. Not scored again. We have no photo of the breakfast food; one would make "Made it." stronger.
- Transitions supervisor: all cuts OK. The step at 18 s was lowered afterwards.
- Sound: -13.8 LUFS, peak -1.7 dBFS. Checked by levels only.

Build: `python3 source/plates.py <entrance 8K jpg> <plates>`, `node source/text.js <text>`, `python3 source/film.py <plates> <text> <photos> <rubik700.ttf> <frames> --part i n`, `python3 source/music/score.py b.wav`, `sh source/music/master.sh b.wav m.wav`, then ffmpeg.
