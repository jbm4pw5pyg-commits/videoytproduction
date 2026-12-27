"""Film camera, aircraft-local 3D lighting, pinhole lens and timing."""
import sys
from pathlib import Path
V2=Path(__file__).resolve().parent
sys.path.insert(0,str(V2.parent))
from studio import *
import studio
from jet import grit
import tempfile
class Lens(Camera):
    def __init__(self,width=540):
        super().__init__(width)
        for path in (V2/'assets').glob('*.png'):
            with Image.open(path) as im:self.sizes[path.stem]=im.size
            self.plates[path.stem]=self.open(str(path).encode())
            if self.status(self.plates[path.stem]):raise OSError(path)
        # 2x spatial samples for thin edges, wing lights, window rows and moving blades.
        self.size=width*2
        self.buf=np.zeros((self.size*16//9,self.size,4),np.uint8)
        self.plates['body']=self.c.cairo_image_surface_create_for_data(self.buf.ctypes.data,0,self.size,self.size*16//9,self.size*4)
        self.c.cairo_get_source.argtypes=[C.c_void_p]
        self.c.cairo_get_source.restype=C.c_void_p
        self.c.cairo_pattern_set_filter.argtypes=[C.c_void_p,C.c_int]
        self.c.cairo_rectangle.argtypes=[C.c_void_p]+[C.c_double]*4
        self.c.cairo_arc.argtypes=[C.c_void_p]+[C.c_double]*5
        for key in ('clip','close_path','new_path'):
            getattr(self.c,'cairo_'+key).argtypes=[C.c_void_p]
        self.c.cairo_surface_mark_dirty.argtypes=[C.c_void_p]
    def glass(self,x,y,w,h,r):
        self.save(self.ctx)
        self.scale(self.ctx,self.ratio,self.ratio)
        self.c.cairo_new_path(self.ctx)
        for i,(a,b) in enumerate([(x+w-r,y+r),(x+w-r,y+h-r),(x+r,y+h-r),(x+r,y+r)]):
            self.c.cairo_arc(self.ctx,a,b,r,(i-1)*pi/2,i*pi/2)
        self.c.cairo_close_path(self.ctx);self.c.cairo_clip(self.ctx)
        self.scale(self.ctx,1/self.ratio,1/self.ratio)
    @cached_property
    def engine(self):
        with tempfile.TemporaryDirectory() as work:
            lib=Path(work)/'plane.so'
            subprocess.run(['c++','-std=c++17','-O3','-ffast-math','-fPIC','-shared',str(V2/'aircraft.cpp'),'-o',str(lib)],check=True)
            dll=C.CDLL(str(lib))
        dll.drawplane.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p]
        dll.drawplane.restype=None
        return dll
    def aircraft(self,t,pos,look,fov=620,xy=(270,440),bank=0,blue=0,gear=0,roll=0,pov=0,draw=True):
        # Continuous integrated fan angles. Residual windmilling even in an unpowered glide.
        spin=[]
        for i,(cut,start) in enumerate(((8.02,43),(6.81,43.18),(7.81,42.66),(5.64,41.49))):
            def soft(x):return max(0,x)-.41*(1-exp(-max(0,x)/.41))
            a=t*24-20.3*soft(t-cut)+20.3*soft(t-start)
            if i==1:a-=20.3*soft(t-45.02)
            spin.append(a+i*1.03)
        params=np.array([*pos,*look,bank,fov,*xy,t,blue,gear,roll,pov,*spin],np.float32)
        pins=np.zeros((28,2),np.float32)
        self.flush(self.plates['body'])
        self.engine.drawplane(self.buf.ctypes.data,self.size,self.size*16//9,params.ctypes.data,pins.ctypes.data)
        self.c.cairo_surface_mark_dirty(self.plates['body'])
        if draw:
            self.save(self.ctx)
            self.scale(self.ctx,.5,.5)
            self.source(self.ctx,self.plates['body'],0,0)
            self.c.cairo_pattern_set_filter(self.c.cairo_get_source(self.ctx),1)
            self.paint(self.ctx,1.)
            self.restore(self.ctx)
        return pins.astype(float)
