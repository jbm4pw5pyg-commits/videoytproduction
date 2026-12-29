from edit import *
import subprocess,numpy as np
from PIL import Image,ImageDraw
from check import main
def review(name):
    isshort=name=='Short'
    w,h=(126,224) if isshort else (240,135)
    k=6 if isshort else 4
    times=list(range(43)) if isshort else [0.2,1.9]+main+[6.6,7.77,12.99,13.4,16.3,25.9,28.2,38.3,42.7,44.5,49.5,51.25,61.61,64.12,68.2,73.43,76.1,82.95,84.83,87.6,91.19,92.0,98.4,101.5,105.5,111.1,116.7,125.45,126.73]
    req=sorted(set(int(30*t) for t in times))
    sheetsize=k*(8 if isshort else 10)
    pages=[Image.new('RGB',(k*w,(sheetsize//k)*h)) for j in range((len(req)+sheetsize-1)//sheetsize)]
    p=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(out/(name+'.mp4')),'-filter_threads','1','-vf',f'scale={w}:{h}:flags=fast_bilinear','-pix_fmt','rgb24','-an','-f','rawvideo','-'],stdout=subprocess.PIPE)
    j=0;last=None;deltas=[]
    while True:
        raw=p.stdout.read(w*h*3)
        if not raw:break
        im=np.frombuffer(raw,'u1').astype('int16')
        if j: deltas.append(float(np.abs(im-last).mean()))
        last=im
        if j in req:
            page,slot=divmod(req.index(j),sheetsize)
            f=Image.frombytes('RGB',(w,h),raw)
            ImageDraw.Draw(f).text((4,2),str(round(j/30,1)),'white',stroke_width=1,stroke_fill='black')
            pages[page].paste(f,(slot%k*w,slot//k*h))
        j+=1
    assert p.wait()==0 and j==round(30*duration(isshort))
    for i,pg in enumerate(pages):pg.save(name+str(i)+'.jpg',quality=92)
    print(name,len(deltas)+1,'largest interframe deltas',[(round((i+1)/30,2),round(deltas[i],1)) for i in np.argsort(deltas)[-12:]])
    from itertools import groupby
    quiet=[list(g) for k,g in groupby(range(len(deltas)),key=lambda i:deltas[i]<0.025) if k]
    print('held longer than 0.5s',[(round(g[0]/30,2),round(len(g)/30,2))for g in quiet if len(g)>=15])
if __name__=='__main__':review('Alcatraz')
