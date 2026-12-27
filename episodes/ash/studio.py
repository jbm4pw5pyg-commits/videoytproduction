"""Flight Nine: portrait camera, palettes and hand-timed captions."""
from pathlib import Path
import sys, subprocess, json, os, ctypes as C, tempfile
from PIL import Image,ImageFont
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'nyos'/'short'))
import stage
from stage import *
from actor import eye,elbow
from render import text
from bisect import bisect_right
from functools import cached_property
import numpy as np
frames=1560
nav='#0a1128'
aqua='#7dffff'
ice='#defdff'
hot='#ff7a37'
orange='#ffb54c'
stage.defs+=''.join(grad(k,v) for k,v in {
'jet':[ice,'#b8dffe','#748fc3','#354578','#161e40'],
'shell':['#c8edff','#6b80b5','#373662','#132046'],
'mirror':['#091631','#4375be','#cefaff','#4769a1','#121530'],
'night':['#0e111c','#232542','#060d20'],
'glass':['#0a1a39','#276db5','#afecff'],
'fan':['#aacfe9','#39507b','#0b1c39'],
'seat':['#7b4159','#361f40','#1a1733'],
'coat':['#5bdccc','#157f99','#12336a','#151f46'],
'peach':['#ffdf95','#ffae69','#da6451','#8a3853'],
'face':['#ffe294','#ffbb77','#f88a62','#cf5b50'],
'inkblue':['#383263','#171737','#100e22'],
'pad':['#6271a2','#292548','#17162f','#201631'],
'panel':['#445582','#273450','#101428'],
'steel':['#192842','#5788bf','#e3ffff','#6c95cc','#25355c'],
'flame':['#a53620','#ff8131','#ffd860','#fff9c1','#ff9938','#be271d'],
'vane':['#24214c','#334e77','#a6f2fd','#3e65a1','#0d1632']
}.items())
stage.defs+=''.join(grad(k,v,True) for k,v in {
'bolt':['#ffffff:1','#56f9ff:.83','#008aff:.47','#2f2eff:0'],
'heat':['#fff7c0:1','#ffb42c:.92','#ff4313:.44','#fa1500:0'],
'cold':['#143458','#1c376f','#090e29'],
'iris':['#142d4c','#0c182c','#020919'],
'mag':['#fbb975:.6','#dd6443:.23','#f44155:0']}.items())
stage.defs+=grad('tube',['#192741','#759ed4','#b1e6fa','#37406a','#090f29'],False,across)
stage.defs+=grad('wall',['#151229','#574064','#63678c','#392a4e','#191531'],False,across)
stage.defs+=grad('carbon',['#7e7483','#3d3544','#221d33'],False,across)
def mask(key,path,inside):return clip(key,F(path,ink),inside)
def opacity(stuff,a):return G(stuff,opacity=clamp(a)) if a>.002 else ''
def hz(t,x,d=.1):return exp(-((t-x)/d)**2)
def glint(x,y,r=14,col=ice):
    return T(F('M-1 0Q-.045 -.026 0 -1.6Q.04 -.025 1 0Q.06 .02 0 1.6 Q-.04 .03 -1 0',col),x,y,0,r)
def haze(color,a):return opacity(R(-2,-2,544,964,color),a)
def view(q,x,y,z=1,r=0,px=270,py=443):return T(T(q,-x,-y),px,py,r,z)
def lettering(word,color,size,stroke=4):
    p=f'font-family="Open Sans" font-weight="800" text-anchor="middle" font-size="{size}" stroke-linejoin="round"'
    def row(y,c,s,sw):return f'<text {p} y="{y}" fill="{c}" stroke="{s}" stroke-width="{sw}">{word}</text>'
    return row(3,nav,nav,stroke*2+.6)+row(0,nav,nav,stroke*2)+row(0,color,color,.48)
def label(words,x,y,size,c=cream):return T(lettering(words,c,size,2.4),x,y)
def interval(t,a,b):return clamp((t-a)/(b-a))
def ramp(t,a,b):return ease(interval(t,a,b))
def shot(t):return max(i for i,(_,a) in enumerate(shots) if t>=a-.0001)
shots=[('wake',0),('glass',2.4),('flare',4.6),('panel',6.24),('eyes',8.55),('nose',10.63),('coast',12.68),('deck',16.12),('eruption',19.66),('fan',22.92),('core',24.34),('choke',25.46),('clear',28.93),('cool',31.73),('break',34.83),('fall',36.42),('ignition',38.9),('relight',40.68),('loss',42.12),('final',44.48),('touch',46.54),('home',49.70)]
# Word attacks scored by listening and inspecting the envelope of voice.wav.
phrases=[
("You're 37,000",.15,.42),("feet up",1.58,2.04),("when the engines",2.48,2.66,2.74),("start glowing",3.17,3.54),("blue.",4.04),
("One",4.73),("cuts out.",5.44,5.72),("Then another.",6.4,6.7),("In moments,",7.79,7.99),("all four",8.79,9.05),("are gone.",9.46,9.67),
("In June",10.79,10.96),("1982,",11.32),("British Airways",12.77,13.16),("Flight Nine",13.63,13.98),("became",14.52),("a glider.",14.96,15.03),
("The crew",17.15,17.29),("couldn't see",17.55,17.93),("what they'd",18.28,18.48),("flown into.",18.69,18.99),
("Volcanic ash,",19.9,20.54),("high above",21.36,21.69),("Indonesia.",21.93),
("Inside",23.02),("the engines,",23.46,23.54),("the ash",24.44,24.51),("melted,",24.82),("stuck to",25.55,25.9),("the turbine",26,26.1),("vanes,",26.69),("and choked",27.42,27.62),("the airflow.",27.98,28.06),
("As the jet",29.11,29.28,29.39),("glided out",29.68,30.18),("of the cloud,",30.34,30.42,30.65),("the engines",31.84,31.93),("cooled.",32.46),("The deposits",33.32,33.42),("hardened",34.01),("and broke",35.02,35.23),("away.",35.57),
("After losing",36.69,36.98),("25,000 feet,",37.35,38.17),("one engine",39.04,39.32),("restarted.",39.79),("Then the others.",40.81,41,41.19),("One had to",42.24,42.57,42.7),("be shut down",42.81,43.0,43.23),("again.",43.62),
("Three",44.72),("were enough.",45.55,45.68),("Flight Nine",46.77,47.02),("landed safely",47.59,48),("in Jakarta.",48.42,48.53),("Everyone",49.92),("survived.",50.36)]
ends={4:4.59,10:10.34,16:15.78,20:19.61,35:31.25,41:36.22,54:49.54,56:51.55}
fontpath=subprocess.check_output(['fc-match','Open Sans:style=Extrabold','-f','%{file}'],text=True)
@lru_cache(None)
def parts(words):
    size=44 if len(words.split())==1 else 40
    ft=ImageFont.truetype(fontpath,4*size)
    ww=[ft.getlength(w)/4 for w in words.split()]
    return size,ww,sum(ww)+12*(len(ww)-1)
def captions(t):
    j=bisect_right([p[1]-.06 for p in phrases],t)-1
    if j<0 or t>=ends.get(j,52):return ''
    words,*times=phrases[j]
    size,ww,length=parts(words)
    assert len(ww)==len(times)
    x=-length/2
    q=''
    for i,(word,w,a) in enumerate(zip(words.split(),ww,times)):
        lit=i==len(times)-1 or t<times[i+1]-.045
        lit=lit and (i==0 or t>=a-.045)
        q+=T(lettering(word,'#7eff85' if lit else '#fffff4',size),x+w/2,-1 if lit else 0,0,1+.07*hz(t,a+.034,.057) if lit else 1)
        x+=w+12
    return T(q,253,705+42*(1-ramp(t,.56,1.08))+6*(1-ramp(t,times[0]-.06,times[0]+.05)),0,min(1,396/length)*at(t-times[0],(-.06,.87),(.036,1.032),(.10,1)))
def srt():
    def stamp(t):
        ms=round(t*1000)
        return f'00:00:{ms//1000:02d},{ms%1000:03d}'
    groups=(0,2,5,7,8,11,13,15,17,19,21,24,27,30,33,36,38,40,42,44,46,47,50,52,55,57)
    lines=[]
    for i,(a,b) in enumerate(zip(groups,groups[1:])):
        end=min(ends.get(b-1,52),phrases[b][1]-.03 if b<len(phrases) else 51.55)
        lines.append(f'{i+1}\n{stamp(phrases[a][1])} --> {stamp(end)}\n'+' '.join(p[0] for p in phrases[a:b])+'\n\n')
    return ''.join(lines)

class Camera(Stage):
    def __init__(self,width=540):
        Renderer.__init__(self,width,width*16//9)
        self.ratio=self.w/540
        p=C.c_void_p
        d=C.c_double
        def fn(name,out,*args):
            f=getattr(self.c,'cairo_'+name)
            f.argtypes=args
            f.restype=out
            return f
        self.open=fn('image_surface_create_from_png',p,C.c_char_p)
        self.save=fn('save',None,p)
        self.restore=fn('restore',None,p)
        self.scale=fn('scale',None,p,d,d)
        self.translate=fn('translate',None,p,d,d)
        self.source=fn('set_source_surface',None,p,p,d,d)
        self.paint=fn('paint_with_alpha',None,p,d)
        self.status=fn('surface_status',C.c_int,p)
        self.plates={}
        self.sizes={}
        for path in (HERE/'assets').glob('*.png'):
            with Image.open(path) as im:self.sizes[path.stem]=im.size
            self.plates[path.stem]=self.open(str(path).encode())
            if self.status(self.plates[path.stem]):raise ValueError(path)
        # Separate intermediate layer, at most 630x1120 for softly-focused particles.
        self.fw=min(630,width)
        self.fh=self.fw*16//9
        self.pix=np.zeros((self.fh,self.fw,4),np.uint8)
        fn('surface_mark_dirty',None,p)
        self.plates['smoke']=fn('image_surface_create_for_data',p,p,C.c_int,C.c_int,C.c_int,C.c_int)(self.pix.ctypes.data,0,self.fw,self.fh,self.fw*4)
    @cached_property
    def dll(self):
        with tempfile.TemporaryDirectory() as work:
            lib=Path(work)/'ash.so'
            subprocess.run(['c++','-std=c++17','-O3','-ffast-math','-fPIC','-shared',str(HERE/'ash.cpp'),'-o',str(lib)],check=True)
            dll=C.CDLL(str(lib))
        dll.init_noise()
        dll.field.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int]+[C.c_float]*5
        dll.field.restype=None
        return dll
    def cloud(self,t,mode=0,amount=1,x=270,y=480,z=1):
        self.flush(self.plates['smoke'])
        self.dll.field(self.pix.ctypes.data,self.fw,self.fh,mode,t,amount,x,y,z)
        self.c.cairo_surface_mark_dirty(self.plates['smoke'])
        self.plate('smoke',-1,-1,542/self.fw)
    def shoot(self,key='blue',z=1,cx=.5,cy=.5):
        w,h=self.sizes[key]
        s=max(542/w,962/h)*z
        ox=max(541-w*s,min(-1,270-cx*w*s))
        oy=max(961-h*s,min(-1,480-cy*h*s))
        self.plate(key,ox,oy,s)
        return ox,oy,s*w,s*h
