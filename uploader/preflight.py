"""Read-only checks before preparing a Short. Does not grant editorial approval."""
from pathlib import Path
import json, sys, re, subprocess, shutil
from fractions import Fraction


def run(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


def probe(path):
    return json.loads(run(['ffprobe', '-v', 'error', '-show_streams',
                           '-show_format', '-of', 'json', str(path)]).stdout)


def check(video, still):
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        raise RuntimeError('Install ffmpeg including ffprobe')
    meta = probe(video)
    streams = meta['streams']
    duration = float(meta['format']['duration'])
    if len(streams) != 2 or not 60 <= duration <= 120:
        raise ValueError('Expected two streams and 60–120 seconds including cover')
    v, a = sorted(streams, key=lambda x: x['codec_type'], reverse=True)
    if (v['codec_name'], v.get('width'), v.get('height')) != ('h264', 1080, 1920):
        raise ValueError('Expected vertical 1080 x 1920 H.264')
    if any(Fraction(v[k]) != 30 for k in ('avg_frame_rate','r_frame_rate')):
        raise ValueError('Expected 30 fps')
    if (a['codec_name'], a.get('channels')) != ('aac', 2):
        raise ValueError('Expected stereo AAC')
    if (abs(float(a['duration'])-float(v['duration'])) > .1 or
            abs(float(v['duration'])-duration) > .1 or
            abs(float(a['start_time'])-float(v['start_time'])) > .1):
        raise ValueError('Different stream lengths or start times')
    cover = probe(still)['streams'][0]
    if (cover['codec_name'], cover.get('width'), cover.get('height')) != ('mjpeg',1080,1920):
        raise ValueError('Expected 1080 x 1920 JPG')
    run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(still),'-f','null','-'])
    out = run(['ffmpeg','-nostdin','-hide_banner','-nostats','-xerror','-threads','2',
               '-i',str(video),'-map','0:v:0','-map','0:a:0','-filter_threads','1',
               '-vf','scale=162:288,freezedetect=n=-48dB:d=1.5',
               '-af','loudnorm=print_format=json','-progress','pipe:1','-f','null','-'])
    frames = int(re.findall(r'^frame=(\d+)$',out.stdout,re.M)[-1])
    if frames != int(v['nb_frames']) or abs(frames/30 - float(v['duration'])) > .04:
        raise ValueError('Decoded frame count or duration differs')
    mix, _ = json.JSONDecoder().raw_decode(out.stderr[out.stderr.rindex('{'):])
    loudness, peak = float(mix['input_i']), float(mix['input_tp'])
    if not (-18 <= loudness <= -14 and -100 <= peak <= -1):
        raise ValueError(f'Check mix {loudness} LUFS, {peak} dBTP')
    return dict(name=video.stem, seconds=duration, frames=frames, LUFS=loudness, dBTP=peak,
                inspect_holds_s=re.findall(r'freeze_start: ([\d.]+)',out.stderr))


if __name__ == '__main__':
    if len(sys.argv)<2:
        sys.exit('Pass the finished MP4 paths alongside matching JPGs')
    for arg in sys.argv[1:]:
        p = Path(arg)
        print(json.dumps(check(p, p.with_suffix('.jpg'))), flush=True)
