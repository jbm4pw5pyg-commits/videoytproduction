set -eu
f="../../exports/Dec31/$1.mp4"
ffmpeg -v error -threads 2 -re -i "$f" -filter_threads 1 -vf "fps=4,scale=54:96,tile=20x16" -frames:v 1 -q:v 3 -y ".$1-real.jpg"
