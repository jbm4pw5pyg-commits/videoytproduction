"""Interleave original explanatory graphics with the rendered dimensional shots."""
import argparse
import json
import subprocess
from pathlib import Path

HERE=Path(__file__).resolve().parent
FPS=24
SHOTS=('window','lake','depth','release','valley','day')
LABELS={'window':'DRAMATIZATION','lake':'LAKE NYOS  /  CAMEROON  /  AUGUST 1986',
        'valley':'SCHEMATIC RECONSTRUCTION  /  CO₂ ITSELF IS INVISIBLE',
        'day':'LAKE NYOS  /  CONTROLLED DEGASSING'}


def run(*args):
    subprocess.run(['ffmpeg','-hide_banner','-v','error','-y',*map(str,args)],check=True)


def boundaries(alignment):
    meta=json.loads(alignment.read_text())
    cuts=[0]
    index=0
    for paragraph in meta['paragraphs'][:-1]:
        index+=len(paragraph.split())
        cuts.append(round((meta['words'][index]['start']+.14)*FPS))
    cuts.append(1104)
    return cuts


def require_frame_count(path, expected):
    value=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
                                   '-show_entries','stream=nb_frames','-of','csv=p=0',str(path)],
                                  text=True).strip()
    if value != str(expected):
        raise ValueError(f'{path.name}: expected {expected} video frames, got {value}')


def assemble(source,alignment,folder,sections,output):
    cuts=boundaries(alignment)
    args=[]
    graph=[]
    for name,start,end in zip(SHOTS,cuts,cuts[1:]):
        if name in LABELS:
            clip=folder/f'{name}.mp4'
            require_frame_count(clip,end-start)
            args+=['-i',clip]
            index=len(args)//2-1
            filt=f'trim=end_frame={end-start},setpts=PTS-STARTPTS'
            size=24 if name in ('window','valley') else 29
            filt+=(",drawtext=font='DejaVu Sans':"
                   f"text='{LABELS[name]}':fontsize={size}:fontcolor=0xc6d3db:"
                   "x=85:y=75:shadowcolor=black:shadowx=1:shadowy=1")
            graph.append(f'[{index}:v]{filt}[{name}]')
    require_frame_count(sections,cuts[4]-cuts[2])
    args+=['-i',sections,'-i',source]
    index=len(args)//2-1
    for name in ('depth','release'):
        i=SHOTS.index(name)
        graph.append(f'[{index-1}:v]trim=start_frame={cuts[i]-cuts[2]}:end_frame={cuts[i+1]-cuts[2]},'
                     f'setpts=PTS-STARTPTS[{name}]')
    joined=''.join(f'[{name}]' for name in SHOTS)
    graph.append(f'{joined}concat=n=6:v=1:a=0,settb=1/24,setpts=N[out]')
    run(*args,'-filter_complex_threads',2,'-filter_complex',';'.join(graph),'-map','[out]',
        '-map',f'{index}:a:0','-r',FPS,'-fps_mode','cfr','-c:v','libx264','-preset','veryfast',
        '-threads','3','-crf','17','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',output)
    require_frame_count(output,cuts[-1])


def clip(name,shot_dir,count,stride):
    frames=sorted(shot_dir.glob('*.png'))
    if len(frames)!=(count-1)//stride+1:
        raise ValueError(f'{name}: unexpected frame count {len(frames)} for {count} output frames')
    sequence=shot_dir/'sequence.ffconcat'
    lines=['ffconcat version 1.0']
    for frame in frames:
        lines.extend((f"file '{frame.name}'", 'option framerate 24',f'duration {stride/FPS:.8f}'))
    lines.append(f"file '{frames[-1].name}'")
    lines.append('option framerate 24')
    sequence.write_text('\n'.join(lines)+'\n')
    # Interpolate camera/shutter/water motion between genuine 3D samples.
    grade='eq=gamma=1.14:saturation=1.09,' if name!='day' else 'eq=gamma=1.18:saturation=1.04,'
    run('-f','concat','-safe','0','-i',sequence,'-filter_threads','2','-vf',
        f'hqdn3d=2:1.6:4:3,settb=1/240,setpts=N*{stride*10},'
        'tpad=stop_mode=clone:stop_duration=0.8,'
        'minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:search_param=10:scd=none,'
        'tpad=stop_mode=clone:stop_duration=0.8,'
        f'{grade}scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p',
        '-frames:v',count,'-c:v','libx264','-threads','3','-preset','veryfast','-crf',15,
        shot_dir.parent/f'{name}.mp4')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--align',type=Path,required=True)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--work',type=Path,required=True)
    parser.add_argument('--sections',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--prepared',action='store_true',help='Use the four already prepared shot MP4s')
    args=parser.parse_args()
    cuts=boundaries(args.align)
    for name,start,end in zip(SHOTS,cuts,cuts[1:]):
        if name in LABELS and not args.prepared:
            frames=args.work/('window-atmosphere' if name=='window' else f'{name}-frames')
            clip(name,frames,end-start,4 if name=='window' else 8)
    assemble(args.source,args.align,args.work,args.sections,args.output)


if __name__=='__main__':
    main()
