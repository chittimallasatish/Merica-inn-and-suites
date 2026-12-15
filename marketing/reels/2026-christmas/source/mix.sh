#!/bin/bash
# mix.sh music.wav sfx.wav out.wav  (music full, sfx at -5 dB)
ffmpeg -v error -y -i "$1" -i "$2" -filter_complex "[1:a]volume=0.55[s];[0:a][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89" -ar 44100 "$3"
