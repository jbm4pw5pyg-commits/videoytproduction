"""48 kHz stereo. Sample-accurate recuts. Source take & Sound cue are immutable."""
from edit import *
import subprocess,json
import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
R=48000
def readwav(file,nch):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',file,'-ac',str(nch),'-ar',str(R),'-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,nch)
def printfile(f,x):
    print(f,'rms',round(10*np.log10(np.mean(x*x)),2),'peak',round(20*np.log10(np.abs(x).max()),3),flush=True)
    wavfile.write(f,R,(32767*np.clip(x,-1,1)).astype('int16'))
def met(f):
    r=subprocess.run(['ffmpeg','-v','info','-nostats','-i',str(f),'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=8:print_format=json','-f','null','-'],capture_output=True,check=True,text=True).stderr
    return json.loads(r[r.rfind('{'):r.rfind('}')+1])
def filtered(x,low,high):
    flt=signal.butter(2,[low,high],btype='bandpass',fs=R,output='sos')
    return signal.sosfilt(flt,x,axis=0).astype('f')
def envelope(x,coords):
    a,b=zip(*coords)
    return np.interp(x,a,b).astype('f')
def level(x):
    return x/max(.000001,abs(x).max())
def event(t,fx,amp=1,p=0,amb=False):
    first=int(round((.15+t)*R));n=min(len(fx),N-first)
    if n<1:return
    q=level(fx[:n])*amp
    dst=air if amb else actions
    dst[first:first+n,0]+=q*(1-p)**.5
    dst[first:first+n,1]+=q*(1+p)**.5
def seconds(t):return np.arange(int(t*R),dtype='f')/R
def tone(t,f,x=0):
    return np.sin(2*np.pi*(f*t+.5*x*t*t))
def hiss(t,low=260,high=2000):
    return level(filtered(rng.normal(size=len(t)),low,high))
def swoop(t,d=.5,g=.105,p=0,lo=80,hi=740):
    v=seconds(d)
    event(t,hiss(v,lo,hi)*np.sin(np.pi*v/d)**2,g,p)
def knock(t,g=.16,p=0,f=165,metal=False):
    x=seconds(.81)
    v=.8*tone(x,f,-60)*np.exp(-22*x)+2*hiss(x,240,4020)*np.exp(-77*x)
    if metal:
        for i,k in enumerate([2.62,4.7,7.44,12.1]):
            v+=.29*np.exp(-x*(6+4*i))*tone(x,f*k)
    event(t,v,g,p)
def sea(a,d,amp=.09):
    t=seconds(d)
    for k in (-1,1):
        p=(np.sin(2*np.pi*t/(4+k*.47)+k)*.5+.5)
        v=(hiss(t,60,780)*.6+hiss(t,398,6140)*.62)*(.24+.76*p)*envelope(t,[(0,0),(.57,1),(d-.75,1),(d,0)])
        event(a,v,amp,.78*k,True)
def gull(t):
    x=seconds(1.43)
    v=np.cumsum(envelope(x,[(0,530),(.38,1050),(.53,890),(.71,720),(.87,800),(1.43,405)])+11*tone(x,11))*np.pi*2/R
    event(t,(np.sin(v)+.23*np.sin(2*v)+.08*np.sin(3*v))*np.sin(np.pi*x/1.43)**2,.013,.56,True)
def engine(at,d,f,g,motor=False):
    v=seconds(d)
    m=envelope(v,[(0,.36),(.3,1),(.78*d,.92),(d,.17)])
    phase=np.cumsum(f*m+2*tone(v,11))*(2*np.pi/R)
    sound=sum(np.sin(phase*j)/j for j in range(1,8))
    event(at,(sound+.93*hiss(v,240,2700))*(.85+.15*tone(v,18))*np.minimum(1,np.sin(np.pi*v/d)*5),g,-.23)
def foam(t,d,g,p):
    x=seconds(d)
    y=hiss(x,420,3100)*(.55+.35*tone(x,7)+.09*tone(x,19))
    event(t,y*(1-np.exp(-21*x))*np.exp(-4*x/d),g,p)
def cues():
    # distant air outside the cell, uneven with an 11 s breathing period
    for p in [-.79,.79]:
        x=seconds(126.85)
        event(0,hiss(x,42,235)*(.83+.16*tone(x,.09)),.025,p,True)
    sea(9.2,4.1);sea(67.64,5.17);sea(82.57,2.4);sea(91.8,18.75,.102);sea(118.46,8.35,.105)
    gull(97.23);gull(120.31)
    knock(.2,.14,-.5,205,True);swoop(1.11,1.8,.07,.38,145,2500)
    knock(2.94,.085,.24,161);swoop(3.21,.89,.053,.19,280,1850)
    swoop(4.32,1.85,.108,-.14);swoop(5.77,1.91,.146,-.28,55,355)
    knock(7.61,.29,-.07,104)
    x=seconds(.194)
    event(7.606,hiss(x,914,6800)*np.exp(-68*x),.217,-.07)
    for i,dt in enumerate([.017,.02,.055,.09,.121,.19,.32,.49,.61,.8]):
        knock(7.61+dt,.086*np.exp(-i*.23),-.07-.06*i,338+i*18,False)
    for a in [9.18,13.07,13.68,14.22,15.92,20.44,30.05,32.43,35.04,39.86,41.72,47.55,49.19,54.05,61.73,67.59,78.91,80.39,82.48,89.79,95.59,102.23,109.96,114.69,119]:
        swoop(a,.52,.064,-.09,67,843)
    for t in (18.7,19.28,19.95):swoop(t,.55,.084,.2,1100,6600)
    for t in (20.88,22.72,23.34,32.48,42.22,43.04,44.26,72.4,72.79,73.16,73.4,102.65,103.18,114.94):
        swoop(t,.41,.074,.34,230,3050)
    for t in (24.58,33.02,113.32,117.83):knock(t,.26,.26,115)
    for i,t in enumerate([25.73,26.01,26.3,26.57,27.74,28.02,28.21,29.88,45.21,46.01,49.75,50.26,58.31,60.57,88.02,88.7,89.27,90.13,90.6,91.14,91.64,92.56]):
        knock(t,.124,.38*np.sin(i*2),186+(i%3)*16,True)
    for t in (51.51,52.37,53.01,59.42,88.03,89.03):swoop(t,.52,.133,-.3,180,5600)
    engine(54.39,3.01,164,.085)
    for t in [57.87,58.41,58.88]:knock(t,.135,-.38,91)
    for i in range(8):knock(75+i*.205,.053,.21,476)
    swoop(76.88,1.9,.072,.15,2300,13700)
    swoop(85.09,1.7,.126,.42,110,700)
    engine(91.92,.8,241,.046)
    engine(95.93,2.31,54,.093)
    for t in [94.55,96.52,98.61,101,106.24,109.74,121.95,123.67]:foam(t,1.88,.113,-.35 if int(t)%2==0 else .45)
    for i in range(16):knock(110.22+.1*i,.048,-.29,238)
def master(short):
    name='Short' if short else 'Alcatraz';n=round(R*duration(short))
    def cut(src):
        track=np.zeros((n,src.shape[1]),'f')
        for s,a,b in edit(short):
            i,j,k=round(s*R),round((a+.15)*R),round((b+.15)*R)
            track[i:i+k-j]=src[j:k]
            v=min(1250,(k-j)//2)
            track[i:i+v]*=np.linspace(0,1,v)[:,None]
            track[i+k-j-v:i+k-j]*=np.linspace(1,0,v)[:,None]
        return track
    vo=cut(voice)
    ambient=cut(air)
    if short:
        dst=round(37.45*R)
        ambient[dst:]=air[round(119.46*R):round(119.46*R)+n-dst]
        ambient[-R:]*=np.linspace(1.,0.,R)[:,None]
    sound=cut(foley)
    t=seconds(duration(short))
    music=(track[round(43*R):round(43*R)+n] if short else track).copy()
    # use a contiguous section of the score in each version
    g=envelope(t,[(0,.31),(.36,.43),(4.1,.62),(6.38,.42),(7.5,.014),(8.44,.012),(9.9,.55),(n/R-4,.47),(n/R-.9,.53),(n/R,0)])
    if not short:g*=envelope(t,[(0,1),(19,1),(24,.88),(68,.92),(70,1.18),(72.4,.85),(92,.93),(105,1),(108,.3),(109.52,.21),(111,1),(119,.79),(122,.58),(124.47,1.33),(127,1.15)])
    # duck only when the narrator speaks
    env=uniform_filter1d(maximum_filter1d(abs(vo[:,0]),size=13029),9073)
    music*=np.minimum(1,.66+.34*np.exp(-env*7))[:,None]*g[:,None]
    offset=round((.15+7.61)*R)
    m=vo+ambient+sound+music
    # smooth gain reduction around isolated peaks
    m*=1.54
    peak=maximum_filter1d(np.max(abs(m),axis=1),2601)
    correction=uniform_filter1d(np.minimum(.749/np.maximum(peak,.0001),1),1105)
    m*=correction[:,None]
    for f,x in [('voice',vo),('roomtone',ambient),('effects',sound),('score',music)]:printfile(name+'-'+f+'.wav',x)
    printfile(name+'.wav',m)
    print(str(met(name+'.wav')))
    if not short:
        test=np.concatenate([m[:R*13],m[R*47:int(R*53.5)],m[int(R*89.88):int(R*97.38)]])
        printfile('test.wav',test)
if __name__=='__main__':
    rng=np.random.default_rng(128);N=127*R
    voice=np.zeros((N,1),'f')
    a=filtered(readwav('george.mp3',1),65,16600)
    voice[7200:7200+len(a)]=.72*np.tanh(1.73*a)
    track=filtered(readwav('score.wav',2),33,17500)
    actions=np.zeros((N,2),'f');air=np.zeros_like(actions)
    cues()
    foley=actions.copy()
    for delay,vol in ((.037,.118),(.088,.063),(.139,.041),(.245,.016)):
        d=round(delay*R);foley[d:]+=actions[:-d,::-1]*vol
    for short in (True,False):master(short)
