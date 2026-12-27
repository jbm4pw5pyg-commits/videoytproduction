"""Nonmusical sound effects, original stereo spaces and narration mix."""
import numpy as np
from pathlib import Path
from scipy import signal
from scipy.io import wavfile
import subprocess,json
fs=48000
total=fs*52
def meter(path):
    s=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(path),'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=8:print_format=json','-f','null','-'],capture_output=True,check=True,text=True)
    return json.loads(s.stderr[s.stderr.rfind('{'):s.stderr.rfind('}')+1])
def make(out):
    rng=np.random.default_rng(6259)
    out.mkdir(exist_ok=True,parents=True)
    voice,room,fx=[np.zeros((total,2),np.float32) for i in range(3)]
    def ramp(d):return np.arange(round(d*fs))/fs
    def env(t,a,b):return np.minimum(1,t/a)*np.minimum(1,(t[-1]-t)/b)
    def bp(t,lo,hi):return signal.sosfilt(signal.butter(2,[lo,hi],fs=fs,btype='bandpass',output='sos'),rng.normal(size=len(t)))
    def add(dest,at,samples,db,pan):
        i=round(fs*at)
        a=samples[:total-i]
        a=a*10**(db/20)/max(1e-8,np.max(np.abs(a)))
        dest[i:i+len(a)]+=a[:,None]*np.sqrt([1-pan,1+pan])
    def who(at,d,lo,hi,db,pan=0,bed=False):
        t=ramp(d)
        fade=env(t,.1*d,.22*d) if bed else np.sin(np.pi*t/d)**2
        add(room if bed else fx,at,bp(t,lo,hi)*fade*(.88+.12*np.sin(9*t+pan)),db,pan)
    def tick(at,f,db,decay=.04,pan=0):
        t=ramp(6*decay)
        a=sum(np.sin(2*np.pi*t*h*f)*np.exp(-t*h**.58/decay)/h for h in (1,1.93,2.77,4.52))
        a+=bp(t,410,5800)*np.exp(-t/.008)
        add(fx,at,a*env(t,.001,.006),db,pan)
    def sub(at,d,db,pan=0):
        t=ramp(d)
        a=signal.chirp(t,119,d,30,method='logarithmic')*np.exp(-t*3/d)
        add(fx,at,(a+bp(t,42,128)*5)*env(t,.021,d*.5),db,pan)
    def whine(at,d,start,end,db,pan):
        t=ramp(d)
        hz=np.linspace(start,end,len(t))+.36*np.sin(22*t)+1.2*np.sin(t*5)
        p=np.cumsum(hz)*2*np.pi/fs
        a=.49*np.sin(p)+.31*np.sin(p*1.028)+.19*np.sin(2.42*p)+.14*np.sin(5.77*p)
        add(room,at,a*env(t,.095*d,.18*d),db,pan)
    # Match the two acts using independent short-term dynamics.
    rate,raw=wavfile.read(Path(__file__).with_name('voice.wav'))
    assert rate==fs and len(raw)==total
    raw=signal.sosfilt(signal.butter(2,75,fs=fs,btype='high',output='sos'),raw.mean(1)/32768.)
    for a,b in [(0,10.48),(10.48,16.0),(16,22.9),(22.9,29),(29,36.53),(36.53,42),(42,46.6),(46.6,52)]:
        i,j=round(a*fs),round(b*fs)
        clip=raw[i:j]
        lev=np.sqrt(np.mean(clip**2))
        clip=.48*np.tanh(clip*.119/lev/.48)
        voice[i:j,:]=(clip*env(np.arange(len(clip))/fs,.026,.057))[:,None]
    for pan in (-.79,.79):
        for at,d,lo,hi,db in [(0,8.52,57,216,-23),(0,8.64,275,1778,-33),(2.3,4.5,126,1330,-23),
           (8.34,8.2,86,548,-30),(10.5,5.7,338,1420,-29),(15.94,4.01,100,560,-26),
           (19.57,3.8,43,211,-18),(19.65,3.64,200,1793,-29),(22.85,6.42,97,589,-23),
           (24.3,3.74,478,3243,-27),(28.77,3.14,146,737,-24),(31.64,4.94,57,361,-26),
           (36.33,2.64,122,351,-28),(38.9,13,70,423,-21),(39.52,10.69,252,1316,-29),
           (46.66,3.73,54,211,-21),(47.86,2.14,179,1282,-23),(49.68,2.31,455,1874,-36)]:
            who(at,d,lo,hi,db,pan,True)
    whine(0,5.57,138,150,-30,.36)
    whine(2.37,3.25,243,216,-31,.19)
    whine(5.46,2.19,213,66,-28,.17)
    who(.19,.81,500,3100,-29,-.44)
    tick(.975,192,-19,.05,.22);tick(1.018,777,-26,.038,.31)
    who(2.12,.72,266,3144,-24,.26)
    for t0,d in [(2.86,1.63),(4.79,.66),(16.21,.56),(17.16,.52),(18.33,1.14)]:
        for i in range(47):
            t=ramp(.049);x=bp(t,1396,6701)*np.exp(-155*t)
            add(fx,t0+rng.random()*d,x,-32+rng.random()*6,rng.uniform(-.79,.79))
    for j,a in enumerate((5.42,6.81,8.22,8.42)):
        sub(a,.64,-15 if j==0 else -22)
        tick(a+.02,128,-21,.12,.43-j*.22)
        who(a-.05,.36,165,2080,-20,.24)
    who(8.61,.39,196,2308,-28,-.48)
    for a in (9.08,9.24,9.94,10.09):tick(a,63,-21,.088)
    who(10.39,.83,90,1206,-19,-.36)
    who(12.12,1.35,61,960,-20,.21)
    who(15.27,1.7,144,1776,-19,.24)
    tick(16.24,1082,-26,.126,.42)
    sub(19.72,1.55,-15,-.1)
    for i in range(84):tick(19.77+rng.random()*2.9,rng.uniform(288,2121),rng.uniform(-46,-29),rng.uniform(.013,.072),rng.uniform(-.84,.84))
    who(22.54,.9,136,2518,-17)
    whine(22.83,1.67,213,483,-27,.07)
    for i in range(62):
        tick(24.23+rng.random()*3.89,rng.uniform(940,2704),rng.uniform(-44,-29),.014,rng.uniform(-.84,.84))
    who(28.42,.97,54,601,-19,-.3)
    who(31.3,.99,126,1196,-23,.35)
    for j in range(14):tick(34.85+rng.uniform(.04,.77),rng.uniform(649,3258),-28-j*.74,.051,rng.uniform(-.64,.64))
    sub(35,.76,-22)
    for i in range(21):tick(36.53+.102*i,430,-31,.027,-.37)
    whine(36.44,2.41,375,130,-34,-.16)
    tick(39.19,219,-20,.093);sub(39.72,1.29,-18);who(39.26,1.57,112,1140,-20,.21)
    for i in range(4):
        whine([39.14,40.5,40.99,41.28][i],3.05-i*.42,85,198+9*i,-31,(-1)**i*.46)
        tick([39.78,40.97,41.43,41.66][i],290,-25,.06,(-1)**i*.29)
    tick(42.89,390,-20,.06,-.2);whine(42.68,1.58,197,81,-31,-.27)
    whine(44.51,4.13,176,143,-27,.6);who(45.75,1.8,74,813,-18,-.21)
    sub(47.83,.77,-14,-.2);tick(47.84,97,-15,.08,-.32)
    whine(47.84,.28,739,246,-23,-.33);who(47.8,.47,510,3120,-19,-.27)
    tick(48.49,94,-20,.09,.19)
    for i in range(6):tick(48.07+i*.273,105,-29,.072,.15)
    who(50.14,.91,452,1980,-26,-.1);tick(50.78,168,-29,.061,-.14)
    room*=.79*env(ramp(52),.06,.59)[:,None]
    fx*=.85*env(ramp(52),.02,.37)[:,None]
    for a,bus in zip(('narration','ambience','foley'),(voice,room,fx)):
        wavfile.write(out/(a+'.wav'),fs,bus)
    full=voice+room+fx
    master=out/'master.wav'
    wavfile.write(master,fs,full)
    data=meter(master)
    shift=min(-15.9-float(data['input_i']),-1.6-float(data['input_tp']))
    wavfile.write(master,fs,full*10**(shift/20))
    print('pre gain',data,'change dB',shift)
if __name__=='__main__':
    import sys
    make(Path(sys.argv[1]))
