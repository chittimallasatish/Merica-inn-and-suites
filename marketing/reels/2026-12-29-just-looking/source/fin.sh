cd /tmp/e2; f=$1
for i in 0 1 2 3; do echo "file '/tmp/e2/${f}_p$i.mp4'"; done > $f.txt
ffmpeg -v error -y -f concat -safe 0 -i $f.txt -i a/$f.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest $f.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 $f.mp4; ls -la $f.mp4
ffmpeg -v error -y -i $f.mp4 -vf "fps=1,scale=220:-2,tile=9x4" -frames:v 1 ${f}_full.jpg
