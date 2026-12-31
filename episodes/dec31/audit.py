from pathlib import Path
import hashlib,json,re
from PIL import Image
for film in json.load(open('stories.json')):
    name=film['name']
    meta=json.load(open(name+'-info.json'))
    v,a=meta['streams']
    mix=json.load(open(name+'-loud.json'))
    duration=float(meta['format']['duration'])
    assert 60<=duration<=120
    assert (v['width'],v['height'],v['codec_name'],v['avg_frame_rate'])==(1080,1920,'h264','30/1')
    assert (a['codec_name'],a['channels'],int(a['sample_rate']))==('aac',2,48000)
    assert abs(float(a['duration'])-float(v['duration']))<.10
    assert -18<=float(mix['input_i'])<=-14 and float(mix['input_tp'])<=-1
    w=json.load(open(name+'-words.json'))
    assert [z[0] for z in w]==' '.join(film['script']).split()
    assert all(x[2]<=y[1]+.001 for x,y in zip(w,w[1:]))
    folder=Path('../../exports/Dec31')
    assert Image.open(folder/(name+'.jpg')).size==(1080,1920)
    cues=(folder/(name+'.en.srt')).read_text().strip().split('\n\n')
    assert ' '.join(x.splitlines()[2] for x in cues).split()==[x[0] for x in w]
    def seconds(x):
        h,m,s,ms=map(int,re.split('[:,]',x))
        return 3600*h+60*m+s+.001*ms
    pairs=[[seconds(x) for x in cue.splitlines()[1].split(' --> ')] for cue in cues]
    assert all(a<b for a,b in pairs) and all(t[1]<=u[0]+.001 for t,u in zip(pairs,pairs[1:]))
    assert pairs[-1][-1] <= int(v['nb_frames'])/30-.794
    print(name,len(w),len(cues),duration,v['nb_frames'],mix['input_i'],mix['input_tp'],hashlib.sha256((folder/(name+'.mp4')).read_bytes()).hexdigest())
