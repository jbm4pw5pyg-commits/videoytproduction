"""Combustion chamber cutaway. Fixed gas guide vanes and moving downstream rotor."""
from cut import *
import air
def section(s,t,name):
    cold=name in ('cool','free')
    t0=33.41 if cold else 26.22
    u0=t-t0
    f=interval(u0,0,4.7)
    heat=1-ramp(t,33.42,35.63)
    deposit=ramp(t,27.28,30.22)
    fracture=ramp(t,36.57,37.39)
    gap=deposit*(1-fracture)
    if not cold:
        zoom=1.27+.36*ramp(f,.4,.96)
        center=.268+.34*ramp(f,.02,.72)
    else:
        zoom=1.55+.41*ramp(f,.0,.58)-.80*ramp(f,.68,.99)
        center=.596-.021*ramp(f,0,.53)+.094*ramp(f,.6,.98)
    x,y,w,h=s.shoot('section',zoom,center,.452)
    z=w/540
    q=opacity(R(0,0,542,968,'#102748'),(1-heat)*.6)
    flow=R(-2,306,544,246,u('iris'))
    flow+=opacity(R(-2,305,544,249,u('flame')),.82*heat)
    rng=random.Random(7410)
    # Streamlines decelerate at the narrowed opening. The second row is rotating.
    speed=1 if t<28 else .34
    clock=min(t,28)+.34*max(0,t-28)+.64*max(0,t-37)
    for i in range(24):
        px=(rng.random()*900+clock*rng.uniform(243,460))%900-310
        py=309+rng.random()*235
        flow+=opacity(I(f'M{px} {py} q76 {18*sin(i+8*t)} 180 0 t220 0',cream if not cold else '#62ccff',rng.uniform(.7,4.6)),.27-.13*gap)
    for i in range(2):
        a=417+i*81
        flow+=R(a,299,48,272,u('tube'),nav,3)
        for j in range(7):
            by=(j*71+clock*435)%497+182
            flow+=T(P('M-25 -37Q4 4 73 -15L73 31Q4 44 -25 6Z',u('vane'),nav,1.8)+I('M-21 -29Q3 4 70 -10',ice,1.5),a,by)
    # Gas-path guide vanes and a rough, irregular glass crust along each leading edge.
    for j in range(5):
        a=282+j*4;b=304+j*62
        qv=P('M-25 2C-29 -22 -7 -28 18 -22 Q60 -12 119 35Q123 40 114 40Q58 8 26 10 Q-20 23 -25 2Z',u('steel'),nav,2.4)
        qv+=I('M-20 0 Q-24 -20 2 -20 Q34 -20 91 19',ice,2)
        qv+=I('M-14 10Q50 -2 88 23','#343347',1.8)
        qv+=opacity(P('M-21 1Q-25 -19 6 -19Q25 -18 50 -5Q22 6 -11 9Z','#ff7834','none'),heat*.48)
        for k in range(7):
            qv+=E(1+k*9,-8+.47*k*k,1.7,2.15,nav)
        flow+=T(qv,a,b)
        for k in range(15):
            phase=pi*(.38+1.24*k/14)
            start=36.56+rng.random()*.61
            dt=max(0,t-start)
            sz=clamp(1.34*deposit-rng.random()*.29)
            ox=a-6*sz+24*cos(phase)+rng.uniform(-5,5)
            oy=b+(17+9*sz)*sin(phase)+rng.uniform(-4,4)
            vx=rng.uniform(293,706);vy=rng.uniform(-88,88)
            rot=rng.uniform(.72,1.35)
            if sz<.01 or ox+dt*dt*vx>574:continue
            path='M-10 -5L-2 -10L6 -7L12 3L6 8L-5 10L-12 3Z'
            shard=P(path,u('carbon'),'#231521',.92)
            shard+=opacity(F(path,'#fa5810'),.93*heat)
            shard+=I('M-9 -4L-1 -8L4 -6',cream if heat>.48 else '#a59993',1.35)
            shard+=opacity(B(0,0,22,u('heat')),heat*.42)
            flow+=T(shard,ox+dt*dt*vx,oy+dt*vy,k*19+dt*592,sz*rot)
    if not cold:
        for i in range(128):
            a=rng.uniform(.44,1.46);h1=rng.uniform(311,544)
            px=((rng.random()+clock*a)%1)*452-148;py=h1+12*sin(t*9+i+.024*px)
            if px>260-gap*19:continue
            hot1=ramp(px,64,201)
            piece=P('M-5 -2L0 -5L4 0L1 4L-5 2Z',u('carbon'),nav,.82)
            piece+=opacity(B(0,0,11,u('heat'))+E(0,0,5,3,'#fffa8a','#ff7621',.7),hot1)
            flow+=T(piece,px,py,i*38+t*225,a)
    flow+=opacity(E(151,420,239,153,u('heat')),heat*.32)
    q+=mask('pathway','M0 306H540V551H0Z',flow)
    q+=L(0,306,540,306,'#fbd08f' if heat>.5 else '#647796',2)+L(0,552,540,552,'#8e684d',3)
    return T(q,x,y,0,z)
def volcano(s,t):
    v=interval(t,20.53,22.96)
    return air.mountain(s,19.66+3.18*v)
