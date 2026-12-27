"""The valley reaches the houses. Return to the witness, then to the lamp."""
from base import *
import numpy as np
import tempfile

class Bank:
    def __init__(self,s):
        with tempfile.TemporaryDirectory() as work:
            lib=Path(work)/'bank.so'
            subprocess.run(['c++','-std=c++17','-O3','-ffast-math','-fopenmp','-fPIC','-shared',str(HERE/'bank.cpp'),'-o',str(lib)],check=True)
            self.dll=C.CDLL(str(lib))
        self.dll.init_noise()
        self.dll.bank.argtypes=[C.c_void_p,C.c_int,C.c_int]+[C.c_float]*5
        self.dll.bank.restype=None
        self.pix=np.zeros((s.h,s.w,4),np.uint8)
        f=s.c.cairo_image_surface_create_for_data
        f.argtypes=[C.c_void_p]+[C.c_int]*4
        f.restype=C.c_void_p
        self.layer=f(self.pix.ctypes.data,0,s.w,s.h,s.w*4)
        self.dirty=s.c.cairo_surface_mark_dirty
        self.dirty.argtypes=[C.c_void_p]
        self.stage=s

    def draw(self,t,front,zoom,ox,oy):
        s=self.stage
        s.flush(self.layer)
        self.pix.fill(0)
        self.dll.bank(self.pix.ctypes.data,s.w,s.h,t,front,zoom*s.ratio,ox*s.ratio,oy*s.ratio)
        self.dirty(self.layer)
        s.save(s.ctx)
        s.source(s.ctx,self.layer,0,0)
        s.paint(s.ctx,.96)
        s.restore(s.ctx)

def witness(t):
    d=t-31.2
    flinch=at(d,(0,0),(.29,.12),(.63,.9),(.79,.81),(1.39,1),(1.96,.89),(2.55,1))
    sx=185-32*flinch
    sy=523-12*sin(d*4.3)-7*flinch
    angle=at(d,(0,4),(.38,10),(.69,-8),(.95,-6),(1.33,9),(1.67,1),(2.06,9),(2.5,12))
    h=at(d,(0,2.1),(.38,3.8),(.83,4.41),(1.12,4.56),(1.4,4.684),(1.64,4.711),
       (1.85,4.766),(2.09,4.67),(2.45,4.676))
    x=sx+10+angle*.83
    y=sy-152+angle*.75
    q=L(sx+74,sy,304,653,ink,43)+L(304,653,379,623,ink,36)
    q+=L(sx+74,sy,304,653,'#883035',34)+L(304,653,379,623,'#833434',27)
    q+=P('M357 616 Q365 599 390 602 Q415 604 415 623 Q403 634 358 630Z','#b54f38',ink,4)
    q+=I('M380 610 q12 -1 12 16 M391 608 q12 0 12 17',ink,3)
    q+=actor.torso(2.2,sx,sy,1)
    q+=T(actor.head(h,1),x,y,angle)
    reach=window(d,.27,1.04)
    hx=mix(392-65*d,x+95-angle*.88,reach)
    hy=mix(487+d*39,y+76+.74*angle,reach)
    q+=actor.neararm(2.2,sx,sy,hx,hy,.14+.32*reach,1,-17-88*reach)
    return q

def lamp(t):
    d=t-1012/30
    power=at(d,(0,1),(1.11,.94),(1.25,1.14),(1.43,.67),(1.56,1),(1.76,.36),(1.89,.8),(2.06,0))
    sway=1.6*sin(3.43*t)
    z=G(E(0,0,311,372,u('ray')),opacity=.84*power)
    z+=I('M0 -209 C-140 -209 -105 -85 -85 -20 M0 -209 C140 -209 105 -85 85 -20',ink,7)
    z+=I('M-65 -176 Q-101 -143 -86 -90 M-7 -207 Q79 -212 88 -146','#ffb54b',2.2)
    z+=I('M0 -468 V-199 q0 20 13 9 q9 -9 -6 -12',ink,13)
    z+=I('M-4 -406 V-190','#ae5b37',3)
    z+=P('M-63 -88 Q-48 -118 -48 -143 H48 Q48 -118 63 -88Z',u('wood'),ink,5)
    z+=E(0,-144,52,10,u('metal'),ink,4)
    for i in range(-2,3):z+=R(19*i-4,-126,9,16,ink,rx=4)
    z+=P('M-62 -80 Q-52 -26 -67 31 Q-76 86 -42 106 H42 Q76 86 67 31 Q52 -26 62 -80Z','#2e3345',ink,4.2)
    z+=G(E(0,14,65,112,u('ray')),opacity=power)
    z+=P('M-39 94 L-31 70 H-17 V58 H17 V70 H31 L39 94Z',u('metal'),ink,4)
    z+=L(0,36,0,56,ink,9)
    z+=G(B(0,2,114,u('ray')),opacity=power)
    flame=F('M0 0 C-46 -15 -10 -46 -3 -101 Q6 -81 6 -51 L15 -65 Q41 -4 0 0Z','#ff8720')
    flame+=F('M0 -1 Q-30 -18 1 -76 Q4 -52 16 -36 Q25 -6 0 -1Z','#ffe841')+F('M-2 -3 Q-19 -19 0 -48 Q21 -7 -2 -3Z','#fffce4')
    z+=T(flame,0,42,5*sin(18*t)+13*(1-power),power,(1+.11*sin(25*t))*power)
    for i in range(3):
        z+=G(I(f'M0 37 q{17*sin(t*5+i)} -28 {9*cos(t*5+i)} -61 t{26*sin(i+t*2)} -64','#b3d2ee',2.4),opacity=.3*window(d,2.01,2.19)*(1-window(d,2.3,3.1)))
    z+=I('M-49 -56 Q-44 -13 -55 35 M-56 49 L-54 66','#ffe8b1',5)
    z+=I('M51 -39 Q48 4 57 42','#97ebff',3)
    for side in (-1,1):
        z+=T(I('M70 116 Q103 80 91 -27 Q89 -77 53 -83',ink,21)+
             I('M70 116 Q103 80 91 -27 Q89 -77 53 -83','#945433',12)+I('M93 60 Q101 -56 76 -65','#efac4c',3),0,0,0,side,1)
    z+=R(-78,-94,156,22,u('woodLight'),ink,4,10)+L(-63,-88,59,-88,gold,2.5)
    z+=P('M-60 97 Q-92 111 -87 153 Q0 178 87 153 Q93 109 60 97Z',u('wood'),ink,5)
    z+=E(0,99,66,8,'#b36836',ink,4)+E(0,153,87,11,'#3b1a2a',ink,4)
    z+=I('M-75 121 Q-60 110 -46 115 M-38 119 Q0 126 36 119',gold,3)
    z+=B(0,132,10,u('metal'),ink,3)+L(-4,133,4,131,ink,2)
    return T(z,253+4*sin(3*t),409,sway,1.1+.2*window(d,0,2.81)),power

def shot(s,t,key):
    if key=='street':
        d=t-29
        pano=window(d,.04,2.2)
        ox,oy,w,h=s.shoot('hamlet',1.125+.17*pano,.45+.138*pano,.469+.089*pano)
        if not hasattr(s,'bank'):s.bank=Bank(s)
        s.bank.draw(d,405+d*219+47*d*d,w/540,ox,oy)
        q=land.drift(t-26)+screen('#a2ddee',.50*(1-window(d,0,.26)))
        return q
    if key=='breath':
        p=window(t,31.28,33.6)
        z=1.37+.52*p
        ox,oy=270-(258-49*p)*z,480-(430-30*p)*z
        s.plate('room',ox,oy,.575*z)
        q=interior.setpieces(t,482,1)
        q+=G(R(289,197,135,418,'#8dc6ef'),opacity=.45+.21*p)
        q+=witness(t)
        q+=G(E(388,523,409,229,u('glo')),opacity=.12+.34*p)
        return T(q,ox,oy,0,z)+screen('#142952',.16*p)
    d=t-1012/30
    s.shoot('hamlet',1.25+.08*d,.48,.46)
    z,power=lamp(t)
    return screen('#06102b',.36+.44*(1-power))+z+screen('#131d3a',.46*(1-power))+screen('#131527',.73*window(d,2.52,3.1))

