set -eu
n=$1
ffmpeg -v error -re -i ".$n-silent.mp4" -filter_threads 1 -vf 'crop=520:340:0:312,scale=150:-2,tile=10x12' -frames:v 1 -q:v 3 -y ".$n-motion.jpg"
