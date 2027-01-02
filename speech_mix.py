"""Offline narration-first mixing. Input floats, peaks relative to full scale."""
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d

def mix(voice, effects, rate):
    v=np.asarray(voice,dtype=float).reshape(-1)
    fx=np.asarray(effects,dtype=float)
    if fx.ndim==1: fx=fx[:,None]
    if len(v)!=len(fx) or not len(v) or not np.isfinite(v).all() or not np.isfinite(fx).all():
        raise ValueError("Check stem lengths and samples")
    def rms(x):
        return np.sqrt(np.maximum(0,uniform_filter1d(x*x,int(rate*.08))))
    speech=rms(v)
    loud=rms(abs(fx).max(axis=1))
    activity=np.clip((speech-.002)/.015,0,1)
    target=np.minimum(.065,np.maximum(.004,speech*.23))
    gain=np.minimum(1, .055/np.maximum(loud,1e-8))
    gain=np.minimum(gain,1-activity*(1-np.minimum(.56,target/np.maximum(loud,1e-8))))
    # Look ahead and release gradually to avoid pumping between syllables.
    depth=maximum_filter1d(1-gain,int(.18*rate),origin=int(.055*rate))
    depth=uniform_filter1d(depth,int(.05*rate))
    out=v[:,None]+fx*(1-depth[:,None])
    return out*(.8/max(.8,abs(out).max()))
