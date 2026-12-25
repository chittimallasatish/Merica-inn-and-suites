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

## V3, phone version, 25.7 s (Satish 12/25: "it should clearly look like they're scrolling some reels")
Use V3. A hand holds a phone, a finger flicks through a reels feed (own interface, no platform logos), and each reel has its own music that is cut by the swipe.
Lines: You, scrolling reels. / You just scrolled past 10% off. / It was 2 reels up. / Even the dog saw it. / Scroll back up. / There it is. / Call us or book on our website to get it. / Don't scroll past it again. / Book direct, save 10%.
Music (Pixabay): Upbeat Country Music (Tunetank 414651), Upbeat Christmas (AtlasAudio 621615), Upbeat Acoustic (The_Mountain 593084). None had a YouTube claim in our 12/24 test.
Pixabay pictures added: hand and phone 8560599, pointing hand 3065664, puppy, room 4139679.
First-time viewer: "unmistakably someone scrolling reels", concept clarity 9, hook 8, story 8, look 7, sound 8, readability 9, brand 8, CTA 8. Fixed after: hands matched in colour, grey nails retouched, booking card slides up over the offer instead of scrolling past it. Not re-scored.
Build: film.js feed 0..3 4 25.7, mfeed.py, fin.sh feed.

## V4, funny wording, 26.7 s (Satish 12/25: "feels just the way I want it, but the wording sounds a bit harsh. It should be funny")
Use V4. Same picture as V3. Lines: Just one more reel. / Um, you dropped your 10% off. / It's two reels up. / I'd fetch it, but I have no thumbs. / Scroll up. I'll wait. / There it is. Good human! / Book direct to get it. No tricks needed. / Nice try, finger. / Book direct, save 10%.
Fresh viewer on stills: no harsh lines, funny 8, friendly 9. Changed after: "thumb" became "finger" because the swiping hand uses its index finger.
Build: film.js feed 0..3 4 26.7, mfeed.py, fin.sh feed.

## V5, 34.4 s (Satish 12/25: "I still feel this is not funny enough. Maybe you can do more.")
Use V5 once approved. The dog now chases the viewer through the feed. He pops up in the tree reel and the cookie reel, then on the way back the Santa cookies are bitten, the tree is on the floor and he has icing on his mouth.
Lines: Just one more reel. / Psst. Human. / You dropped your 10% off. / I ran three reels to tell you. / I do not run. / I'd fetch it, but there were cookies. / Go back up. Ignore the cookies. / The cookies were like that. / The tree was also like that. / Found it! Who's a good human? / Sit. / Stay. / Book direct, save 10%. Dog not included.
First viewer (stills of an early draft): funny 5.5. Fixed after: clearer cookie joke, crumbs on the dog, fallen tree, bigger "Dog not included", dog back on the closing card. Not re-scored.
Sound: same three Pixabay tracks as V3 and V4, plus squeaky toy, panting, crunch and crash made in m5.py.
Build: v5-*.py make the pictures, film.js feed5 0..3 4 34.4, m5.py, fin.sh feed5.
