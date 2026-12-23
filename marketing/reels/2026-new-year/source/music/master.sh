#!/bin/sh
# Bring the mix to about -14 LUFS with a true peak under -1 dB, keeping its dynamics.
# Usage: sh master.sh <in.wav> <out.wav> <gain dB>
ffmpeg -v error -y -i "$1" -af "volume=$3dB,aresample=192000,alimiter=limit=0.82:attack=3:release=80:level=0,aresample=48000" -c:a pcm_s24le "$2"
