"""Render a shot timeline and mix independent, time-coded source tracks."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

import render

BUSES = ('narration', 'ambience', 'foley')
RATE = 48000


def timed_cues(job, spec):
    starts = render.shot_boundaries(job['shots'])
    duration = round(starts[-1] * job['fps']) / job['fps']
    if not math.isclose(starts[-1], duration, abs_tol=1e-8, rel_tol=0):
        raise ValueError('Production timeline duration must end on a frame')
    shots = {}
    for index, shot in enumerate(job['shots']):
        if shot_id := shot.get('id'):
            if shot_id in shots:
                raise ValueError(f'Duplicate shot id: {shot_id}')
            shots[shot_id] = (starts[index], starts[index + 1])
    cues = []
    identifiers = set()
    for cue in spec['cues']:
        identifier = cue['id']
        if identifier in identifiers or cue['bus'] not in BUSES:
            raise ValueError(f'Duplicate cue or unknown bus: {identifier}')
        identifiers.add(identifier)
        origin, limit = shots[cue['shot']] if 'shot' in cue else (0, duration)
        start = cue.get('start', 0)
        length = cue['duration']
        offset = cue.get('source_offset', 0)
        fade_in = cue.get('fade_in', 0)
        fade_out = cue.get('fade_out', 0)
        gain = cue.get('gain_db', 0)
        if (not all(math.isfinite(x) for x in (start, length, offset, fade_in, fade_out, gain))
                or min(start, offset, fade_in, fade_out) < 0
                or round(length * RATE) < 1 or fade_in + fade_out > length
                or origin + start + length > limit + 1e-8):
            raise ValueError(f'Invalid timing or gain for cue: {identifier}')
        cues.append(dict(cue, start=origin + start, source_offset=offset,
                         fade_in=fade_in, fade_out=fade_out, gain_db=gain))
    return duration, cues


def ffmpeg(*args):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *map(str, args)], check=True)


def stem(bus, cues, root, duration, output):
    args = ['-f', 'lavfi', '-t', duration, '-i', f'anullsrc=r={RATE}:cl=stereo']
    chains = ['[0:a]aformat=sample_fmts=fltp[base]']
    labels = ['[base]']
    for index, cue in enumerate((c for c in cues if c['bus'] == bus), 1):
        source = root / cue['source']
        length = cue['duration']
        args += ['-ss', cue['source_offset'], '-t', length, '-i', source]
        filters = [f'aformat=sample_fmts=fltp:sample_rates={RATE}:channel_layouts=stereo',
                   'asetpts=PTS-STARTPTS', f'volume={cue["gain_db"]}dB']
        if bus == 'narration':
            filters.append('highpass=f=75')
        if cue['fade_in']:
            filters.append(f'afade=t=in:d={cue["fade_in"]}')
        if cue['fade_out']:
            filters.append(f'afade=t=out:st={length-cue["fade_out"]}:d={cue["fade_out"]}')
        filters.append(f'adelay={round(cue["start"]*RATE)}S:all=1')
        label = f'[cue{index}]'
        chains.append(f'[{index}:a]{",".join(filters)}{label}')
        labels.append(label)
    chains.append(f'{"".join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0[out]')
    ffmpeg(*args, '-filter_complex', ';'.join(chains), '-map', '[out]', '-c:a', 'pcm_f32le', output)


def mix(job, spec_path, out):
    duration, cues = timed_cues(job, json.loads(spec_path.read_text()))
    root = spec_path.parent
    for cue in cues:
        source = root / cue['source']
        if not source.is_file():
            raise FileNotFoundError(source)
        probe = json.loads(subprocess.check_output([
            'ffprobe', '-v', 'error', '-select_streams', 'a:0',
            '-show_entries', 'stream=duration:format=duration', '-of', 'json', str(source)]))
        if not probe.get('streams'):
            raise ValueError(f'No audio stream: {source}')
        available = probe['streams'][0].get('duration', probe.get('format', {}).get('duration'))
        if available and available != 'N/A' and (
                cue['source_offset'] + cue['duration'] > float(available) + .001):
            raise ValueError(f'Cue exceeds source duration: {cue["id"]}')
    out.mkdir(parents=True, exist_ok=True)
    for bus in BUSES:
        stem(bus, cues, root, duration, out / f'{bus}.wav')
    master = out / 'master.wav'
    ffmpeg('-i', out/'narration.wav', '-i', out/'ambience.wav', '-i', out/'foley.wav',
           '-filter_complex',
           '[0:a]asplit[voice][key];'
           '[1:a][key]sidechaincompress=threshold=0.035:ratio=2:attack=25:release=280[bed];'
           '[voice][bed][2:a]amix=inputs=3:normalize=0,'
           'loudnorm=I=-16:LRA=8:TP=-2.5[out]',
           '-map', '[out]', '-ar', RATE, '-t', duration, '-c:a', 'pcm_s24le', master)
    (out/'cue_report.json').write_text(json.dumps({'duration': duration, 'cues': cues}, indent=2)+'\n')
    return master


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('timeline', type=Path)
    parser.add_argument('cues', type=Path)
    parser.add_argument('-o', '--output', type=Path, required=True)
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    job = json.loads(args.timeline.read_text())
    render.validate(job)
    if args.output.exists():
        parser.error(f'Output already exists: {args.output}')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        temp = Path(tmp)
        stage = temp/'mix'
        master = mix(job, args.cues, stage)
        stems = args.output.with_suffix('.stems')
        if stems.exists():
            parser.error(f'Stem directory already exists: {stems}')
        video = temp/'video.mp4'
        command = [sys.executable, str(Path(render.__file__)), str(args.timeline), '-o', str(video)]
        if args.preview:
            command.append('--preview')
        subprocess.run(command, check=True)
        final = temp/'final.mp4'
        ffmpeg('-i', video, '-i', master, '-map', '0:v:0', '-map', '1:a:0',
               '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', final)
        stage.rename(stems)
        final.rename(args.output)


if __name__ == '__main__':
    main()
