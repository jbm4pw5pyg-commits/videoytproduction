"""Nyos portrait edit. Retain the approved take and create original nonmusical Foley."""
import subprocess
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile

RATE=48000
DURATION=8
LEAD=.14
SECOND=.56
ROOT=Path(__file__).resolve().parents[1]
def mixdown(out):
    out.mkdir(parents=True,exist_ok=True)
    master=out/'master.wav'
    rng=np.random.default_rng(1168)
    room,fx,voice=[np.zeros((RATE*DURATION,2)) for _ in range(3)]
    def ramp(duration):
        return np.arange(round(duration*RATE))/RATE
    def add(dest,at,samples,db,pan=0):
        i=round(RATE*at)
        a=samples[:len(dest)-i].copy()
        a*=10**(db/20)/max(1e-8,np.max(abs(a)))
        dest[i:i+len(a)]+=a[:,None]*np.sqrt([1-pan,1+pan])
    def air(t,lo,hi):
        return signal.sosfilt(signal.butter(2,[lo,hi],fs=RATE,btype='bandpass',output='sos'),rng.normal(size=len(t)))
    def swell(t,center,width):
        return np.exp(-((t-center)/width)**2)
    def fade(t,a,b):
        return np.clip(t/a,0,1)*np.clip((t[-1]-t)/b,0,1)
    def impact(when,db,pan,freq,decay):
        x=ramp(decay*7)
        hit=sum(np.sin(2*np.pi*f*x)*np.exp(-x*(j+1)**.41/decay)/(1+j) for j,f in enumerate(freq))
        hit+=air(x,430,7000)*np.exp(-x/.009)
        add(fx,when,hit*fade(x,.00055,.01),db,pan)

    # Gap after 'downhill'. No rate or pitch change.
    recording=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(ROOT/'voice'/'george.mp3'),
            '-t','5.912','-ac','1','-ar',str(RATE),'-af','highpass=f=72,acompressor=threshold=0.16:ratio=2.3:attack=4:release=100',
            '-f','f32le','-']),dtype='<f4').copy()
    for start,end,offset in ((0,3.717,LEAD),(3.793,5.91,SECOND)):
        data=recording[round(start*RATE):round(end*RATE)]
        i=round((start+offset)*RATE)
        voice[i:i+len(data)]=(1.82*data*fade(np.arange(len(data))/RATE,.004,.046))[:,None]

    t=ramp(DURATION)
    outside=np.interp(t,[0,.82,1.31,2.1,2.36,4.16,4.39,5.33,5.63,8],[.08,.12,.43,.45,1,.96,.08,.08,.65,.88])
    for side in (-.81,.81):
        # Night air, leaf movement and distant insects enter with the open window.
        add(room,0,air(t,116,713)*fade(t,.05,.38)*(.3+outside)*(.8+.24*np.sin(2.4*t+side)),-26,side)
        add(room,0,air(t,1600,5400)*fade(t,.04,.48)*(.2+outside),-38,side)
        crickets=np.zeros(len(t))
        for i in range(13):
            at=.06+i*.62+rng.uniform(-.24,.15)
            for k in range(4):
                tt=t-at-k*.049
                crickets+=np.sin(2*np.pi*(3620+410*side+38*i)*tt+5*np.sin(91*tt))*swell(tt,.02,.011)
        add(room,0,crickets*fade(t,.08,.48)*outside,-44,side)
    # Sleeve, brass touching brass, slider's rasp, double impact.
    x=ramp(.45)
    add(fx,.066,air(x,560,2700)*swell(x,.21,.091),-27,-.28)
    impact(.45,-16,.24,[288,578,1109],.026)
    impact(.552,-17,.25,[1383,2245,3890],.033)
    impact(.618,-21,.24,[1190,2818],.021)
    x=ramp(.57)
    grain=.3+.65*np.sin(7*x)**2+.21*np.sin(98*x)
    friction=air(x,156,1630)*grain+np.sin(2*np.pi*(263*x+103*x*x)+.7*np.sin(121*x))*swell(x,.24,.13)*.27
    add(fx,.691,friction*fade(x,.112,.12),-18,.33)
    impact(1.187,-13,.48,[108,232,327,784],.079)
    impact(1.249,-19,.49,[291,668,1471],.053)
    impact(1.27,-27,.46,[1567,2750],.071)
    # Cutting between her face, the rumbling valley, then the disturbed lake.
    for at,d,v,pan in ((1.69,.29,-22,-.18),(2.02,.37,-17,.24),(4.24,.29,-20,-.27),(5.32,.42,-19,.23),(5.94,.76,-24,-.26)):
        x=ramp(d)
        add(fx,at,(air(x,120,818)+.18*air(x,720,3800))*swell(x,.49*d,.208*d),v,pan)
    for at,level in ((1.857,-19),(4.44,-17),(4.62,-23),(5.529,-15)):
        impact(at,level,0,[63,114,208],.141)
    for pan in (-.68,.74):
        add(fx,0,air(t,39,164)*swell(t,3.76,.76)*(.53+.5*outside),-16,pan)
        add(fx,0,air(t,186,1360)*swell(t,4.03,.525)*outside,-22,pan)
        add(room,0,air(t,43,186)*swell(t,6.7,1.07)*fade(t,.1,.61),-23,pan)
        add(room,0,air(t,356,2470)*swell(t,6.88,1.05)*fade(t,.1,.52),-30,pan)
    for j in range(76):
        x=ramp(.061)
        f=rng.uniform(268,1770)
        bubble=np.sin(2*np.pi*f*(x+3.8*x*x))*np.exp(-x/.009)*fade(x,.002,.006)
        add(fx,rng.uniform(5.56,7.63),bubble,rng.uniform(-44,-32),rng.uniform(-.9,.9))
    for j in range(5):
        x=ramp(.16)
        add(fx,6.06+j*.28,air(x,198,1680)*swell(x,.071,.032),-32,-.64+j*.3)
    # Short, low-level early reflections on the wooden impacts only.
    for delay,amp in ((.023,.13),(.044,.094),(.071,.058)):
        i=round(delay*RATE)
        fx[i:i+2*RATE]+=fx[:2*RATE,::-1]*amp
    for name,bus in (('narration',voice),('ambience',room),('foley',fx)):
        assert np.isfinite(bus).all() and np.max(np.abs(bus))>0
        wavfile.write(out/(name+'.wav'),RATE,bus.astype(np.float32))
    combined=voice+room+fx
    wavfile.write(master,RATE,(.83*np.tanh(1.42*combined/.83)).astype(np.float32))
    return master

