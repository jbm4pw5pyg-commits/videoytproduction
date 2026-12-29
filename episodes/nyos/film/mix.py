"""Recreate approved opening buses, then edit the complete voice and original Foley."""
from base import *
from scipy import signal
from scipy.io import wavfile
import numpy as np
import audio, tempfile

def master(out):
    rng=np.random.default_rng(551876)
    out.mkdir(exist_ok=True,parents=True)
    total=SECONDS*RATE
    voice,room,fx=[np.zeros((total,2),np.float32) for i in range(3)]
    def ramp(d):return np.arange(round(d*RATE))/RATE
    def env(t,a,b):return np.minimum(1,t/a)*np.minimum(1,(t[-1]-t)/b)
    def noise(t,lo,hi):
        return signal.sosfilt(signal.butter(2,[lo,hi],fs=RATE,btype='bandpass',output='sos'),rng.normal(size=len(t)))
    def add(dest,at,samples,db,pan):
        i=round(RATE*at)
        a=samples[:total-i]
        a=a*10**(db/20)/max(1e-8,np.max(np.abs(a)))
        dest[i:i+len(a)]+=a[:,None]*np.sqrt([1-pan,1+pan])
    def whoosh(start,d,lo,hi,db,pan,bed=False):
        x=ramp(d)
        fade=env(x,.14*d,.25*d) if bed else np.sin(np.pi*x/d)**2
        fade*=.87+.09*np.sin(7*x+pan)+.04*np.cos(23*x)
        add(room if bed else fx,start,noise(x,lo,hi)*fade,db,pan)
    def hit(start,f,db,decay,pan=0):
        x=ramp(7*decay)
        a=sum(np.sin(2*np.pi*x*h*f)*np.exp(-x*h**.58/decay)/h for h in (1,1.93,2.77,4.52))
        a+=noise(x,400,6200)*np.exp(-x/.008)
        add(fx,start,a*env(x,.001,.006),db,pan)
    def bubbles(start,d,n,db,f,pan):
        for i in range(n):
            x=ramp(.12)
            a=np.sin(2*np.pi*rng.uniform(.52,2.1)*f*(x+3.8*x*x))*np.exp(-x/.015)*env(x,.001,.003)
            add(fx,start+rng.uniform(0,d),a,db+rng.uniform(-12,0),pan+rng.uniform(-.56,.56))

    with tempfile.TemporaryDirectory() as work:
        a=Path(work)
        audio.mixdown(a)
        for dest,bus in ((voice,'narration'),(room,'ambience'),(fx,'foley')):
            dest[:8*RATE]=wavfile.read(a/(bus+'.wav'))[1]
        opening=wavfile.read(a/'master.wav')[1]
    raw=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(HERE.parent/'voice'/'george.mp3'),
            '-ac','1','-ar',str(RATE),'-af','highpass=f=72,acompressor=threshold=0.16:ratio=2.3:attack=4:release=100',
            '-f','f32le','-']),dtype='<f4')
    for a,b,off in ((5.901,34.21,2.10),(34.28,44.60,2.56)):
        clip=raw[round(a*RATE):round(b*RATE)]
        i=round((a+off)*RATE)
        voice[i:i+len(clip)]=(clip*1.72*env(np.arange(len(clip))/RATE,.012,.06))[:,None]
    for side in (-.68,.7):
        for start,d,lo,hi,db in [(8,6.45,86,530,-26),(8,3.8,580,3850,-37),(11.3,3.3,130,2800,-26),
            (14.2,13.4,44,260,-25),(14.3,12.7,381,961,-38),(26.92,4.42,50,487,-23),
            (29,4.88,188,1210,-31),(31.27,5.51,55,218,-32),(36.82,11.18,98,622,-27),
            (36.91,10.95,850,3760,-38),(40.29,3.29,160,3580,-23)]:
            whoosh(start,d,lo,hi,db,side,True)
    # Moored boat, water disturbance, release and dive.
    hit(8.47,165,-28,.17,-.55)
    for i in range(7):whoosh(8.11+.18*i,.19,220,2100,-31,-.55+i*.16)
    bubbles(9.98,1.64,70,-31,737,.15)
    for at in (11.59,27.28):
        whoosh(at-.57,1.55,36,151,-15,-.05)
        hit(at+.034,72,-14,.2)
        whoosh(at-.046,1.33,212,2674,-20,.14)
        bubbles(at+.05,1.34,108,-33,848,0)
    whoosh(14.03,.86,84,890,-18,.13)
    bubbles(14.24,.63,39,-32,416,-.13)
    for a in (15.25,15.77,16.09):whoosh(a,.43,94,455,-26,-.53)
    for a in (17.78,18.42,19.36,20.28):hit(a,70,-22,.131)
    whoosh(20.64,3.56,44,329,-22,.2)
    hit(23.86,142,-22,.12,.19)
    bubbles(23.79,1.24,29,-24,333,-.12)
    bubbles(25.24,2.19,184,-28,476,.03)
    whoosh(25.58,2.6,141,1000,-22,-.28)
    whoosh(28.55,2.82,74,273,-20,.45)
    whoosh(28.83,1.18,320,2860,-26,-.5)
    whoosh(31.3,.96,530,2860,-28,-.38)
    for tick in (31.48,32.27,33.11):
        hit(tick,58,-20,.111)
        hit(tick+.155,76,-24,.079)
    # Cut the rumble for the memorial. A wick, then the turn of a ratchet.
    whoosh(35.39,.53,370,2300,-29,-.19)
    for a in (37.21,37.78,38.52):
        hit(a,629,-20,.053,.29)
        hit(a+.053,1943,-24,.028,.33)
        whoosh(a-.17,.32,290,2850,-28,.21)
    bubbles(38.91,1.71,64,-32,289,.08)
    whoosh(38.79,1.98,53,361,-21,.27)
    bubbles(40.53,2.58,171,-36,1165,.14)
    whoosh(45.46,.83,350,2536,-26,-.33)
    hit(46.225,321,-25,.037,-.06)
    hit(46.27,856,-31,.018,.12)
    for name,bus in [('narration',voice),('ambience',room),('foley',fx)]:
        wavfile.write(out/(name+'.wav'),RATE,bus)
    combined=.83*np.tanh(1.37*(voice+room+fx)/.83)
    combined[:8*RATE]=opening
    wavfile.write(out/'master.wav',RATE,combined.astype(np.float32))
    return out/'master.wav'

