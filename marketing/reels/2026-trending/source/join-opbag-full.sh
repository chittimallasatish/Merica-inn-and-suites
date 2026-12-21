#!/bin/bash
# Full film straight from the frames (one encode). Sound comes from the finished parts (unchanged).
R=/home/user/repo/marketing/reels/2026-santa-bag; O=/home/user/work/bag/p25/out
ffmpeg -y -loglevel error -framerate 30 -i /tmp/bff/f%05d.jpg -framerate 30 -i /tmp/obf2/f%05d.jpg -framerate 30 -i /tmp/obf3/f%05d.jpg -framerate 30 -i /tmp/obf4/f%05d.jpg -framerate 30 -i /tmp/obf5/f%05d.jpg \
 -i $R/Merica-Operation-Bag-Part-1-Film-4K.mp4 -i $O/Merica-Operation-Bag-Part-2-Film-4K.mp4 -i $O/Merica-Operation-Bag-Part-3-Film-4K.mp4 -i $O/Merica-Operation-Bag-Part-4-Film-4K.mp4 -i $O/Merica-Operation-Bag-Part-5-Film-4K.mp4 -filter_complex "
[0:v]trim=0:27.9,setpts=PTS-STARTPTS,format=yuv420p[v0];[1:v]trim=0:27.9,setpts=PTS-STARTPTS,format=yuv420p[v1];[2:v]trim=0:27.4,setpts=PTS-STARTPTS,format=yuv420p[v2];[3:v]trim=0:27.4,setpts=PTS-STARTPTS,format=yuv420p[v3];[4:v]trim=0:36,setpts=PTS-STARTPTS,format=yuv420p[v4];
[v0][v1]xfade=transition=fadeblack:duration=0.5:offset=27.4[x1];[x1][v2]xfade=transition=fadeblack:duration=0.5:offset=54.8[x2];[x2][v3]xfade=transition=fadeblack:duration=0.5:offset=81.7[x3];[x3][v4]xfade=transition=fadeblack:duration=0.5:offset=108.6[v];
[5:a]atrim=0:27.9,asetpts=PTS-STARTPTS[a0];[6:a]atrim=0:27.9,asetpts=PTS-STARTPTS[a1];[7:a]atrim=0:27.4,asetpts=PTS-STARTPTS[a2];[8:a]atrim=0:27.4,asetpts=PTS-STARTPTS[a3];[9:a]asetpts=PTS-STARTPTS[a4];
[a0][a1]acrossfade=d=0.5:c1=tri:c2=tri[y1];[y1][a2]acrossfade=d=0.5:c1=tri:c2=tri[y2];[y2][a3]acrossfade=d=0.5:c1=tri:c2=tri[y3];[y3][a4]acrossfade=d=0.5:c1=tri:c2=tri,volume=-0.8dB,alimiter=level_in=1:level_out=1:limit=0.79:attack=3:release=50:level=0[a]" -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -b:v 11M -maxrate 14M -bufsize 24M -pix_fmt yuv420p -profile:v high -level 5.1 -c:a aac -b:a 192k -ar 44100 -movflags +faststart -t 144.6 $O/Merica-Operation-Bag-Full-Film-4K-v2.mp4
echo JOINDONE
#!/bin/bash
# Re-renders only the frames whose text changed for the full-film cut, then redoes every dissolve.
S=/home/user/repo/marketing/reels/2026-trending/source
rm -rf /tmp/bff; cp -r /tmp/bf /tmp/bff
node $S/film-url.js $S "bagfilm.html?film=1" 360 435 2 /tmp/bff & node $S/film-url.js $S "bagfilm.html?film=1" 562 616 2 /tmp/bff & node $S/film-url.js $S "bagfilm.html?film=1" 616 670 2 /tmp/bff & wait
echo "P1 DONE $(date +%T)"
run(){ p=$1; shift; rm -rf /tmp/obf$p /tmp/obfx$p; cp -r /tmp/ob$p /tmp/obf$p; mkdir -p /tmp/obfx$p
 while [ $# -gt 0 ]; do a=$1; b=$2; shift 2; n=$(( (b-a+2)/3 ))
  node $S/film-opbag.js $S "$p&film=1" $a $((a+n)) 2 /tmp/obf$p & node $S/film-opbag.js $S "$p&film=1" $((a+n)) $((a+2*n)) 2 /tmp/obf$p & node $S/film-opbag.js $S "$p&film=1" $((a+2*n)) $b 2 /tmp/obf$p & wait; done
 node $S/film-opbag-x.js $S "$p&film=1" 2 /tmp/obfx$p; python3 $S/blend-x.py /tmp/obfx$p /tmp/obf$p; echo "PART $p DONE $(ls /tmp/obf$p | wc -l) $(date +%T)"; }
run 3 0 80
run 5 0 180
run 4 0 150 420 650 720 825
run 2 0 80 150 680
echo RENDERDONE
