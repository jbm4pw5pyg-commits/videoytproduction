"""Reproducible, time-addressable Full HD render."""
from preview import *
import argparse,time
def render(outfile,wide,start,stop):
    camera=Camera(wide)
    cmd=['ffmpeg','-hide_banner','-v','error','-nostdin','-f','rawvideo','-pix_fmt','bgra','-s',f'{camera.w}x{camera.h}','-r','30','-i','-',
        '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709',
        '-c:v','libx264','-threads','2','-preset','veryfast','-crf','15','-profile:v','high','-level','4.0','-an']
    out=outfile.with_suffix('.partial.mp4')
    proc=subprocess.Popen(cmd+['-y',str(out)],stdin=subprocess.PIPE)
    tick=time.monotonic()
    try:
        for i in range(start,stop):
            draw(camera,i)
            proc.stdin.write(camera.pixels())
            if i%90==0:print(i,shots[shot(i/30)][0],round(time.monotonic()-tick,2),flush=True)
    finally:proc.stdin.close()
    if proc.wait():raise RuntimeError('encode failed')
    out.replace(outfile)
def mux(silent,mix,out):
    subprocess.run(['ffmpeg','-v','error','-n','-i',str(silent),'-i',str(mix),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',str(out)],check=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('-o',type=Path,required=True)
    p.add_argument('--width',type=int,default=1080)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--end',type=int,default=frames)
    p.add_argument('--silent',action='store_true')
    p.add_argument('--mux',type=Path)
    a=p.parse_args()
    if a.o.exists():raise FileExistsError(a.o)
    a.o.parent.mkdir(parents=True,exist_ok=True)
    if a.silent:
        render(a.o,a.width,a.start,a.end)
    else:
        import mix
        st=a.o.with_suffix('.stems')
        mix.make(st)
        silent=a.mux or a.o.with_suffix('.video.mp4')
        if a.mux is None:render(silent,a.width,0,frames)
        mux(silent,st/'master.wav',a.o)
        a.o.with_suffix('.en.srt').write_text(srt())
