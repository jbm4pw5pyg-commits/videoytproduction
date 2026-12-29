from pathlib import Path
import subprocess,sys,json
sys.path.insert(0,'.')
from long.plan import out, N
from mixdown import met
D=Path('long')
def run(name):
    short=name=='Short'
    dims=[(1920,1080),(1080,1920)][short]
    f=out/(name+'.mp4')
    if not short and (D/'s08965.mp4').is_file():
        from long.reorder import arrange
        arrange()
    cmd=['ffmpeg','-v','error','-y']
    if short:cmd+=['-i',D/'vertical.mp4']
    else:cmd+=['-f','concat','-safe','0','-i','long/cuts.txt']
    cmd+=['-i',D/(name+'.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','224k','-ac','2','-ar','48000','-movflags','+faststart','-metadata:s:a:0','language=eng','-metadata','title='+('The Alcatraz Guard Who Broke a Fake Nose' if short else 'Four Men Planned the Alcatraz Escape. Only Three Got Out.'),f]
    subprocess.run(cmd,check=True)
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,duration,width,height,pix_fmt,channels,sample_rate,r_frame_rate,nb_frames,color_space','-of','json',f]))
    v,a=data['streams']
    assert (v['width'],v['height'])==dims and v['r_frame_rate']=='30/1' and v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
    assert a['channels']==2 and a['codec_name']=='aac' and a['sample_rate']=='48000'
    assert int(v['nb_frames'])==(3037 if short else N) and abs(float(a['duration'])-float(v['duration']))<.03
    assert (60<=float(v['duration'])<=120) if short else (float(v['duration'])>=420)
    pts=sorted(float(s.strip().split(b',')[0]) for s in subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time','-of','csv=p=0',f]).splitlines() if s.strip())
    assert max(abs(p-idx/30) for idx,p in enumerate(pts))<.0001
    print(name,data,flush=True)
    stats=met(f)
    data['stats']={k:x for k,x in stats.items() if k.startswith('input_')}
    data['bytes']=f.stat().st_size
    print(name,stats,flush=True)
    subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',f,'-map','0:v','-map','0:a','-f','null','-'],check=True)
    data['decode']='ok'
    (D/(name+'.json')).write_text(json.dumps(data,indent=2))
    assert -18<=float(stats['input_i'])<=-14 and float(stats['input_tp'])<=-1
if __name__=='__main__':run(sys.argv[1])
