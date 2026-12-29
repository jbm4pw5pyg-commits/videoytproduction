"""Shared portrait camera, lighting and timing. V4 is kept immutable."""
from pathlib import Path
import sys, json, subprocess, ctypes as C
from PIL import Image,ImageFont
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'short'))
import stage
from stage import *
import actor, interior, edit, land
from edit import font_file,lettering
from functools import cached_property

RATE=48000
SECONDS=48
ROOT=HERE.parents[2]
CUTS=[(240,'moon'),(304,'tremor'),(348,'eruption'),(431,'descent'),(533,'pressure'),
      (619,'lift'),(713,'birth'),(759,'rush'),(819,'breach'),(870,'street'),
      (936,'breath'),(1012,'lantern'),(1104,'engineer'),(1166,'pipe'),(1215,'spray'),
      (1287,'calm'),(1352,'watch')]
WORDS=json.loads((HERE.parent/'voice'/'alignment.json').read_text())['words']
def times(i):
    delta=(.14 if i<10 else .56 if i<17 else 2.10 if i<86 else 2.56)
    return WORDS[i]['start']+delta,WORDS[i]['end']+delta

breaks=(17,19,21,23,25,27,29,32,34,36,38,40,42,44,46,48,51,54,57,59,61,63,64,65,68,71,74,77,78,80,82,84,86,88,90,92,95,98,100,101,103,106,108,111)
@lru_cache(None)
def phrase(a,b):
    if (a,b) in [(19,21),(82,84)]:
        return [(a,'1986,' if a==19 else '1,700')]
    return [(j,WORDS[j]['text']) for j in range(a,b)]

@lru_cache(None)
def geometry(a,b):
    words=phrase(a,b)
    size=45 if len(words)==1 else 40
    font=ImageFont.truetype(font_file(),size*4)
    ww=[font.getlength(w)/4 for _,w in words]
    return size,ww,sum(ww)+13*(len(ww)-1)

def subtitles(t):
    if t<8:return edit.captions(t)+edit.location(t)
    for a,b in zip(breaks,breaks[1:]):
        start=times(a)[0]-.064
        end=min(times(b)[0]-.064 if b<111 else 48,times(b-1)[1]+.28)
        if not start<=t<end:continue
        size,widths,total=geometry(a,b)
        active=max([j for j,_ in phrase(a,b) if times(j)[0]-.041<=t] or [a])
        q=''
        x=-total/2
        for (j,word),w in zip(phrase(a,b),widths):
            accent=active==j
            pop=1+.07*exp(-((t-times(j)[0]-.035)/.057)**2) if accent else 1
            q+=T(lettering(word,'#78ff71' if accent else '#fffef3',size,3.8),x+w/2,-1 if accent else 0,0,pop)
            x+=w+13
        elapsed=t-start
        bounce=at(elapsed,(0,.87),(.096,1.035),(.16,1))
        return T(q,256,706+6*(1-window(elapsed,0,.1)),0,min(1,399/total)*bounce)
    return ''

def srt():
    def stamp(t):
        ms=round(t*1000)
        return f'00:00:{ms//1000:02d},{ms%1000:03d}'
    entries=[(0,4),(4,10),(10,17),(17,21),(21,25),(25,32),(32,38),(38,42),(42,48),(48,54),(54,57),(57,59),(59,64),(64,68),(68,74),(74,80),(80,86),(86,90),(90,95),(95,101),(101,106),(106,111)]
    out=''
    for i,(a,b) in enumerate(entries):
        txt=' '.join(v['text'] for v in WORDS[a:b]).replace('nineteen eighty-six','1986').replace('seventeen hundred','1,700')
        end=min(times(b-1)[1]+.16,times(b)[0]-.01 if b<111 else 48)
        out+=f'{i+1}\n{stamp(times(a)[0])} --> {stamp(end)}\n{txt}\n\n'
    return out

class Camera(Stage):
    def __init__(self,width=540):
        super().__init__(width)
        self.sizes={'room':(941,1672),'valley':(1054,1492)}
        for path in (HERE/'assets').glob('*.png'):
            self.sizes[path.stem]=Image.open(path).size
            self.plates[path.stem]=self.open(str(path).encode())
            if self.status(self.plates[path.stem]):raise ValueError(path)
    def shoot(self,key,z=1,cx=.5,cy=.5):
        w,h=self.sizes[key]
        s=max(542/w,962/h)*z
        ox=max(541-w*s,min(-1,270-cx*w*s))
        oy=max(961-h*s,min(-1,480-cy*h*s))
        self.plate(key,ox,oy,s)
        return ox,oy,s*w,s*h

def star(x,y,r,c='#fff6cd'):
    return T(F('M-1 0 Q0 -.04 0 -1.6 Q.02 -.03 1 0 Q.03 .04 0 1.6 Q-.04 .03 -1 0Z',c),x,y,0,r)

def loop(t):
    return t%1

def screen(c,a):
    return G(R(-1,-1,542,962,c),opacity=clamp(a))

def glint(x,y,r):
    return B(x,y,r*3.4,u('ray'))+star(x,y,r)

def easeout(v):
    return 1-(1-clamp(v))**3

