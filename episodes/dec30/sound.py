"""Generate stereo ambience and Foley using the studio's DSP approach, no music."""
from platform30 import *
from scipy import signal
from scipy.io import wavfile
def mix(n):
    sr=48000
    total=(END[n]+COVER)*1600
    size=total/sr
    rng=np.random.default_rng(99881+n)
    main=np.zeros((total,2),'f')
    env=np.zeros_like(main); fx=env.copy()
    pcm=np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',files[n],'-ar','48000','-ac','1','-f','f32le','-']),dtype='f')
    assert len(pcm)+round(sr*LEAD)<END[n]*1600
    pcm=signal.sosfilt(signal.butter(2,66,'highpass',fs=sr,output='sos'),pcm).astype('f')
    pcm=.113*pcm/np.std(pcm)
    main[round(sr*LEAD):round(sr*LEAD)+len(pcm)]=pcm[:,None]
    def add(when,x,pan,bus=fx):
        j=round((when+LEAD)*sr)
        if j<0:x=x[-j:]; j=0
        if j>=total:return
        x=x[:total-j]
        bus[j:j+len(x)]+=x[:,None]*[math.sqrt(1-pan),math.sqrt(1+pan)]
    def airy(when,dur,lo,hi,rms,pan=0,amb=False,shape=1.2):
        N=int(sr*dur)
        snd=signal.sosfilt(signal.butter(2,[lo,hi],fs=sr,btype='bandpass',output='sos'),rng.normal(size=N))
        v=np.arange(N)/N
        f=np.sin(pi*v)**shape
        if amb:f=np.minimum(1,np.minimum(v,1-v)*dur*3)*(.75+.16*np.sin(v*dur*1.52+pan)+.1*np.sin(v*dur*3.1-pan))
        add(when,(rms/np.std(snd))*snd*f,pan,env if amb else fx)
    def knock(t,hz,vol,d=.31,pan=0,sweep=0):
        v=np.arange(int(sr*d))/sr
        y=np.sin(2*pi*v*(hz+sweep*v/d))*np.exp(-6*v/d)*np.minimum(v*1200,1)
        add(t,y*vol,pan)
    def click(t,pan=0,k=1):
        knock(t,166,.054*k,.18,pan,-32)
        knock(t+.006,588,.046*k,.1,pan)
        airy(t,.044,550,6900,.031*k,pan)
    def bed(a,b,low,high,r):
        for pan in (-.77,.77):airy(a,b-a,low,high,r,pan,True)
    def water(a,b):
        bed(a,b,44,280,.011)
        bed(a,b,260,1750,.0027)
        for t in np.arange(a,b-1.42,1.81):
            pan=rng.uniform(-.6,.6)
            airy(t,1.56,77,372,.016,pan)
            airy(t+.41,1.4,610,5300,.0067,pan*.6)
    if n==2:
        for a,b in [(-.14,6.17),(51.1,size)]:
            bed(a,b,44,170,.0105)
            bed(a,b,210,740,.0023)
            for i in np.arange(a+.41,b-.25,.68):
                q=rng.uniform(230,670)
                knock(i,q,.009,.13,rng.uniform(-.73,.73),q*.48)
        bed(5.83,26.24,66,572,.009)
        bed(6.11,21.5,252,1315,.0029)
        for a in [10.33,13.89,15.95,17.92,18.75,19.29,19.64]:
            knock(a,65,.038,.99,-.42,-20)
            airy(a-.04,.45,69,838,.012,.42)
            knock(a+.09,342,.009,.69,.38,-73)
        knock(19.49,94,.12,.8,0,-39)
        for i in range(24):
            k=rng.uniform(.31,1);a=19.43+rng.exponential(.21)
            airy(a,.026+.06*k,201,3211,.025*k,rng.uniform(-.6,.6))
        bed(20.3,25.89,234,2906,.0032)
        water(25,31.9);water(31.1,40.8)
        for a in [26.7,30,32.8,34.4,36.1,38.49]:
            knock(a,119,.035,.23,-.33,18)
            airy(a,.31,380,4800,.009,.4)
        bed(40,48.5,89,842,.009)
        for j in range(15):
            t=41+j/2.28
            airy(t,.177,232,2767,.008,(-1)**j*.39)
            knock(t,112,.022,.14,.23,-26)
        bed(47.43,51.25,44,923,.004)
        airy(51.03,.86,39,237,.032,.05)
        for a in [54.27,55.55,57.95,60.24,62.76]:
            knock(a,874,.015,.69,.2,-12)
            knock(a+.21,874,.004,.8,-.4,-12)
        airy(53.8,6.5,295,439,.004,.32)
        airy(62.21,2.32,60,189,.012,-.2)
        airy(69.53,2.81,223,579,.005,.36)
        airy(78.12,3.8,71,400,.01,-.32)
    elif n==0:
        bed(-.14,size,55,563,.004)
        bed(6.9,10.43,98,1738,.005)
        bed(12.55,21.5,59,181,.004)
        for h,v in [(781,.057),(1532,.022),(2172,.017),(3563,.011)]:
            knock(6.16,h,v,1.81,.1)
            knock(6.24,h,v*.27,1.6,-.42)
        for t in [6.12,6.59,17.98,18.17,20.55,30.77,31.14]:
            click(t,.17,.9)
        for t in [21.72,22.17,22.7,23.18,28.32,28.88,29.42,36.98,37.49,38.02,38.54]:
            knock(t,115,.049,.33,.32,-21)
            airy(t,.11,120,980,.014,-.15)
        for t in [30.74,30.9,31.18]:
            knock(t,2320,.024,.22,-.33)
        airy(31.7,.45,740,4874,.009,.24)
        for t in np.arange(32.9,36.5,.4):click(t,0,.24)
        for t in [39.2,45.68,52,56.32,59.15,61.32,65.27]:
            airy(t-.25,.52,79,677,.017,.19)
            knock(t,74,.042,.55,.13,-13)
        for t in [59.43,60.12,60.23]:click(t,.24,.68)
    else:
        for a,b in [(-.14,3.2),(6.4,11.38),(22.91,31.49),(35.05,55.03),(60.03,size)]:
            bed(a,b,49,370,.0073)
            bed(a,b,615,2466,.0019)
        for t in [1.71,2.67,6.69,8.94,9.43,10.17,23.61,24.71,26.08,28.32,28.77,29.22,29.68,30.17,30.51,30.82,36.19,36.7,40.84,42.23,43.72,45.2,49.12,51.27,53.42,61.41,63.01,66.1]:
            click(t,.22,.45)
        for t in [23.38,24.45,25.23,28.02,28.51,29.49,30.23,37.94,40.81,43.8,46.2,48.6,53.43,66.11]:
            knock(t,716,.017,.31,-.23,-4)
        airy(35.39,3.46,201,442,.009,.41)
        airy(46.43,.57,56,258,.014,.33)
        airy(65.54,1.47,56,237,.015,.28)
    # Atmospheric effects and Foley are generated separately from the clean VO.
    # Reduce masking under speech. Never change spoken tempo or pitch.
    gain=signal.sosfilt(signal.butter(1,6,'lowpass',fs=sr,output='sos'),abs(main[:,0]))
    duck=(1-.39*np.clip(gain/.05,0,1))[:,None]
    base=Path('.'+titles[n])
    mix=main+(env+fx)*duck
    mix[-16500:]*=np.linspace(1,0,16500)[:,None]
    mix[:1800]*=np.linspace(0,1,1800)[:,None]
    print(n,len(mix)/sr, 'peak',float(abs(mix).max()),flush=True)
    wavfile.write(str(base)+'.wav',sr,mix.astype('f'))
    dur=str(total/sr)
    cmd=['ffmpeg','-loglevel','error','-y','-i',str(base)+'.wav','-af','loudnorm=I=-16.0:TP=-1.9:LRA=8','-ar','48000','-ac','2','-c:a','aac','-b:a','192k','-t',dur,str(base)+'.m4a']
    subprocess.run(cmd,check=True)
if __name__=='__main__':
    for i in sys.argv[1:]:mix(int(i))
