"""Nonmusical sound effects, original stereo spaces and narration mix."""
import numpy as np
from pathlib import Path
from scipy import signal
from scipy.io import wavfile
import subprocess,json
fs=48000
total=int(fs*52.5)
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
    # The complete George reading stays continuous. No time stretch, no speaker substitution.
    data=subprocess.check_output(['ffmpeg','-v','error','-i',str(Path(__file__).with_name('george.mp3')),'-ac','1','-ar',str(fs),'-af','highpass=f=68,acompressor=threshold=0.15:ratio=1.8:attack=6:release=130','-f','f32le','-'])
    raw=np.frombuffer(data,dtype='<f4')
    assert abs(len(raw)/fs-51.83)<.05
    i=round(.18*fs)
    raw=.61*np.tanh(raw*.118/np.std(raw)/.61)
    voice[i:i+len(raw)]=(raw*env(ramp(len(raw)/fs),.005,.074))[:,None]
    for pan in (-.79,.79):
        for at,d,lo,hi,db in [(0,8.69,57,216,-23),(0,8.64,275,1778,-33),(2.62,4.12,126,1330,-23),
           (8.34,8.2,86,548,-30),(10.5,5.7,338,1420,-29),(17.24,4.01,100,560,-26),
           (20.51,3.8,43,211,-18),(20.64,3.64,200,1793,-29),(24.32,6.42,97,589,-23),
           (26.2,3.82,478,3243,-27),(30.87,3.14,146,737,-24),(33.44,4.94,57,361,-26),
           (37.91,2.64,122,351,-28),(40.64,11.86,70,423,-21),(41.04,10.69,252,1316,-29),
           (47.59,3.73,54,211,-21),(48.91,2.14,179,1282,-23),(50.06,2.44,455,1874,-36)]:
            who(at,d,lo,hi,db,pan,True)
    whine(0,5.91,138,150,-30,.36)
    whine(2.65,3.28,243,216,-31,.19)
    whine(5.85,2.19,213,66,-28,.17)
    who(.19,.81,500,3100,-29,-.44)
    tick(.975,192,-19,.05,.22);tick(1.018,777,-26,.038,.31)
    who(2.47,.72,266,3144,-24,.26)
    for t0,d in [(2.86,1.63),(4.97,.91),(17.54,.56),(18.28,.52),(19.12,1.14)]:
        for i in range(47):
            t=ramp(.049);x=bp(t,1396,6701)*np.exp(-155*t)
            add(fx,t0+rng.random()*d,x,-32+rng.random()*6,rng.uniform(-.79,.79))
    for j,a in enumerate((5.85,7.01,8.14,8.38)):
        sub(a,.64,-15 if j==0 else -22)
        tick(a+.02,128,-21,.12,.43-j*.22)
        who(a-.05,.36,165,2080,-20,.24)
    who(9.44,.39,196,2308,-28,-.48)
    for a in (9.56,9.72,10.27,10.42):tick(a,63,-21,.088)
    who(10.52,.83,90,1206,-19,-.36)
    who(13.39,1.35,61,960,-20,.21)
    who(16.55,1.7,144,1776,-19,.24)
    tick(17.52,1082,-26,.126,.42)
    sub(20.59,1.55,-15,-.1)
    for i in range(84):tick(20.68+rng.random()*2.9,rng.uniform(288,2121),rng.uniform(-46,-29),rng.uniform(.013,.072),rng.uniform(-.84,.84))
    who(24.16,.9,136,2518,-17)
    whine(24.57,1.67,213,483,-27,.07)
    for i in range(62):
        tick(26.13+rng.random()*3.89,rng.uniform(940,2704),rng.uniform(-44,-29),.014,rng.uniform(-.84,.84))
    who(30.54,.97,54,601,-19,-.3)
    who(33.12,.99,126,1196,-23,.35)
    for j in range(14):tick(36.53+rng.uniform(.04,.77),rng.uniform(649,3258),-28-j*.74,.051,rng.uniform(-.64,.64))
    sub(36.8,.76,-22)
    for i in range(21):tick(38.02+.094*i,430,-31,.027,-.37)
    whine(37.94,2.13,375,130,-34,-.16)
    tick(40.65,219,-20,.093);sub(41.49,1.29,-18);who(41.04,1.57,112,1140,-20,.21)
    for i in range(4):
        whine([40.96,42.22,42.75,43.06][i],3.05-i*.42,85,198+9*i,-31,(-1)**i*.46)
        tick([41.62,42.86,43.27,43.51][i],290,-25,.06,(-1)**i*.29)
    tick(45.21,390,-20,.06,-.2);whine(44.91,1.58,197,81,-31,-.27)
    whine(46.05,4.13,176,143,-27,.6);who(47.12,1.8,74,813,-18,-.21)
    sub(48.9,.77,-14,-.2);tick(48.91,97,-15,.08,-.32)
    whine(48.91,.28,739,246,-23,-.33);who(48.85,.47,510,3120,-19,-.27)
    tick(49.61,94,-20,.09,.19)
    for i in range(6):tick(49.15+i*.273,105,-29,.072,.15)
    who(50.68,.91,452,1980,-26,-.1);tick(51.29,168,-29,.061,-.14)
    room*=.68*env(ramp(52.5),.06,.59)[:,None]
    fx*=.79*env(ramp(52.5),.02,.37)[:,None]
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
