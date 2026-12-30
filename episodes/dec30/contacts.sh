set -eu
ffmpeg -v error -y -ss 3.2 -i .Endurance-motion.mp4 -vf "crop=240:220:116:370,scale=137:-2,tile=6x5" -frames:v 1 .hull.jpg
ffmpeg -v error -y -ss 12.9 -i .Endurance-motion.mp4 -vf "crop=120:125:195:440,scale=111:-2,tile=6x5" -frames:v 1 .boots.jpg
ffmpeg -v error -y -i .Endurance-motion.mp4 -vf "fps=1,crop=540:370:0:300,scale=230:-2,tile=4x4" -frames:v 1 .motion.jpg
