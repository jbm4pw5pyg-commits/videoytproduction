"""Review every inserted and base scene at its actual join and midpoint."""
from plan import plan,out,N,L
from firstplan import plan as provisional
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image
import time,os
def codec(file):
    return subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames,codec_name,r_frame_rate,width,height','-of','csv=p=0',file]).decode().split(',')
def parts():
    for j,(at,n,kind,data) in enumerate(provisional()):
        f=L/f's{at:05d}.mp4'
        for k in range(90):
            if f.exists():break
            time.sleep(2)
        assert f.exists(),f
        c=codec(f);assert int(c[-1])==n and c[0]=='h264'and c[3]=='30/1'
        yield j,at,n,data,f
def check():
    pages=[Image.new('RGB',(960,1350))for j in range(2)]
    for j,at,n,data,f in parts():
        if j==40:pages[0].save('long/firstpass.jpg',quality=93)
        pts=(n*.52)/30
        b=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-ss',str(pts),'-i',f,'-filter_threads','1','-vf','scale=240:135','-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
        pages[j//40].paste(Image.frombytes('RGB',(240,135),b),((j%4)*240,(j%40//4)*135))
        if j%5==4:print('checked',j,flush=True)
    pages[1].save('long/secondpass.jpg',quality=92)
if __name__=='__main__':check()
