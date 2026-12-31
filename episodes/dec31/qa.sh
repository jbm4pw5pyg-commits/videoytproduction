set -eu
n="$1"
v="../../exports/Dec31/$n.mp4"
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,duration,channels,sample_rate,nb_frames:format=duration -of json "$v" > "$n-info.json"
ffmpeg -nostdin -loglevel error -xerror -threads 2 -i "$v" -f null -
ffmpeg -nostdin -i "$v" -vn -af loudnorm=print_format=json -f null - 2>&1|sed -n '/^{$/,/^}/{p;}' > "$n-loud.json"
ffmpeg -v error -i "$v" -vn -ac 1 -b:a 48k -y ".$n-export.mp3"
ffmpeg -v error -threads 2 -i "$v" -filter_threads 1 -vf "fps=1/2,scale=112:200,tile=8x5" -frames:v 1 -q:v 3 -y ".$n-final.jpg"
