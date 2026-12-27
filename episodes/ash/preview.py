from cabin import *
from deck import *
def draw(s,n):
    t=n/30
    name=shots[shot(t)][0]
    if name in ('wake','eyes','home'):q=cabin(s,t,name)
    elif name in ('glass','fan','flare','ignition'):q=wing(s,t,name)
    elif name in ('panel','deck','fall','relight','loss'):q=cockpit(s,t,name)
    elif name in ('nose','coast','clear','final','touch'):q=sky(s,t,name)
    elif name=='eruption':q=mountain(s,t)
    else:
        from turbine import section
        q=section(s,t,name)
    q+=haze(u('edge'),.8)+opacity(R(-1,561,542,403,u('deep')),.58)
    q+=captions(t)
    return s.composite(q)
if __name__=='__main__':
    s=Camera(270)
    for v in sys.argv[1:]:
        n=round(float(v)*30)
        draw(s,n)
        s.png(s.surface,f'../../../scratch/ash/q{n:04}.png'.encode())
