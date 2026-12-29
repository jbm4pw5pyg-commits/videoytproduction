from PIL import Image,ImageDraw
from plan import out,plan,N
import sys,subprocess
from pathlib import Path
import numpy as np
def check(name):
    portrait=name=='Short'
    w,h=(126,224) if portrait else (224,126)
    ts=[.3,1.9,3.2,5.72,7.85,9.3,10.2,13.63,15.42,16.79,19.5,23.5,25,27,29.3,31.2,33.2,36.1,38.85,41.26,43.56,46.56,48.76,50.35,52.47,55.8,58.4,60,62.77,64.64,66.8,68.52,70.6,72.8,74.9,77.4,79.8,81.7,83.5,85,87.6,90.23,91.85,93.04,94.9,96.32,98.8,100.68] if portrait else [(a+round(n*.49))/30 for a,n,k,item in plan()]
    indices={round(t*30):j for j,t in enumerate(ts)}
    cols=8 if portrait else 5
    rows=6 if portrait else 8
    pages=[Image.new('RGB',(cols*w,rows*h)) for j in range((len(ts)+cols*rows-1)//(cols*rows))]
    v=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(out/(name+'.mp4')),'-filter_threads','1','-vf',f'scale={w}:{h}:flags=fast_bilinear','-pix_fmt','rgb24','-an','-f','rawvideo','-'],stdout=subprocess.PIPE)
    j=0;changes=[];black=[]
    while True:
        b=v.stdout.read(w*h*3)
        if not b:break
        d=np.frombuffer(b,dtype='uint8').astype('int16')
        if j:changes.append(float(abs(d-last).mean()))
        if d.mean()<4:black.append(j)
        last=d
        if j in indices:
            pg,tile=divmod(indices[j],cols*rows)
            f=Image.frombytes('RGB',(w,h),b);pages[pg].paste(f,(tile%cols*w,tile//cols*h))
        j+=1
    assert v.wait()==0 and j==(3037 if portrait else N)
    for i,pg in enumerate(pages):pg.save('long/'+name+str(i)+'.jpg',quality=93)
    from itertools import groupby
    quiet=[list(g) for k,g in groupby(range(len(changes)),key=lambda i:changes[i]<.023)if k]
    print('Frames',j,'black',black[:6],'holds > 1 s',[(round(g[0]/30,2),round(len(g)/30,2))for g in quiet if len(g)>=30])
if __name__=='__main__':check(sys.argv[1])
