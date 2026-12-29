"""Landscape camera, rolling cloud, animated surface and birds."""
from stage import *
import subprocess, tempfile
import numpy as np

class Mist:
    def __init__(self,stage):
        with tempfile.TemporaryDirectory() as work:
            lib=Path(work)/'mist.so'
            subprocess.run(['c++','-std=c++17','-O3','-ffast-math','-fopenmp','-fPIC','-shared',str(DIR/'mist.cpp'),'-o',str(lib)],check=True)
            self.dll=C.CDLL(str(lib))
        self.dll.init_noise()
        self.dll.render_mist.argtypes=[C.c_void_p,C.c_int,C.c_int]+[C.c_float]*5
        self.dll.render_mist.restype=None
        self.pix=np.zeros((stage.h,stage.w,4),np.uint8)
        f=stage.c.cairo_image_surface_create_for_data
        f.argtypes=[C.c_void_p]+[C.c_int]*4
        f.restype=C.c_void_p
        self.layer=f(self.pix.ctypes.data,0,stage.w,stage.h,stage.w*4)
        self.dirty=stage.c.cairo_surface_mark_dirty
        self.dirty.argtypes=[C.c_void_p]
        self.stage=stage

    def draw(self,t,front,zoom,ox,oy):
        s=self.stage
        s.flush(self.layer)
        self.pix.fill(0)
        self.dll.render_mist(self.pix.ctypes.data,s.w,s.h,t,front,zoom*s.ratio,ox*s.ratio,oy*s.ratio)
        self.dirty(self.layer)
        s.save(s.ctx)
        s.source(s.ctx,self.layer,0,0)
        s.paint(s.ctx,.92)
        s.restore(s.ctx)

def water(t):
    rng=random.Random(995)
    q=''
    for i in range(108):
        y=rng.uniform(304,438)
        x=666+rng.gauss(0,24)
        s=.5+.5*sin(i+t*8)
        w=rng.uniform(2,25)*s
        q+=G(L(x-w,y+2*s,x+w,y+2*s,'#fff8cf',rng.uniform(.5,2)),opacity=s*.93)
        if i%7==0:q+=G(B(x,y,s*11,u('ray')),opacity=s)
    for i in range(53):
        x=rng.uniform(180,840)
        y=rng.uniform(327,417)
        s=.5+.49*sin(i+t*4)
        q+=G(E(x+i%5*s,y,s*rng.uniform(3,27),.85,'#a8fbff'),opacity=s*.38)
    # Concentric disturbance in the water around the source.
    for i in range(6):
        ratio=((t-5.31)*.48+i/6)%1
        radius=229*ratio
        h=radius*.246
        q+=G(E(506,389,radius,h,'none','#a0f4ff',1+ratio*2),opacity=.8*(1-ratio)**1.4)
        q+=G(I(f'M{506-radius*.82} {389+h*.64} q{radius*.72} {h*.58} {1.19*radius} {h*.24}','#ebfeff',1.8),opacity=.91*(1-ratio))
    for j in range(81):
        now=((t-5.43)*rng.uniform(.66,1.42)+rng.random())%1
        x=506+rng.gauss(0,32)*(1+.9*now)
        y=389+rng.gauss(0,7)-sin(pi*now)*rng.uniform(1,21)
        q+=G(B(x,y,rng.uniform(.52,2.7)*sin(pi*now),'#d7ffff'),opacity=.7)
    return q

def birds(t):
    flock=''
    rng=random.Random(159)
    for i in range(11):
        dt=t-5.48-.064*i
        if dt<0:continue
        side=-1 if i%3 else 1
        x=463+side*(45+dt*rng.uniform(107,210))+rng.uniform(-65,75)
        y=405-122*dt-rng.uniform(45,96)*sin(dt*1.72)-dt*rng.uniform(8,60)
        wing=sin(dt*14+i*6)
        g=f'M-19 {-13*wing} Q-10 {-6-12*wing} 0 -2 Q11 {-8-11*wing} 20 {-13*wing} Q8 {-2-8*wing} 3 2 L1 5 L-3 2 Q-6 {-8*wing} -19 {-13*wing}Z'
        scale=(.3+dt*.37)*rng.uniform(.71,1.25)
        flock+=T(F(g,'#090d2b'),x,y,side*12,scale)
    return flock

def drift(t):
    q=''
    rng=random.Random(222)
    for i in range(19):
        tt=(t-2.25)*.75+rng.random()
        x=(rng.uniform(-110,560)+125*tt)%670-65
        y=(rng.uniform(-80,940)+180*tt+sin(tt*5)*32)%1130-80
        s=rng.uniform(.2,.8)*(1+.3*tt)
        leaf=F('M-11 0 Q-3 -7 11 0 Q0 8 -11 0Z',rng.choice(('#10293d','#233431','#db922c','#ffc662')))
        q+=T(leaf,x,y,tt*293,s,s*(.62+.49*sin(tt*11)))
    return q

def vista(stage,mist,t):
    if t<5:
        zoom=at(t,(2.14,1.25),(2.42,1.16),(2.65,1.135),(3.84,.855),(4.5,.861))
        cx=at(t,(2.15,536),(2.74,622),(3.64,648),(4.52,608))
        cy=at(t,(2.16,845),(2.6,882),(3.46,917),(4.49,923))
        front=692+194*(t-2.15)+60*(t-2.15)**2
        time=t
    else:
        zoom=at(t,(5.5,1.57),(5.67,1.52),(6.68,.67),(7.22,.655),(8,.668))
        cx=at(t,(5.54,530),(6.75,550),(8,555))
        cy=at(t,(5.5,385),(5.68,390),(6.65,720),(7.22,737),(8,725))
        front=1360+111*(t-5.5)
        time=4.4+.34*(t-5.5)
    ox,oy=270-cx*zoom,480-cy*zoom
    stage.plate('valley',ox,oy,zoom)
    if t>=5:
        stage.composite(T(water(t),ox,oy,0,zoom))
    mist.draw(time,front,zoom,ox,oy)
    z=''
    if t<5:
        z+=drift(t)
        # Reverse view through the window, jambs pass out of shot.
        enter=1-window(t,2.16,2.51)
        if enter>0:
            jamb=-139+194*enter
            z+=R(jamb-219,-1,220,963,'#301323')+R(jamb-6,-1,8,965,'#914827')
            z+=R(680-187*enter,-1,160,965,'#241228')+R(680-187*enter,-1,6,965,'#633537')
            z+=R(-1,970-104*enter,542,195,u('woodDark'))+R(-1,970-104*enter,542,6,'#a7522a')
            z+=R(-1,-183+126*enter,542,103,u('woodDark'))
    else:
        z+=T(birds(t),ox,oy,0,zoom)
        rng=random.Random(865)
        for i in range(43):
            x=ox+zoom*rng.uniform(98,982)
            y=oy+zoom*rng.uniform(7,94)
            r=(.55+.45*cos(i+t*6))**4
            z+=G(B(x,y,6*r,u('ray')),opacity=.8)
    return z

