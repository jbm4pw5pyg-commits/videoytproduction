#!/bin/bash
set -euo pipefail
D=../../exports/Alcatraz
make_film(){
 python film.py "$1" 2 cover
 python film.py "$1" 2 "$2"
 ffmpeg -y -v error -i "$2.mp4" -i "$3.wav" -map 0:v -map 1:a -c:v copy -c:a aac -ac 2 -ar 48000 -b:a 224k -movflags +faststart -metadata title="$4" -metadata comment="Animated reconstruction | English narration by ElevenLabs George | Original score" -metadata:s:a:0 language=eng "$D/$3.mp4"
}
make_film 1 vertical Short 'The Alcatraz Guard Who Broke a Fake Nose'
make_film 0 wide Alcatraz 'Four Men Planned the Alcatraz Escape. Why Did Only Three Get Out?'
