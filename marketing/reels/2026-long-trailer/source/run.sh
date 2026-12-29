cd /tmp/w; S=$1; for i in 0 1 2; do node film.cjs $S $2 $3 3 $i & done; wait; echo finished
