import sys
sys.path.insert(0,'.')
from mixdown import *
import mixdown as mx
from long.plan import plan,N,out,L
from long import portrait
from edit import edit
def read(n):
    sr,x=wavfile.read(n)
    assert sr==R
    return (x/np.float32(32768)).reshape(len(x),-1)
def cue(name,short,local_voice=None):
    count=round(R*duration(1)) if short else N*1600
    m=np.zeros((count,2),'f')
    voice=np.zeros(count,'f')
    acts=read("Alcatraz-effects.wav")
    room=read("Alcatraz-roomtone.wav")
    speech=read("Alcatraz-voice.wav") if local_voice is None else None
    beds=[(round(ss*R/1600),round((b-a)*30),'narration',round((a+.15)*30)) for ss,a,b in edit(1)] if short else list(plan())
    mx.N=count
    mx.air=np.zeros_like(m);mx.actions=np.zeros_like(m);mx.rng=np.random.default_rng(20261230)
    for off,n,kind,data in beds:
        d=off*1600;e=d+1600*n
        if kind=='narration':
            piece=slice(data*1600,(data+n)*1600)
            a=acts[piece]+room[piece]
            m[d:e]+=a
            if speech is not None:voice[d:e]=speech[piece,0]
            for b in (m,voice):
                b[d:d+1488].T[:]*=np.linspace(0,1,1488)
                b[e-1488:e].T[:]*=np.linspace(1,0,1488)
        else:
            t=off/30-.15
            scene=data[0]
            if scene in ['island','see','drift','boat','giles','wrong','empty','shore','flow','beach','scott','point','tide','fate','rescue','ruler','temp']:
                sea(t,5.25,.134)
                if scene in ('point','beach','boat','giles','island'):gull(t+1.3)
                for j in [1.32,3.54]: foam(t+j,1.3,.09,.43*np.cos(t))
                if scene in ('boat','giles'):engine(t,4.6,64,.1)
            else:
                x=seconds(5.15)
                for k in (-1,1):
                    event(t,hiss(x,49,357)*np.sin(x*(np.pi/5.15))**.5,.034,k*.7,True)
            if scene.startswith('arch'):
                swoop(t,.56,.11,-.25,390,4921)
                knock(t+.33,.122,.18,318)
                knock(t+.394,.084,.08,631)
                swoop(t+2.01,.71,.043,.19)
            if scene in ['clock','lamps','triad','timeline','calendar','tickets','wire','car','files','count','search','pieces','two','still','accounts','pages','layers','uniform','plan','split','rescue','line']:
                for i in range(3):
                    swoop(t+.69+1.1*i,.31,.06,.24,310,3411)
                    knock(t+.83+1.1*i,.064,.26*i-.33,167+69*i,scene in ('lamps','triad','line','clock','two'))
            if scene in ['drift','wrong','point','ruler','route','strait','unknown','temp','height','section']:
                swoop(t+.31,1.7,.089,.2)
                for j in range(5):knock(t+.86+j*.45,.042,-.61+.28*j,633-j*30)
            if scene in ['blade','pressure','soap','pump','bolt','pair','mirror','periscope']:
                for j in range(2):swoop(t+.56+j*1.52,1.22,.079,-.26,510,3888)
                knock(t+2.66,.08,.23,155,True)
    m+=mx.actions+mx.air
    del mx.actions,mx.air
    if local_voice is not None:
        if local_voice.shape!=(count,):raise ValueError("Narration must match the complete edit")
        voice=local_voice
        m*=.84
    m+=voice[:,None]
    env=uniform_filter1d(maximum_filter1d(abs(voice),size=17824),13025)
    duck=np.clip(.99-.73*(1-np.exp(-env*7)),.25,1)
    if local_voice is not None:
        duck=uniform_filter1d(.23+.21*np.exp(-env*10),size=21000)
    if short:
        sc=read('score.wav')[R*19:R*19+count]
    else:
        sc=np.zeros_like(m)
        for t,file in [(0,'long/scoreA.wav'),(151,'score.wav'),(277,'long/scoreB.wav')]:
            q=read(file)
            # Even out cue levels with 4 s rolling RMS, preserving attacks and rests.
            power=uniform_filter1d(np.mean(q*q,axis=1),R*4)
            q*=np.clip(.106/np.sqrt(np.maximum(power,.001)),.72,2.4)[:,None]
            q[:R]*=np.linspace(.001 if t else .46,1,R)[:,None]
            q[-R:]*=np.linspace(1,0,R)[:,None]
            sc[R*t:R*t+len(q)]+=q
    a=seconds(count/R)
    g=envelope(a,[(0,.6),(1,.85),(6.1,.84),(7.53,.036),(8.44,.02),(9.72,.89),(count/R-4.1,.83),(count/R-1.42,.97),(count/R,0)])
    if short:g*=1.24
    sc*=(g*duck)[:,None]
    m+=sc
    m*=1.16 if local_voice is not None else (1.65 if not short else 1.53)
    peak=maximum_filter1d(np.max(abs(m),axis=1),2400)
    m*=uniform_filter1d(np.minimum(.733/np.maximum(peak,.0001),1),1060)[:,None]
    m[-9903:]*=np.linspace(1,0,9903)[:,None]
    f=str(L/(name+'.wav'));printfile(f,m)
    print(met(f))
if __name__=='__main__':
    for s in sys.argv[1:]:cue(s,s=='Short')
