# Production notes
Idea (Satish, 12/25): people scroll past the 10% off post in 3 seconds and miss it. The reel makes that happen to them, then takes them back.
Story: the feed flicks past our offer, cookies and a tree, so a dog tells you what you missed. Because the dog saw it, the feed goes back up. The thumb tries to leave again, the offer will not let it, so the booking card arrives. The last frame matches the first, so it loops.
Lines: 10% off your room / You just missed 10% off. / The dog saw it. / Go back up. / Call us or book on our website. / Nope. Not twice. / Book direct and save 10%.
Transition: one pattern, a thumb swipe with motion blur, on every change of post.
Music: "Upbeat Country Music" by Tunetank (Pixabay 414651). No YouTube claim in our 12/24 test of the crew reel, which uses the same track. -14 LUFS, peak -2.8 dB. Music stops on purpose from 1.1 to 7.0 s.
Pixabay photos (free commercial use): dog 6874025 and 6874016, cookies 599528, tree 10589004. Hotel photos: golden entrance, king room.
Wording: no deadline or "last chance" claim, because the direct 10% is always on.
Fresh-eyes critic, first cut: hook 7, story 8, look 8, sound 7, readability 8, brand 8, CTA 7. Fixed after: dog arrives at about 1.1 s, bigger card text, card moved up, softer head turn, sky gap, card music lowered, thumb on the loop. Not re-scored.
Build: copy source/ to /tmp/e2, put the track at /tmp/m/country.mp3, run mmiss.py (writes a/miss.wav), film.js miss 0..3 4 17.0, fin.sh miss.

## V2, 26 s (Satish 12/25: "Make it bit longer so people understand the concept")
Use V2, not the 17 s cut. Lines now: You, scrolling this week. / You just missed 10% off. / It was 3 posts up. / Even the dog saw it. / Let's go back up. / There it is. / Call us or book on our website to get it. / Don't scroll past it again. / Book direct and save 10%.
Music plays low under the dog scene instead of stopping. First-time viewer retold it correctly: story clarity 9, hook 8, look 8, sound 8, readability 9, brand 9, CTA 8. Fixed after: the dog's head move is a quick blurred nod (no ghost face), quiet part raised about 4 dB.
Build: film.js miss 0..3 4 26.
