"""Assemble the entire short. Each shot is addressable by name for revision."""
from base import *
import argparse, tempfile, shutil, importlib
from bisect import bisect_right

def scene(t):
    return CUTS[bisect_right([v for v,_ in CUTS],round(t*FPS))-1][1]

def draw(s,n):
    t=n/FPS
    name=scene(t)
    module=('surface' if name in ('moon','tremor','eruption','breach','spray','calm')
            else 'under' if name in ('descent','pressure','lift','birth','rush','pipe')
            else 'village' if name in ('street','breath','lantern') else 'crew')
    q=importlib.import_module(module).shot(s,t,name)
    q+=G(R(-1,-1,542,962,u('edge')),opacity=.68)
    q+=G(R(-2,533,544,430,u('deep')),opacity=.61)
    q+=subtitles(t)
    s.composite(q)

def render(s,start,end,output):
    cmd=['ffmpeg','-hide_banner','-v','error','-nostdin','-f','rawvideo','-pix_fmt','bgra',
        '-s',f'{s.w}x{s.h}','-r','30','-i','-','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16',
        '-profile:v','high','-level','4.0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-an']
    tmp=output.with_suffix('.temp.mp4')
    proc=subprocess.Popen(cmd+['-y',str(tmp)],stdin=subprocess.PIPE)
    try:
        for n in range(start,end):
            draw(s,n)
            proc.stdin.write(s.pixels())
    finally:proc.stdin.close()
    if proc.wait():raise RuntimeError('encode failed')
    tmp.replace(output)

def assemble(folder,opening,out):
    import mix
    stems=out.with_suffix('.stems')
    if out.exists() or stems.exists():raise FileExistsError('Choose an unused output name')
    out.parent.mkdir(parents=True,exist_ok=True)
    full=folder/'first.mp4'
    if not opening.is_file():
        subprocess.run([sys.executable,str(DIR/'edit.py'),'-o',str(opening)],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(opening),'-an','-c:v','copy',str(full)],check=True)
    reels=['first']+[k for _,k in CUTS]
    for name in reels:
        assert (folder/(name+'.mp4')).is_file(),name
    manifest=folder/'cuts.txt'
    manifest.write_text(''.join(f"file '{name}.mp4'\n" for name in reels))
    audio=mix.master(stems)
    subprocess.run(['ffmpeg','-v','warning','-f','concat','-safe','1','-i',str(manifest),'-i',str(audio),
      '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',str(out)],check=True)
    out.with_suffix('.en.srt').write_text(srt())

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--work',type=Path,required=True)
    p.add_argument('--intro',type=Path,default=ROOT/'exports'/'nyos-v4-portrait-review.mp4')
    p.add_argument('-o','--output',type=Path)
    p.add_argument('--shots',nargs='+',choices=[k for _,k in CUTS])
    p.add_argument('--frames',nargs='+',type=int)
    p.add_argument('--size',type=int,default=324)
    p.add_argument('--finish',action='store_true',help='Use previously rendered shots')
    a=p.parse_args()
    a.work.mkdir(exist_ok=True,parents=True)
    if a.frames:
        s=Camera(a.size)
        for n in a.frames:
            assert 240<=n<1440
            draw(s,n)
            s.png(s.surface,str(a.work/f'{n:04}.png').encode())
        return
    if not a.finish:
        s=Camera(1080)
        for (start,key),(end,_) in zip(CUTS,CUTS[1:]+[(1440,'end')]):
            if a.shots and key not in a.shots:continue
            print('render',key,start,end,flush=True)
            render(s,start,end,a.work/(key+'.mp4'))
    if a.output:assemble(a.work,a.intro,a.output)
if __name__=='__main__':main()

