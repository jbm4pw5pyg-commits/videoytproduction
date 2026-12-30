"""Probe the muxed file including the embedded 24-frame cover. Build review strips."""
from platform30 import *
import hashlib
def run(args):return subprocess.check_output(args)
def test(n):
    k=titles[n]
    src=OUT/(k+'.mp4')
    vs=Path('.'+k+'.mp4')
    mix=Path('.'+k+'.m4a')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',vs,'-i',mix,'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',src],check=True)
    stats=json.loads(run(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,codec_type,width,height,nb_frames,duration,r_frame_rate,channels,sample_rate,pix_fmt','-of','json',src]))
    v,a=stats['streams']
    assert v['codec_name']=='h264' and a['codec_name']=='aac'
    assert (v['width'],v['height'],v['r_frame_rate'],v['pix_fmt'])==(1080,1920,'30/1','yuv420p')
    assert (a['sample_rate'],a['channels'])==('48000',2)
    assert int(v['nb_frames'])==END[n]+COVER
    assert 60<=float(stats['format']['duration'])<=120 and abs(float(a['duration'])-float(v['duration']))<.03
    assert src.stat().st_size<100*1024**2
    raw=json.loads(Path(('' if n==2 else k+'-')+'words.json').read_text())
    assert all(0<=w[1]<w[2]<END[n]/30-LEAD for w in raw)
    srt=(OUT/(k+'.en.srt')).read_text().strip().split('\n\n')
    assert ' '.join(x.split('\n')[2] for x in srt)==' '.join(json.load(open('stories.json'))[n]['script'].split())
    stats.update(spoken_words=len(raw),cues=len(srt),cover_s=round(END[n]/30,4),sha256=hashlib.sha256(src.read_bytes()).hexdigest())
    proc=subprocess.run(['ffmpeg','-nostats','-hide_banner','-xerror','-i',src,'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=8:print_format=json','-f','null','-'],capture_output=True,check=True)
    block=proc.stderr.decode()
    stats['mix']={k:v for k,v in json.loads(block[block.rfind('{'):block.rfind('}')+1]).items() if k.startswith('input_')}
    assert float(stats['mix']['input_tp'])<-.5
    start=time.monotonic()
    p=subprocess.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-i',src,'-an','-filter_threads','1','-vf','scale=144:256','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    card=Image.new('RGB',(144*8,256*6),'#050713')
    indices={round(i):m for m,i in enumerate(np.linspace(5,END[n]-10,47))};indices[END[n]+12]=47
    low=300;freeze=seq=0;last=None
    for i in range(END[n]+COVER):
        frame=p.stdout.read(144*256*3)
        f=np.frombuffer(frame,np.uint8).reshape((256,144,3))
        if last is not None and i<END[n]:
            delta=np.mean(np.abs(last.astype('i2')-f))
            seq=seq+1 if delta<.023 else 0
            freeze=max(freeze,seq)
        low=min(low,f.mean())
        last=f
        if i in indices:
            j=indices[i]
            card.paste(Image.frombytes('RGB',(144,256),frame),((j%8)*144,(j//8)*256))
    assert p.stdout.read()==b'' and p.wait()==0
    assert low>3.5
    stats.update(min_mean=round(low,3),longest_near_static_frames=freeze,full_decode=True)
    card.save('.'+k+'-review.jpg',quality=92)
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vn','-ar','24000','-ac','1','-b:a','64k','.'+k+'-review.mp3'],check=True)
    Path(k+'-QA.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(k,stats['format'],stats['mix'],freeze,flush=True)
if __name__=='__main__':test(int(sys.argv[1]))
