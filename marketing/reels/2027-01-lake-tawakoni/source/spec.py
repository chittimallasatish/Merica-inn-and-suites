# src, in-point (video) or None, zoom start/end, centre x,y (0..1 of source), start, text id
E_='end'
R={
'sick':dict(cut=[0,3.4,6.2,9.0,11.8,15.2,18.2,22.6],grade='day',shots=[
 ('p',28,(1.55,1.72),(.285,.62)),('p',64,(1.18,1.32),(.615,.50)),('p',72,(1.30,1.42),(.77,.56)),('p',55,(1.45,1.6),(.56,.82)),
 ('v',70,8.4,(1.55,1.62),(.5,.5)),('g',)],
 cap=[(330,'He is at the dentist.','Thursday, 10:51 AM, Lake Tawakoni'),(1180,'He is stuck in traffic.',''),(330,'He is working from home.',''),(1180,'They are in a meeting.',''),(1250,'Everyone else called in sick.',''),(1180,"We won't tell your boss.",'Merica Inn &amp; Suites, Wills Point, Texas')],
 end=('Feel a fishing day<br>coming on?','Free truck and boat trailer parking.','We don\'t know these folks. We just admire them.')),
'night':dict(cut=[0,2.8,6.0,9.0,11.8,14.6,17.6,20.2,23.0,26.0,30.4],grade='none',shots=[
 ('v',124,6.9,(1.0,1.05),(.5,.5)),('v',108,.4,(1.0,1.05),(.5,.5)),('p',113,(1.02,1.12),(.62,.45)),('p',117,(1.0,1.1),(.55,.5)),('p',118,(1.0,1.1),(.42,.55)),
 ('v',120,9.1,(1.0,1.04),(.5,.5)),('v',123,0,(1.25,1.3),(.45,.40),.5),('p',125,(1.0,1.12),(.5,.42)),('g',)],
 cap=[(1215,'t9:07 PM','How did we end up here?'),(1215,'t7:24 PM','It started out calm.'),(1215,'t7:31 PM','Nobody talks much.'),(1180,'t7:46 PM','Every rod is ready.'),(300,'t8:32 PM','One more cast.'),(300,'t8:42 PM','We race the dark home.'),(1215,'t9:00 PM','Back at the ramp.'),(1215,'t9:07 PM','Worth one more cast.'),(1180,'Next stop: a real bed.','Merica Inn &amp; Suites, Wills Point, Texas')],
 end=('Stay for the evening bite.','Free truck and boat trailer parking.','Lake Tawakoni, Texas. Filmed in May 2025.')),
'house':dict(cut=[0,3.6,6.8,9.8,13.2,16.2,19.2,23.6],grade='cold',shots=[
 ('v',149,2.2,(1.0,1.08),(.5,.55)),('p',140,(1.0,1.14),(.55,.5)),('v',144,.1,(1.0,1.06),(.5,.5)),('v',103,7.6,(1.0,1.05),(.5,.6)),
 ('v',148,6.0,(1.0,1.03),(.5,.5)),('g',)],
 cap=[(1180,'There is a house<br>under this lake.','Lake Tawakoni, Texas. Not the exact spot.'),(1180,'It belonged to a pioneer.','James Hooker came to Texas in 1840.'),(1180,"He owned the area's<br>first steam mill.",''),(300,'Then came the lake.','1960'),(1180,'He never saw this lake.','He died in 1865.'),(1180,'Our house is on dry land.','Merica Inn &amp; Suites, Wills Point, Texas')],
 end=('Visit the lake.<br>Sleep on dry land.','Lake Tawakoni is a short drive away.','Source: Handbook of Texas.')),
'bait':dict(cut=[0,3.2,6.4,9.2,12.0,14.6,19.0],grade='day',shots=[
 ('v',145,9.2,(1.0,1.04),(.5,.5)),('v',146,1.45,(1.0,1.04),(.5,.5)),('v',148,.1,(1.0,1.03),(.5,.5)),('b',),('g',)],
 cap=[(1215,'First, we catch breakfast.','Lake Tawakoni, Texas'),(1215,'Not ours. Theirs.','Those are bait fish.'),(300,'The fish eat before we do.',''),(300,'Ours comes with coffee.','Free hot breakfast, 6 AM to 9 AM'),(1180,'No net required.','Merica Inn &amp; Suites, Wills Point, Texas')],
 end=('Wake up to breakfast.','Free hot breakfast every morning.','Free truck and boat trailer parking.')),
}
