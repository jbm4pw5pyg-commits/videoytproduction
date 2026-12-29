"""Conform the whole film to the original edit, with no paid speech or mixed-in old voice."""
import os, json, subprocess, re
import numpy as np
from pathlib import Path
from scipy import signal
from scipy.io import wavfile
from alcatraz import rock,ROOT,SR,cues
from studio import stamp,mp3
from textwrap import wrap
os.chdir(rock)
from long import sound
from mixdown import met, R
out=ROOT.parent/'exports'/'Alcatraz-Atlas'
out.mkdir(exist_ok=True)
takes=ROOT/'.takes'
src=out.parent/'Alcatraz-Extended'/'Alcatraz.mp4'
def cmd(*args):
    subprocess.run(['ffmpeg','-hide_banner','-v','error','-y',*args],check=True)
def stretch(x,rate):
    if rate<=1.002:return x
    # Extra tail protects the end of the last consonant through FFmpeg's WSOLA filter.
    sample=np.pad(x,(0,4200)).astype('<f4')
    raw=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-',
        '-af',f'atempo={rate:.7f}','-f','f32le','-'],input=sample.tobytes(),capture_output=True,check=True)
    y=np.frombuffer(raw.stdout,'<f4')
    return y[:np.flatnonzero(abs(y)>.002)[-1]+800]
def assemble():
    rows=list(cues())
    assert len(rows)==len(list(takes.glob('[0-9][0-9][0-9].wav')))
    subtitles=[];meta=[]
    track=np.zeros(R*432,'f')
    last=0
    for i,(start,end,txt) in enumerate(rows):
        sr,x=wavfile.read(takes/f'{i:03}.wav')
        assert sr==SR
        x=signal.sosfilt(signal.butter(2,62,fs=sr,btype='highpass',output='sos'),x/32768.)
        dur=len(x)/sr
        nxt=rows[i+1][0] if i+1<len(rows) else 430.22
        anchor= max(last+.13, start+min(.33,max(0,(end-start-dur)*.24)))
        limit=nxt-.15
        if anchor+dur>limit:
            anchor=max(last+.14,start-min(.15,anchor+dur-limit))
        rate=max(1,dur/(limit-anchor))
        y=stretch(x,rate)
        y=signal.resample_poly(y,2,1).astype('f')
        y=np.tanh(y*min(.146/np.sqrt(np.mean(y*y)),3.3)*1.12)*.88
        y[-200:]*=np.linspace(1,0,200)
        a=round(anchor*R)
        endtime=(a+len(y))/R
        assert last+.09<=anchor and endtime<=nxt-.025 and rate<=1.23,(i,rate,anchor,endtime,nxt)
        track[a:a+len(y)]=y
        meta.append(dict(i=i,at=round(anchor,3),to=round(endtime,3),fit=round(rate,3),gap=round(anchor-last,3),line=txt))
        subtitles.append(f'{i+1}\n{stamp(anchor)} --> {stamp(endtime)}\n'+'\n'.join(wrap(txt,51))+'\n')
        last=endtime
    print('events',len(rows),'max fit',max(v['fit'] for v in meta),'max gap',max(v['gap'] for v in meta),flush=True)
    (out/'Timeline.json').write_text(json.dumps(meta,indent=2))
    (out/'Alcatraz-Atlas.en.srt').write_text('\n'.join(subtitles))
    (out/'Alcatraz-Atlas.txt').write_text('\n'.join(row[2] for row in rows))
    wavfile.write(out/'Atlas.wav',R,(track*32760).astype('<i2'))
    cmd('-i',out/'Atlas.wav','-b:a','160k',out/'Atlas.mp3')
    return track
def mix():
    track=assemble()
    sound.cue('Atlas',False,track)
def export():
    mixpath=rock/'long'/'Atlas.wav'
    stats=met(mixpath)
    gain=min(-16-float(stats['input_i']),-1.6-float(stats['input_tp']))
    file=out/'Alcatraz-Atlas.mp4'
    cmd('-i',src,'-i',mixpath,'-map','0:v:0','-map','1:a:0','-c:v','copy','-af',f'volume={gain}dB',
        '-c:a','aac','-b:a','224k','-movflags','+faststart','-metadata:s:a:0','language=eng',file)
    dat=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,duration,width,height,pix_fmt,channels,sample_rate,r_frame_rate,nb_frames','-of','json',file]))
    v,a=dat['streams']
    assert (v['width'],v['height'],v['r_frame_rate'],v['nb_frames'],v['codec_name'])==(1920,1080,'30/1','12960','h264')
    assert a['channels']==2 and a['sample_rate']=='48000' and a['codec_name']=='aac' and abs(float(a['duration'])-432)<.03
    cmd('-xerror','-threads','2','-i',file,'-map','0:v','-map','0:a','-f','null','-')
    loud=met(file)
    dat.update(audio={k:v for k,v in loud.items() if k.startswith('input_')},decoded=True)
    print(dat,flush=True)
    (out/'QA.json').write_text(json.dumps(dat,indent=2))
    assert -18<=float(loud['input_i'])<=-14 and float(loud['input_tp'])<=-1
if __name__=='__main__':
    import sys
    if 'export' not in sys.argv:mix()
    export()
