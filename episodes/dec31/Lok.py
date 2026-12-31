from common import *
iron='#172028'
br='#c79754'
red='#982f1c'
@lru_cache(None)
def wheel(r):
    a=B(0,0,r,iron,'#9b9990',2)+B(0,0,r-3,'#201f20',red,2)
    for i in range(12):a+=T(R(-1.5,-r+4,3,r-4,'#a84325'),r=i*30)
    return a+F(f'M{-r*.66} -5 q{r*.66} {-r*1.22} {r*1.32} 0Z',u('steel'))+B(0,0,5,u('brass'))
@lru_cache(None)
def base(name):
    z=R(-117,-69,177,52,u('ron'),iron,2,9)+R(-102,-90,26,24,u('steel'),iron,2,4)
    z+=P('M-108 -87 L-120 -123 L-84 -123 L-94 -87Z',u('steel'),iron,2)+R(-119,-124,36,8,iron,br,1)
    z+=R(-132,-88,20,23,iron,br,1,3)+R(-134,-84,6,15,gold)+E(-134,-77,44,33,u('ray'))
    for x in [-68,-12,28]:z+=R(x,-71,3,56,u('amber'))
    for x in [-47,8]:
        z+=R(x-11,-86,22,19,u('steel'),iron,1,2)+E(x,-86,11,5,u('brass'))+R(x-11,-73,22,3,br)
    z+=R(45,-107,76,89,u('rust'),iron,2,2)+R(37,-113,92,8,iron,br,1,2)
    for x in [51,84]:
        z+=R(x,-100,29,37,'#13232a',br,1,3)+R(x+13,-99,2,35,br)+R(x,-83,29,1,br)+F(f'M{x+1} -98h10v22Z','#626e68')
    z+=title(name,83,-43,12,66,gold,0,True)+R(-139,-25,268,12,iron,br,1)+R(-130,-11,227,11,u('ron'))
    for i in range(30):z+=B(-122+8*i,-20,1,br)
    for i in range(9):z+=L(-135+i*3,-14,-169+i*5,42,red,3)
    z+=L(-171,42,-126,42,iron,4)+R(-119,-9,48,25,u('ron'),iron,1,3)
    z+=R(124,-16,151,15,iron)+R(137,-64,132,48,u('ron'),iron,2,4)+R(142,-59,122,37,'none',br,1)
    for i in range(20):z+=B(146+5*i,-66-(i*13)%14,8,'#543522','#25201b',1.2)
    return z
def engine(x,y,s,rev,d,name='TEXAS',cars=0,off=0):
    a=base(name if rev==1 else '')
    for j in range(cars):
        x0=283+j*176+off
        a+=R(x0,-100,168,88,u('rust'),iron,3)+R(x0-4,-105,176,7,iron)+R(x0,-23,167,10,iron)
        for i in range(17):a+=L(x0+4+i*10,-98,x0+4+i*10,-25,'#4e251c',1)
        a+=R(x0+52,-95,65,68,u('rust'),br,1)+L(x0+54,-94,x0+115,-26,br,3)
        for i in (21,52,119,150):a+=T(wheel(16),x0+i,29,r=d/16*57.296)
    for xx in [-108,-72,160,197,245]:a+=T(wheel(16),xx,29,r=d/16*57.296)
    for xx in [-20,47,114]:a+=T(wheel(32),xx,13,r=d/32*57.296)
    h=13+19*sin(d/32);v=19*cos(d/32)
    a+=L(-20+v,h,114+v,h,iron,7)+L(-20+v,h,114+v,h,'#c7c7bc',4)
    for xx in (-20,47,114):a+=B(xx+v,h,4,u('brass'),iron,1)
    piston=-20+v-math.sqrt(77**2-(h-5)**2)
    a+=L(-114,5,piston,5,'#c9c4a8',4)+L(piston,5,-20+v,h,iron,7)+L(piston,5,-20+v,h,'#b99156',4)+B(piston,5,4,br)
    if rev==-1:a=a.replace('GENERAL','').replace('TEXAS','')+T(title(name,0,0,12,66,gold,0,True),83,-43,0,-1,1)
    return T(a,x,y,0,s*rev,s)
def run(t,x=255,dir=1,rev=1,zoom=1,spd=235,offset=0,cars=0,y=554,off=0):
    d=spd*t*dir
    z=''
    for i in range(13):
        f=(t*.41+i/13)%1
        z+=T(E(0,0,15+f*97,12+f*76,u('haze')),x+zoom*(-102*rev+(18*cos(9*f)-f*(spd*dir*1.28+60))),y-zoom*(170+182*f),a=.8*(1-f**3))
    z+=R(-3,y+1,550,54,'#2c221f')+R(-3,y-3,550,15,u('ron'))
    for i in range(58):
        pos=i*11-d%33-23
        z+=E(pos,y+23+10*sin(i%3*3),9,7,'#504039' if i%3 else '#151516')
    z+=R(-4,y+38,550,16,u('ron'))
    for j in range(22):z+=R(j*30-30-d%30,y+4,19,10,'#483128',iron,.7)
    z+=L(-5,y,548,y,'#bcb8a8',2)
    z+=engine(x,y-45*zoom,zoom,rev,(d+offset)/zoom*rev,'TEXAS' if rev==1 else 'GENERAL',cars,off)
    for i in range(5):
        v=(t*1.2+i*.2)%1
        z+=T(E(0,0,15+42*v,22+26*v,u('haze')),x-zoom*rev*100-dir*v*98,y-22-32*v,a=.6*(1-v))
    return z
def gauge(t):
    x=278;y=373
    a=''
    for j in range(41):
        a+=T(L(0,-195,0,-169 if j%5==0 else -181,gold if j>32 else white,4 if j%5==0 else 1.8),r=-128+j*6.4)
    for j in range(9):
        r=(-128+j*32)*pi/180;a+=title(str(20*j),144*sin(r),-144*cos(r)+8,22,46,white,0,True)
    p=window(t,58.4,61.63)
    a+=title('STEAM',0,-44,23,130,gold,0,True)+title('PRESSURE',0,77,21,157,white,0,True)
    a+=T(F('M-10 42 L-5 -80 L0 -185 L6 -80 L10 42Z','#fa883c'),r=72-199*p+1.6*sin(t*23))+B(0,0,21,u('brass'),br,2)
    return T(a,x,y)
def scene(st,t):
    if 58.2<=t<61.86:
        plate(st,0,2,0,-.01,0,1,0);return gauge(t)
    if 54.64<=t<58.2:
        plate(st,0,5,t,-.03);return dust(t,64,True)+T(E(252,559,218,162,u('ray')),a=.59+.22*sin(t*24))
    if 3.42<=t<6.85 or 21<=t<28 or 31.7<t<34.6 or 61.86<=t<65.6:
        plate(st,0,1,t,.31,.06,1.08)
        a=dust(t,15)
        if t<6.85 or 24.41<t<28:
            for j in range(10):
                q=(t*3-j*.46)%6
                if q<1.6:a+=T(R(-7,-15,14,25,navy,rx=5)+R(-6,13,12,6,navy),238+44*(j%2)-3*j,622-j*35,-8,1-j*.044,a=.82*(1-q/1.6))
        if 21<=t<24.41:a+=chip('THE SUPPLY LINE   /   GEORGIA')
        if 31<t<35:a+=chip('ONE TRACK   /   TWO DIRECTIONS')
        return a
    if 40.62<=t<45.12:
        plate(st,0,3,t,.0,.13)
        a=''
        for j in range(20):
            y=740-j*20
            a+=R(35+j*8,y,480-j*16,10,'#442e21',iron)
        for xx,X in [(118,238),(420,305)]:
            if xx==420:a+=L(xx,743,375,630,u('steel'),16)+L(330,476,X,353,u('steel'),10)
            else:a+=L(xx,743,X,353,u('steel'),13)
        return a+chip('A RAIL IS MISSING')
    station=6.85<=t<17 or 34.6<=t<39.28
    k0=0 if station else 3
    if (0,k0) not in st.plates:plate(st,0,k0,t,0,0,1.02)
    # Anchor the optical plane of the rails and fill the lower foreground.
    pos=210+190*sin(.53*t) if not station else 155+20*sin(t*.4)
    st.plate((0,k0),-pos, (577-820 if station else 556-827),960/1250)
    st.composite(R(0,551,540,132,u('lowDark'))+R(0,683,540,277,'#040714')+T(R(0,0,540,280,u('topDark')),0,683))
    if station:
        if t>34:
            a=run(t,196,1,-1,.64,0,cars=1,y=536)
            tx=622-((t-34.6)*953)%1478
            return a+run(t,tx,-1,1,1.14,0,offset=tx,cars=2,y=621)+chip('KINGSTON   /   THREE TRAINS')
        x=151+32*max(0,t-14.4)**2
        return run(t,x,1,-1,.83,0,x,3,568,0)+chip('GEORGIA   /   APR 12, 1862')
    if 28<=t<30:
        x=(t-28)*306-77
        a=R(0,546,540,48,u('ron'))+R(x-113,483,226,19,u('rust'),iron,4)+L(0,546,540,546,iron,6)
        for p in [-68,68]:a+=T(wheel(22),x+p,524,r=x/22*57.3)
        return a
    if t>=65.6:
        return run(t,610-(t-65.6)*286,-1,1,.85,0,offset=-(t-65.6)*286,cars=3)
    rev=-1 if 17<=t<21 or 29.99<t<40.6 else 1
    d=-1 if 45<t<51.73 else 1
    speed=260 if d>0 else 123
    x=258+58*sin(.98*t);z=1.38 if t<3.42 or t>51.73 else .94
    a=run(t,x,d,rev,z,speed,58*sin(.98*t),3 if rev<0 or d<0 else 0)
    pole=(t*-speed*d*1.6)%820-123
    a+=T(R(-7,-100,14,832,u('rust'))+R(-54,200,108,11,iron)+L(-800,240,900,175,iron,2),pole,0)
    if 45.1<t<50.5:a+=chip('TEXAS   /   SOUTHBOUND')
    if t<3.4 or 51.8<t<54.6:a+=chip('REVERSE   →   NORTH')
    return a
