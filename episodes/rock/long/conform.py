import sys
sys.path.insert(0,'.')
from long.board import *
from long.plan import plan,out
from pathlib import Path
import math,time
def render():
    shots=list(plan())
    director=Director(2);began=time.monotonic();parts=[];cue=[];z=0
    for i,(start,count,kind,item) in enumerate(shots):
        file=D/f's{start:05d}.mp4'
        if kind=='narration':
            for s,e,phrase in lines(0):
                if item<=s*30<item+count:
                    cue.append((start/30+s-item/30,min((start+count)/30,start/30+e-item/30),phrase))
            if not file.exists():
                subprocess.run(['ffmpeg','-v','error','-y','-ss',str(item/30),'-i',str(D/'original.mp4'),'-frames:v',str(count),'-an','-c','copy',file],check=True)
        else:
            cue.append((start/30,(start+count)/30,'\n'.join(textwrap.wrap(item[2],57))))
            if not file.exists():
                dest=D/'framepart.mp4'
                cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-s','1920x1080','-pix_fmt','bgra','-r','30','-i','-','-filter_threads','1','-vf','scale=out_color_matrix=bt709:flags=fast_bilinear,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','16','-threads','2','-an',dest]
                enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
                for k in range(count):
                    director.frame(item,k/30,z)
                    enc.stdin.write(director.pixels())
                enc.stdin.close();assert enc.wait()==0
                dest.rename(file)
            z+=1
        print(i,kind,item if kind=='narration' else item[0],file,round(time.monotonic()-began,2),flush=True)
        number=int(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',file]).strip())
        assert number==count,(number,count)
        parts.append(f"file '{file.name}'\nduration {count/30:.9f}\n")
    (D/'cuts.txt').write_text(''.join(parts))
    assert len(cue)==len(list(lines(0)))+61
    (out/'Alcatraz.en.srt').write_text(''.join(f'{j+1}\n{stamp(s)} --> {stamp(e)}\n{txt}\n\n'for j,(s,e,txt) in enumerate(cue)))
if __name__=='__main__':render()
