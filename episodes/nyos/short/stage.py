"""Portrait camera and drawing tools for the studio's SVG/Cairo renderer."""
import ctypes as C
from pathlib import Path
import math, random, sys
from math import sin, cos, pi, atan2, degrees, hypot, sqrt, exp
from functools import lru_cache

DIR = Path(__file__).resolve().parent
sys.path.insert(0,str(DIR.parents[2]))
from render import Renderer, path, rect, ellipse, circle, line, group, at, ease, mix, clamp

FPS=30
LENGTH=8
ink='#1b1022'
gold='#ffbd48'
cream='#fff2ca'
E=ellipse
B=circle
R=rect
G=group
L=line

def P(d,fill='none',s=ink,w=3.7):
    return path(d,fill,s,w)

def F(d,color):
    return P(d,color,'none',0)

def I(d,c=ink,w=3.6):
    return P(d,'none',c,w)

def T(obj,x=0,y=0,r=0,s=1,sy=None,a=1):
    return G(obj,f'translate({x} {y}) rotate({r}) scale({s} {s if sy is None else sy})',a)

def window(t,x,y):
    return ease((t-x)/(y-x))

def grad(name,colors,radial=False,direction='x2="0" y2="1"'):
    tag='radialGradient' if radial else 'linearGradient'
    if radial: direction=''
    stops=''
    for i,c in enumerate(colors):
        v=c.split(':')
        stops+=f'<stop offset="{i/(len(colors)-1)}" stop-color="{v[0]}" stop-opacity="{v[-1] if len(v)>1 else 1}"/>'
    return f'<{tag} id="{name}" {direction}>{stops}</{tag}>'

def u(name):
    return f'url(#{name})'

def clip(name,shape,stuff):
    return f'<defs><clipPath id="{name}">{shape}</clipPath></defs><g clip-path="url(#{name})">{stuff}</g>'

across='x2="1" y2="0"'
defs=''.join([
    grad('skin',['#e68c54','#bd5739','#843637'],'', 'x2="0.35" y2="1"'),
    grad('arm',['#e9844a','#b04c33','#913835']),
    grad('puff',['#4c2835','#241528','#130f21']),
    grad('red',['#ff8246','#e0372e','#931c36']),
    grad('teal',['#2bc2ad','#087879','#0b425b']),
    grad('top',['#ffe072','#ffb22b','#f37524','#a1352d']),
    grad('metal',['#c07025','#ffdc7f','#ee9435','#9a4c24'],False,across),
    grad('wood',['#a54b23','#68291c','#3d1920']),
    grad('woodLight',['#cb6631','#90331a','#572022']),
    grad('woodDark',['#6a2821','#401725','#301725']),
    grad('sky',['#102358','#1f5baa','#52b2e8','#65d4e3','#295099']),
    grad('ray',['#fffbd9:0.93','#ffde75:0.37','#ffa94b:0'],True),
    grad('glo',['#cafaff:0.85','#56cedf:0.32','#359cf3:0'],True),
    grad('shine',['#f0feff:0.68','#6bfffd:0.26','#5bc8ff:0'],False,'x1="1" x2="0" y2="0"'),
    grad('edge',['#23132b:0','#191024:0','#0c0a23:0.38'], True),
    grad('deep',['#111336:0','#0a0c29:0.3','#100b25:0.85']),
])

class Stage(Renderer):
    def __init__(self,width=540):
        super().__init__(width,width*16//9)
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
        for name in ('room','valley'):
            surf=self.open(str(DIR/'assets'/f'{name}.png').encode())
            if self.status(surf): raise OSError('Missing artwork: '+name)
            self.plates[name]=surf

    def plate(self,key,x,y,scale):
        self.save(self.ctx)
        self.translate(self.ctx,x*self.ratio,y*self.ratio)
        self.scale(self.ctx,scale*self.ratio,scale*self.ratio)
        self.source(self.ctx,self.plates[key],0,0)
        self.paint(self.ctx,1.0)
        self.restore(self.ctx)

    def composite(self,shapes):
        d=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
           f'viewBox="0 0 540 960"><defs>{defs}</defs>{shapes}</svg>').encode()
        h=self.new(d,len(d),None)
        if not h: raise RuntimeError('invalid SVG')
        try:
            if not self.render(h,self.ctx,C.byref(self.viewport),None): raise RuntimeError('render error')
        finally: self.free(h)

    def pixels(self):
        self.flush(self.surface)
        return C.string_at(self.data(self.surface),self.w*self.h*4)

