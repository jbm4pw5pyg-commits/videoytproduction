import sys
sys.path.insert(0,'../dec30')
from platform30 import *
from PIL import ImageEnhance
import wave
OUT=Path('../../exports/Dec31')
OUT.mkdir(exist_ok=True,parents=True)
titles=['Lok','Mine','Bruecke']
mat=json.load(open('stories.json'))
END=[math.ceil((wave.open(n+'.wav').getnframes()/24000+LEAD)*30) for n in titles]
S.defs+=grad('ron',['#0a1115','#636561','#19232c','#07090a','#454445','#110905'])+grad('rust',['#301717','#b5632f','#471a0d','#371713'],False,across)+grad('lightpaper',['#fffde4','#e4c69c','#ffefcc'])+grad('darksea',['#2c5663','#182735','#0a1c24'])+grad('haze',['#f8f7ea:.78','#e1e9e9:.42','#f6f5ea:0'],True)
@lru_cache(maxsize=1024)
def title(*args):return typ(*args)
def chip(txt,y=149):
    return T(R(-204,-25,408,43,'#071720',rx=4)+R(-204,-25,6,43,gold)+title(txt,0,4,22,384,white),254,y,a=.92)
def plate(st,k,n,t,px=0,py=0,scale=1.0,vel=.15):
    key=(k,n)
    if key not in st.plates:
        im=Image.open('art/'+titles[k]+'.png')
        a,b=n%3*512,n//3*512
        im=im.crop((a+3,b+3,a+509,b+509)).convert("RGB").resize((1250,1250),Image.Resampling.LANCZOS)
        p=f'.{k}-{n}.png'
        im.save(p,compress_level=1)
        st.plates[key]=st.open(p.encode())
        Path(p).unlink()
        assert st.status(st.plates[key])==0
    z=scale*(1+.025*sin(vel*t))
    x=clamp(.5+px+.09*sin(.32*t));y=clamp(.5+py+.23*sin(.4*t))
    st.plate(key,(540-960*z)*x,(960-960*z)*y,960*z/1250)
def dust(t,n=32,hot=False):
    a=''
    for i in range(n):
        k=(i*.3731+t*(.1+.018*(i%7)))%1
        x=540*((.618*i)%1)+14*sin(t*3+i)
        y=600-k*400 if hot else 80+k*780
        a+=T(E(0,0,1+i%3*.45,3 if hot else 1.4,gold if hot else white),x,y,a=.55*sin(k*pi))
    return a
def build_subs(index):
    meta=json.load(open('stories.json'))[index]
    root=titles[index]
    items=json.loads(Path((root+'-')+'words.json').read_text())
    assert [i[0] for i in items]==' '.join(meta['script']).split()
    out=[]
    while items:
        p=[]
        while items and (not p or len(p)<4 and len(' '.join(t[0] for t in p+[items[0]]))<20 and items[0][3]==p[0][3] and p[-1][0][-1] not in '.,?!'):
            p.append(items.pop(0))
        out.append(p)
    start=[v[0][1] for v in out]+[END[index]/30-LEAD]
    cues=[];srt=[]
    for i,p in enumerate(out):
        a,b=start[i:i+2]
        b=min(b,p[-1][2]+.16)
        raw=' '.join(x[0] for x in p)
        srt.append(f'{i+1}\n{fmt(a+LEAD)} --> {fmt(b+LEAD)}\n{raw}\n')
        toks=[x[0].upper() for x in p]
        for j,k in enumerate(p):
            cues.append((k[1],b,caption(toks,j)))
    (OUT/(root+'.en.srt')).write_text('\n'.join(srt)+'\n')
    return [c[0] for c in cues],cues
