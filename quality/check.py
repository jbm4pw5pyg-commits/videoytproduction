"""FFmpeg and NumPy. Timestamps are review prompts, never audience predictions."""
import sys,json,subprocess as sp
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
def raw(path,opts,dtype):
    return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),*opts,'-']),dtype)
def audio(path):
    return raw(path,['-vn','-ar','16000','-ac','1','-f','f32le'],'<f4')
def band(x):
    return sosfilt(butter(3,[300,3800],btype='bandpass',fs=16000,output='sos'),x)
def db(x):
    return 10*np.log10(1e-12+np.mean(x[:len(x)//3200*3200].reshape(-1,3200)**2,axis=1))
def spans(mask,hz,minlen):
    i=np.diff(np.r_[0,mask,0])
    return [[round(a/hz,2),round(b/hz,2)] for a,b in zip(np.flatnonzero(i==1),np.flatnonzero(i==-1)) if b-a>=minlen]
def masking(v,f):
    if abs(len(v)-len(f))>1600:raise ValueError('Align the final narration and effects buses first')
    n=min(len(v),len(f))
    a,b=db(band(v[:n])),db(band(f[:n]))
    return spans((a>-38)&(b>a-10),5,1)
def inspect(path,voice=None,fx=None):
    f=raw(path,['-an','-vf','fps=30,scale=90:160','-pix_fmt','gray','-f','rawvideo'],'u1').reshape(-1,160,90)
    d=np.abs(np.diff(f[:,22:108].astype('i2'),axis=0)).mean((1,2))
    x=audio(path)
    return dict(seconds=round(len(x)/16000,3),frames=len(f),opening_motion=[round(float(i.mean()),2) for i in np.array_split(d[:90],3)],low_change_s=spans(d<1,30,30),large_changes_s=spans(d>25,30,1),quiet_s=spans(db(x)<-48,5,3),speech_overlap_s=masking(audio(voice),audio(fx)) if voice and fx else None)
if __name__=='__main__':print(json.dumps(inspect(*sys.argv[1:])))
