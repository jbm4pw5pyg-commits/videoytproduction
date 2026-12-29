"""Camera, articulated figures and FX for The Rock. Uses the Studio SVG camera with an additional world coordinate system."""
import sys
sys.path.insert(0,'../nyos/short')
from stage import *
from render import text
sys.path.insert(0,".")
from edit import *
from html import escape
from PIL import Image
dk='#071419'; amber='#ffbc50'; ivory='#fff4d8'; teal='#82c7c1'; rust='#e45b31'
narrow='Nimbus Sans Narrow'
def tx(x,y,p,n=24,c=ivory,anchor='middle',font=narrow,w=700):
    return text(x,y,p,n,c,w,anchor,font)
def flag(x,y,p,n=16,col=amber):
    return G(R(x,y-17,4,18,col)+tx(x+11,y-2,p,n,ivory,'start','DejaVu Sans'))
def beam(x,y,r,length=800):
    ray=F(f'M0 -3 L{-length} -85 L{-length} 85 L0 3Z',u('light'))
    return T(ray,x,y,r)+B(x,y,28,u('ray'))+B(x,y,3,'#fff2bc')
def bars(w,h,spacing,off,bar):
    s=''
    for i in range(-1,int(w/spacing)+3):
        x=i*spacing+off%spacing
        s+=R(x,-10,bar,h+20,u('iron'))+L(x+bar*.2,0,x+bar*.2,h,'#584838',1)
        if i%2==1:s+=R(x-2,h*.2,bar+4,12,u('iron'))
    return s
def smear(x,y,a,b,al=.8):
    return G(E(x,y,a,b,u('shadow')),opacity=al)
def flecks(t,w,h,sea=False):
    s=''
    for i in range(39):
        k=1+(i%13)/7
        x=(i**3*37+t*(k*14 if not sea else -k*27)+9*sin(i+t))%(w+10)-5
        y=((i*7935.81+t*(4*k)+7*sin(t*1.8+i))%(h+5))
        s+=B(x,y,k*.56,'#ffc765' if not sea else '#b2eaed')
    return G(s,opacity=.33 if not sea else .18)
def waves(t,w,h,top,moon=.4,night=True):
    s=''
    for i in range(97):
        f=((i*0.618+t*.016)%1)**1.43
        x=((i**2*231.2+32*t*(1.7+f)+t*(5*i%11))%(w+160))-80
        y=top+f*(h-top)+sin(i+t*2.7)*6*f
        size=(1+sin(i*17+t*4))*.5
        length=6+(.4+f)*size*42
        c=('#fecc6e' if night else '#fff8cd') if abs(x-moon*w)<w*(.04+f*.08) else ('#659497' if night else '#f7d297')
        s+=I(f'M{x:.1f} {y:.1f} q{length*.5:.1f} {-4*size*f:.1f} {length:.1f} 0 l{-3*size:.1f} 1',c,.4+size*1.4)
    return G(s,opacity=.49)
def foam(t,x,y,size,c='#98c3bc'):
    a=''
    for i in range(48):
        f=(i*.618+t*1.8)%1
        a+=E(x+size*(.49-f*.92),y+cos(i)*f*15-f*(1-f)*(i%9)*11,(1-f)*3+.6,1+f,c)
    return G(a,opacity=.64)
def swell(t,x,y,k):
    s=''
    for i in range(-20,21):
        a,b=i*k/38,5*sin(i*.7+t*4)+3*sin(i*.4+t*2.4)
        s+=('M' if i==-20 else 'L')+f'{x+a:.1f} {y+b:.1f}'
    return F(s+f'l0 38 h{-k*1.06}Z',u('wash'))+I(s,'#7ba7a0',1.8)
# Non-identifying, backlit period uniforms. The pole of the elbow is always
# behind the torso and the pole of the knee always points towards the wall.
def joint(x,y,X,Y,r,sign):
    dx,dy=X-x,Y-y
    d=max(1,hypot(dx,dy))
    h=sqrt(max(0,r*r-.25*d*d))*sign
    return (x+X)/2+dy/d*h,(y+Y)/2-dx/d*h
def segment(x,y,X,Y,n,m,near):
    d=hypot(X-x,Y-y); shade='#223841' if near else '#0c1a21'
    path=f'M0 {-n}L{d*.42} {-n*.93} l-1 1 L{d-3} {-m}Q{d+m} 0 {d-1} {m}L{d*.65} {m+1}l-1 -1L0 {n} Q{-n} 0 0 {-n}'
    s=P(path,shade,'#071219',1.3)+F(f'M0 0L{d*.78} 1L{d*.52} -1 L{d} 0 L{d} {m} L0 {n}Z','#081821')
    if near:s+=I(f'M1 {-n+1}L{d*.4} {-n+1.6}M{d*.78} {-m+.9}l4 0M{d-8} {-m} l-5 4','#7b7961',.85)
    return T(s,x,y,degrees(atan2(Y-y,X-x)))
def climber(x,y,tm,k=1,watch=False):
    # 28-unit rung pitch. Hold for 63% of a stride, move foot only on the free phase
    q=tm*1.03
    bias=sin(2*pi*q)
    hip=4*bias+2*cos(q*4*pi)
    hy=6 if watch else -q*56-2.8*sin(4*pi*q)
    shx,shy=hip+8+sin(tm*3)*2,hy-45+sin(tm*4)
    far=near=''
    for side in (0,1):
        limb=''
        for arm in (0,1):
            v=q+(side-.5*arm)*.5
            v0=math.floor(v)
            j=clamp((v-v0-.60)/.4)
            off=-56*(v0+ease(j)-(side-.5*arm)*.5)-14
            X,Y=(35-11*sin(j*pi),off-63) if arm else (27-8*sin(j*pi),off+52)
            if watch:
                X,Y=((38+side*2,-25+side*3) if arm else (18-side*32,78))
            a,b=(shx,shy) if arm else (hip,hy)
            jx,jy=joint(a,b,X,Y,30 if arm else 40,1)
            limb+=segment(a,b,jx,jy,9 if arm else 11,7 if arm else 8,side)+segment(jx,jy,X,Y,7 if arm else 8,4.7 if arm else 6,side)
            if arm:limb+=E(X+2,Y,5,5,'#855537',dk,1)+I(f'M{X} {Y-4}l5 1m-2 2l4 1','#e2a563',1.2)
            else:limb+=T(P('M-6 -4L4 -4 Q8 2 15 3L16 7L-7 7Z','#060f14',dk,1)+L(7,3,14,4,'#a58155',1),X,Y)
        if side:near=limb
        else:far=limb
    body=P('M-11 -1L-14 -8L-11 -17L-14 -34 Q-13 -50 2 -51Q14 -50 15 -38 L12 -12L15 -4L10 3Z','#182e35',dk,2)+F('M-13 -31L5 -12L-7 -16L11 -5L-9 -6Z','#081821')+I('M-12 -36L-9 -47L1 -50M-12 -26L-11 -14M-9 -3L9 -4','#a28658',1.3)+R(-12,-5,25,4,dk)
    head=P('M-6 2L-6 -6Q-15 -19 -4 -24Q10 -28 11 -16L14 -10L11 -9L10 -3L5 -3L4 2Z','#594331',dk,1.4)+F('M-8 -5Q-16 -23 -5 -25Q8 -29 12 -18L2 -18L-1 -10Z','#0a1519')+I('M-10 -14Q-11 -28 7 -23M11 -16L14 -10L12 -9M9 -4L6 -3','#e5b274',1.2)+F('M6 -14L11 -15L8 -12Z',dk)
    body=T(body,hip,hy,10)+T(head,shx,shy-3,(-10+18*sin(2*tm) if watch else -17+6*sin(5*tm)))
    return T(far+body+near,x,y,0,k)
cutouts=[(18,20,477,503),(481,161,1042,391),(1044,4,1515,507),(1,623,579,898),(581,509,1001,991),(1010,545,1535,962),(0,115,561,479),(562,22,1020,501),(1100,17,1477,503),(1,524,499,1006),(500,540,1020,993),(949,508,1535,990)]
extras=''.join([grad('iron',['#030e14','#324044','#13232a','#02090e','#040f14','#835736'],False,across),grad('shadow',['#000405:1','#000405:.76','#010508:0'],True),grad('wash',['#143739','#0c3036:.5','#042021:0']),grad('light',['#f5e1ba:0','#ffdc99:.13','#ffe7ab:.49'],False,across),grad('dark',['#000708:0','#000607:.48','#010609:.88']),grad('left',['#061016:.99','#061016:.79','#061016:0'],False,across),grad('right',['#061016:0','#061016:.64','#061016:.99'],False,across),grad('slab',['#16323d','#06161c','#0c202a']),grad('brass',['#49301e','#b68d4d','#523a24','#151311']),grad('paper',['#e9c381','#9d7e53'])])
class Cam(Renderer):
    def __init__(self,short=False,res=1):
        self.short=short; self.W,self.H=(540,960) if short else (960,540)
        super().__init__(int(self.W*res),int(self.H*res))
        self.ratio=self.w/self.W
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
        self.rotate=fn('rotate',None,p,d)
        self.rc=fn('rectangle',None,p,d,d,d,d)
        self.mask=fn('clip',None,p)
        self.mv=fn('move_to',None,p,d,d)
        self.to=fn('line_to',None,p,d,d)
        self.filt=fn('pattern_set_filter',None,p,C.c_int)
        self.get=fn('get_source',p,p)
        for name in ('first','second','third','props','misc'):
            surf=self.open(f'assets/{name}.png'.encode())
            if self.status(surf): raise OSError('Missing artwork: '+name)
            self.plates[name]=surf
        self.cues=list(lines(short))
    def push(self,x,y,k=1,r=0):
        c=self.ctx
        self.save(c);self.translate(c,x*self.ratio,y*self.ratio)
        if r:self.rotate(c,r*pi/180)
        self.scale(c,k*self.ratio,k*self.ratio)
        return c
    def bg(self,n,z=1,cx=.5,cy=.5):
        w,h=self.W,self.H
        k=max(w/822,h/456)*z
        x=min(-7*k,max(w-829*k,w*.5-cx*836*k))
        y=min(-7*k,max(h-463*k,h*.5-cy*470*k))
        c=self.push(x,y,k)
        self.source(c,self.plates[('first','second','third')[n//4]],-836*(n%2),-470*(n//2%2))
        self.filt(self.get(c),4)
        self.paint(c,1);self.restore(c)
        return lambda u,v:(x+u*836*k,y+v*470*k)
    def prop(self,i,x,y,w,r=0,alpha=1):
        x1,y1,x2,y2=cutouts[i]
        c=self.push(x,y,w/(x2-x1),r)
        self.translate(c,-(x1+x2)/2,-(y1+y2)/2)
        if i in (10,11):
            pts=[(505,904),(960,536),(1024,549),(1024,641),(571,1000),(502,989)] if i==10 else [(949,720),(1055,710),(1055,508),(1535,508),(1535,992),(949,992)]
            self.mv(c,*pts[0])
            for pt in pts[1:]:self.to(c,*pt)
        elif i==0 and getattr(self,"broken",False):
            self.mv(c,18,20)
            for pt in [(478,20),(478,239),(416,240),(410,256),(412,259),(407,271),(414,281),(425,292),(477,298),(477,503),(18,503)]:self.to(c,*pt)
        else:self.rc(c,x1,y1,x2-x1,y2-y1)
        self.mask(c)
        self.source(c,self.plates['props' if i<6 else 'misc'],0,0)
        self.filt(self.get(c),4)
        self.paint(c,alpha)
        self.restore(c)
    def over(self,shapes):
        if not shapes:return
        d=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
           f'viewBox="0 0 {self.W} {self.H}"><defs>{defs}{extras}</defs>{shapes}</svg>').encode()
        h=self.new(d,len(d),None)
        if not h: raise RuntimeError('invalid SVG')
        try:
            if not self.render(h,self.ctx,C.byref(self.viewport),None): raise RuntimeError('render error')
        finally: self.free(h)
    def pixels(self):
        self.flush(self.surface)
        return C.string_at(self.data(self.surface),self.w*self.h*4)
    def still(self):return Image.frombytes('RGB',(self.w,self.h),self.pixels(),'raw','BGRX')
