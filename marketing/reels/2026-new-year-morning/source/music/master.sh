#!/bin/sh
# To about -14 LUFS, true peak under -1 dB. Usage: sh master.sh <in.wav> <out.wav>
I=$(ffmpeg -hide_banner -i "$1" -af ebur128 -f null - 2>&1 | tail -12 | awk '/ I:/{print -13.8-$2}')
ffmpeg -v error -y -i "$1" -af "volume=${I}dB,aresample=192000,alimiter=limit=0.82:attack=3:release=80:level=0,aresample=48000" -c:a pcm_s24le "$2"
