from edit import *
import subprocess,json,sys,hashlib
from mixdown import met
from PIL import Image
for stem in sys.argv[1:]:
    f=out/(stem+'.mp4')
    short=stem=='Short'
    dims=[(1920,1080),(1080,1920)][short]
    p=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,duration,width,height,pix_fmt,channels,sample_rate,r_frame_rate,nb_frames,color_space','-of','json',f]))
    v,a=p['streams']
    assert (v['width'],v['height'])==dims and v['r_frame_rate']=='30/1' and v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
    assert a['channels']==2 and a['codec_name']=='aac' and a['sample_rate']=='48000'
    assert int(v['nb_frames'])==round(duration(short)*30) and abs(float(a['duration'])-float(v['duration']))<.03
    cuts=list(lines(short))
    assert all(0<=s<e<=duration(short) and (not i or round(s,3)>=round(cuts[i-1][1],3)) for i,(s,e,p_) in enumerate(cuts))
    assert (out/(stem+'.jpg')).stat().st_size<2000000 and Image.open(out/(stem+'.jpg')).size==dims
    subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',f,'-map','0:v','-map','0:a','-f','null','-'],check=True)
    stats=met(f)
    p['full_decode']='ok'
    p['audio']={k:x for k,x in stats.items() if k.startswith('input_')}
    p['bytes']=f.stat().st_size
    p['subtitles']=len(cuts)
    p['sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
    print(p,flush=True)
    Path(stem+'.json').write_text(json.dumps(p,indent=2))
    assert -18<=float(stats['input_i'])<=-14 and float(stats['input_tp'])<=-1
