"""Render the Lake Nyos scenes with authored cues and supplied English voice takes."""
import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))

import production
import render
import scenes

RATE = 48000
FPS = 24
BEATS = (
    ('window', 6, 'Imagine opening your window and watching a cloud move downhill. Now imagine it came from a lake.'),
    ('lake', 7, 'In August nineteen eighty-six, Lake Nyos in Cameroon released a massive cloud of carbon dioxide.'),
    ('depth', 7, 'Carbon dioxide had been building up in the deep water. Under pressure, the gas stayed dissolved.'),
    ('release', 9, 'When deep water began to rise, the pressure fell. Bubbles formed. They pulled more water upward, releasing even more gas.'),
    ('valley', 8, 'The gas spread into low ground, where it could displace breathable air. More than seventeen hundred people died.'),
    ('aftermath', 9, 'Today, pipes draw deep water upward and let the gas escape gradually. The lake looks quiet again. This time, someone is watching.'),
)


def sound(path, length, band, level, accent=None):
    rng = np.random.default_rng(sum(path.name.encode()))
    time = np.arange(round(length*RATE))/RATE
    wind=signal.sosfilt(signal.butter(2,band,btype='bandpass',fs=RATE,output='sos'),
                        rng.standard_normal(len(time)))
    if accent is None:
        env=np.minimum(time/.25,1)*np.minimum((length-time)/.5,1)
        env*=.8+.2*np.sin(time*2.7)**2
    else:
        env=np.minimum(time/.008,1)*np.exp(-time*accent)
    wind*=env
    wind*=level/np.max(np.abs(wind))
    wavfile.write(path,RATE,wind.astype(np.float32))


def duration(path):
    return float(subprocess.check_output([
        'ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]))


def align_beats(voice_dir):
    metadata = json.loads((voice_dir/'alignment.json').read_text())
    paragraphs, words = metadata['paragraphs'], metadata['words']
    if len(paragraphs) != len(BEATS):
        raise ValueError('Narration must have one paragraph per beat')
    boundaries = [0]
    index = 0
    for paragraph in paragraphs:
        expected = paragraph.split()
        observed = [word['text'] for word in words[index:index+len(expected)]]
        if expected != observed:
            raise ValueError(f'Unexpected alignment at word {index}')
        if index:
            boundaries.append(round((words[index]['start']+.14)*FPS)/FPS)
        index += len(expected)
    take=voice_dir/'george.mp3'
    length=duration(take)
    boundaries.append(math.ceil((length+1.35)*FPS)/FPS)
    times=[b-a for a,b in zip(boundaries,boundaries[1:])]
    return take, length, list(zip((name for name,_,_ in BEATS),times,paragraphs))


def assemble(stage, voice_dir, excerpt):
    beats=BEATS[:1] if excerpt else BEATS
    job=dict(title='The Night a Lake Released a Deadly Cloud', fps=FPS, width=1920, height=1080,
             caption_overlay=False, shots=[])
    cues=[]
    if voice_dir and (voice_dir/'alignment.json').is_file():
        take, length, beats=align_beats(voice_dir)
        if excerpt:
            beats=beats[:1]
            length=min(length,beats[0][1]-.14)
        cues.append(dict(id='george',bus='narration',source=str(take.resolve()),
                         start=.14,duration=length,fade_out=.04))
        voice_dir=None
    for name, length, caption in beats:
        if voice_dir:
            take=next((voice_dir/(name+suffix) for suffix in ('.wav','.mp3','.flac')
                       if (voice_dir/(name+suffix)).is_file()),None)
            if take is None:
                raise FileNotFoundError(f'Missing narrator take for {name} in {voice_dir}')
            seconds=duration(take)
            length=max(length,math.ceil((seconds+.52)*FPS)/FPS)
            cues.append(dict(id=f'{name}-narration',shot=name,bus='narration',
                             source=str(take.resolve()),start=.14,duration=seconds))
        camera = {'window':[1.0,1.02], 'lake':[1.05,1.0], 'depth':[1,1.04],
                  'release':[1.04,1.06], 'valley':[1.03,1], 'aftermath':[1,1.035]}[name]
        job['shots'].append(dict(scene=name,id=name,seconds=length,caption=caption,camera=camera))
        bed=stage/f'{name}-bed.wav'
        bands={'window':(65,740),'lake':(140,920),'depth':(45,180),'release':(48,260),
               'valley':(68,670),'aftermath':(240,1100)}
        sound(bed,length,bands[name],.085 if name!='release' else .115)
        cues.append(dict(id=f'{name}-ambience',shot=name,bus='ambience',source=bed.name,
                         duration=length,fade_in=.13,fade_out=.24))
    for ident,shot,start,length,band,level,decay in (
        ('latch','window',.71,.14,(680,4900),.21,30),
        ('shutter','window',.9,.75,(160,1550),.16,5.1),
        ('hand-release','window',3.13,.22,(180,2450),.12,19),
        ('surface','release',2.6,1.5,(78,630),.17,2.1),
        ('water-jet','aftermath',.14,3.8,(380,3700),.14,None),
    ):
        if shot not in {beat[0] for beat in beats}:
            continue
        path=stage/f'{ident}.wav'
        sound(path,length,band,level,decay)
        cues.append(dict(id=ident,shot=shot,bus='foley',source=path.name,start=start,duration=length))
    timeline, cue_file=stage/'timeline.json',stage/'cues.json'
    timeline.write_text(json.dumps(job,indent=2)+'\n')
    cue_file.write_text(json.dumps({'cues':cues},indent=2)+'\n')
    return job,timeline,cue_file


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--voice-dir',type=Path)
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--excerpt',action='store_true',help='Render the opening shot for review')
    parser.add_argument('-o','--output',type=Path,required=True)
    args=parser.parse_args()
    output=args.output.resolve()
    out_stems=output.with_suffix('.stems')
    if output.exists() or out_stems.exists():
        parser.error('Choose an unused output name')
    output.parent.mkdir(parents=True,exist_ok=True)
    scenes.install()
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        stage=Path(tmp)
        job,timeline,cues=assemble(stage,args.voice_dir,args.excerpt)
        seconds=render.validate(job)
        master=production.mix(job,cues,stage/'stems')
        silent=stage/'silent.mp4'
        command=[sys.executable,__file__,'--render',str(timeline),'-o',str(silent)]
        if args.preview:
            command.append('--preview')
        subprocess.run(command,check=True)
        final=stage/'final.mp4'
        production.ffmpeg('-i',silent,'-i',master,'-map','0:v','-map','1:a','-c:v','copy',
                          '-af',f'apad=whole_len={round(seconds*RATE)}','-c:a','aac',
                          '-b:a','256k','-movflags','+faststart',final)
        (stage/'stems').rename(out_stems)
        final.rename(output)


if __name__=='__main__':
    if '--render' in sys.argv:
        sys.argv.remove('--render')
        scenes.install()
        render.main()
    else:
        main()
