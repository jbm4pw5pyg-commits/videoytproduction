import subprocess,json,sys,hashlib
from pathlib import Path
from PIL import Image
import numpy as np
from production import OUT, names
from time import monotonic
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ref=OUT.parent/'nyos-v4-portrait-review.mp4'
assert sha(ref)=='ab26d9f6d50c991da9af92866f0b75f9eb6e8bcf863c4974b39bc6bc123d4065'
checks={}
for i,name in enumerate(names):
    path=OUT/(name+'-Test.mp4')
    stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,codec_type,duration,width,height,r_frame_rate,nb_frames,pix_fmt','-of','json',path]))['streams']
    assert len(stream)==1
    v=stream[0]
    assert (v['codec_name'],v['r_frame_rate'],v['nb_frames'],v['width'],v['height'],v['pix_fmt'])==('h264','30/1','168',1080,1920,'yuv420p')
    assert abs(float(v['duration'])-5.6)<.001
    # Decode in real time. Record analytical deltas and exact 30 fps contact frames for inspection.
    clock=monotonic()
    p=subprocess.Popen(['ffmpeg','-v','error','-xerror','-re','-threads','2','-i',path,'-an','-vf','scale=216:384','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    a=[]
    for f in range(168):
        b=p.stdout.read(216*384*3)
        a.append(np.frombuffer(b,dtype='uint8').reshape(384,216,3))
    assert p.stdout.read()==b'' and p.wait()==0
    a=np.stack(a)
    assert a.mean((1,2,3)).min()>6
    elapsed=monotonic()-clock
    delta=abs(np.diff(a.astype(np.int16),axis=0)).mean((1,2,3))
    frame,y,x,wh=[(19,153,88,78),(88,184,56,104),(50,119,50,110)][i]
    sheet=np.vstack([np.hstack([a[j,y:y+wh,x:x+wh] for j in range(lo,lo+6)]) for lo in range(frame,frame+30,6)])
    Image.fromarray(sheet).save('.'+name+'-contacts.png')
    image=OUT/(name+'.jpg')
    assert Image.open(image).size==(1080,1920)
    checks[name]=dict(video=v,media_sha256=sha(path),cover_sha256=sha(image),realtime_decode_seconds=round(elapsed,2),successive_frame_mad_min=round(float(delta.min()),4),frame_checks=[frame,frame+29],status='silent motion study only',eligible_for_publication=False)
    print(name,checks[name],flush=True)
Path('technical.json').write_text(json.dumps(checks,indent=2)+'\n')
