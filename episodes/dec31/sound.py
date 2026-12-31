from common import *
from scipy import signal
from scipy.io import wavfile
sr=24000
rng=np.random.default_rng(625)
for k,name in enumerate(titles):
    rate,v=wavfile.read(name+'.wav')
    assert rate==sr
    mix=np.zeros((round((END[k]+24)/30*sr),2))
    i=round(LEAD*sr);mix[i:i+len(v)]=v[:,None]/32768 if v.dtype==np.int16 else v[:,None]
    def air(start,l,low,hi,level,pan=.0,per=0,dec=0):
        i=round((start+LEAD)*sr)
        t=np.arange(min(round(l*sr),len(mix)-i))/sr
        s=signal.sosfilt(signal.butter(2,[low,hi],fs=sr,btype='bandpass',output='sos'),rng.normal(size=len(t)))
        s*=np.minimum(1,t*120)*np.minimum(1,(l-t)*15)*np.exp(-dec*t)*(1+.43*np.sin(t*per*2*pi))*level/max(s.std(),1e-6)
        mix[i:i+len(t),0]+=s*(1-pan)
        mix[i:i+len(t),1]+=np.roll(s,19)*(1+pan)
    def ring(start,f,l,vol,slide=0):
        i=round((LEAD+start)*sr);t=np.arange(min(round(l*sr),len(mix)-i))/sr
        s=vol*np.sin(2*pi*(f*t+slide*t*t*.5))*np.exp(-t*4/l)*np.minimum(1,t*150)*np.minimum(1,(l-t)*15)
        mix[i:i+len(t)]+=s[:,None]
    air(0,END[k]/30,52,200,.006,.02,.28)
    if k==0:
        for a,b in [(0,5),(16,24),(30,33),(35,40),(45,60)]:
            for j,t in enumerate(np.arange(a,b,.296)):
                air(t,.30,330,2000,.023,.24*sin(t),dec=10)
                ring(t,99 if j%2 else 135,.13,.033,-200)
                air(t+.073,.055,2200,6400,.011,dec=41)
        for t in (6.8,7.53,34.9,45.1,50.6):
            for f in (547,876,1240):ring(t,f,1.68,.016)
        for t in (14.45,39.6,41.1,51.7,66.1,66.7,67.1):air(t,.39,250,4500,.05,dec=18);ring(t,212,.61,.039)
        for t in (2,18.3,29.3,54.2,59.9):air(t,2,950,5200,.022,dec=1.3)
    elif k==1:
        for a,b in [(0,5),(9,12),(29,40),(48.5,55),(55.6,69)]:
            air(a,b-a,62,400,.013,.23,7)
            for t in np.arange(a,b,.364):ring(t,210,.16,.012,-164);air(t,.07,880,2800,.008,dec=14)
        for t in (3.3,15.2,16.3,17,37.9,39.4,49.8,54.6,61.6):
            air(t,1.2,43,222,.053,dec=4);air(t,.64,900,4500,.028,dec=6)
        for t in (24.3,26.8,27.7,28.17,44,55,66.1):ring(t,688,.45,.018,-230)
        air(69,4.2,220,900,.012,.2,.3)
    else:
        air(0,74.4,210,1240,.009,-.15,.20)
        for t in [1.2,4.5,13,22,27,31,34,37,42,46,49,53,60,64,67,69,71]:
            air(t,2.7,95,790,.015,.25*sin(t),.4,.78)
            ring(t,120,1.9,.021,25);ring(t,372,1.1,.008,-48)
        for t in (52,60.9,67.6,68.6,69.3,69.7):
            air(t,1.43,44,220,.065,dec=3);air(t,.84,560,5500,.023,dec=7)
        air(69.54,3.8,400,4800,.019,.1,.7,.84)
    wavfile.write('.tmp.wav',sr,mix.astype('float32'))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i','.tmp.wav','-af','loudnorm=I=-16:LRA=7:TP=-2.2','-ar','48000','-c:a','aac','-b:a','160k',name+'.m4a'],check=True)
    Path('.tmp.wav').unlink()
    print(name,END[k]+24)
