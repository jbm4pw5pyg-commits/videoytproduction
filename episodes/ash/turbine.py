"""The hot gas path. Moving blades pass fixed guide vanes and accumulating deposits."""
from jet import *
def rail(y,sign):
    q=R(-600,-430,1750,430,u('night'))
    for i in range(-4,9):
        x=i*157
        q+=R(x,-340,150,318,u('panel'),nav,4,12)
        q+=R(x+9,-322,131,256,'#121831',nav,4,7)
        for j in range(6):
            q+=R(x+17,-300+34*j,112,20,u('shell'),nav,1.8,6)
        for j in range(3):q+=B(x+28+44*j,-42,7,u('mirror'),nav,2)
    q+=R(-566,-26,1639,33,u('steel'),nav,3)
    q+=R(-566,11,1639,9,'#729fc7',nav,2)
    q+=L(-566,14,1060,14,ice,2)
    return T(q,0,y,0,1,sign)

def section(s,t,name):
    v=interval(t,24.34,28.93)
    cooled=t>30
    f=interval(t,31.73,36.42)
    clog=ramp(v,.22,.85) if not cooled else 1
    heat=1-ramp(f,.0,.54) if cooled else .89+.084*sin(t*9)
    detach=ramp(t,34.92,35.64)
    blocked=clog*(1-detach)
    rng=random.Random(9217)
    q=R(-642,-301,1920,1660,u('iris'))
    q+=opacity(R(-550,195,1700,497,u('flame')),heat*.8)
    for i in range(21):
        a=rng.random()*6.28
        y=rng.uniform(251,629)
        speed=296+rng.random()*233
        x=(rng.random()*1350+t*speed)%1350-453
        c=ice if cooled else cream
        q+=opacity(I(f'M{x} {y} q85 {64*sin(5*t+a)} 199 0t198 0',c,rng.uniform(1,7)),.18*(1-blocked*.63))
    # Leading compressor rings and illuminated igniter opening.
    for i in range(3):
        x=-206+73*i
        q+=R(x,188,38,540,u('tube'),nav,3)
        for j in range(9):
            y=(j*67+385*t)%603+145
            q+=T(P('M-16 0 Q33 -50 61 -39L58 -3Q23 -5 -16 35Z',u('vane'),nav,3),x,y)
    q+=opacity(E(20,442,207,242,u('heat')),heat)
    # Rotor behind the vanes.
    for k in range(2):
        x=606+k*127
        q+=R(x-39,190,88,544,u('tube'),nav,4)
        for j in range(7):
            y=(j*114+(665 if not cooled else 212)*t)%798+42
            q+=T(P('M-66 -66 Q-2 2 76 -16L76 49Q-16 68 -66 -4Z',u('vane'),nav,4)+I('M-56 -52Q0 6 72 -9',ice,2),x,y)
    # Compressed flow lines deflect as deposits build.
    time=25.46+(min(t-25.46,1.78)+max(0,t-27.24)*.22 if not cooled else (t-31.73)*.29+.76*max(0,t-35.07)**2)
    for j in range(13):
        y=271+j*28
        x=(time*509+127*j)%1070-256
        if x>265 and blocked>.7 and j%2==1:continue
        color=ice if heat<.5 else '#fff0b7'
        q+=opacity(I(f'M{x} {y}q51 {-12*blocked} 117 -3 M{x+104} {y-9}l13 6l-12 5',color,2.4),.62-.27*blocked)
    # Four fixed guide vanes in section.
    for j in range(5):
        x=325+j*7;y=208+j*121
        vane=P('M-43 7 Q-56 -36 -7 -42 Q64 -46 198 61 Q205 75 186 71 Q72 4 2 27 Q-37 40 -43 7Z',u('vane'),nav,4)
        vane+=I('M-39 2Q-43 -38 -3 -36 Q68 -35 171 48',ice,3)
        vane+=I('M-13 18 Q61 -6 154 44','#263053',3)
        for h in range(6):vane+=B(10+h*18,-13+h*h*1.52,3.8,nav)+B(10+h*18,-15+h*h*1.52,1.4,aqua)
        q+=T(vane,x,y)
        for k in range(13):
            a=pi*(.48+1.04*k/12)
            r=clamp(clog*1.5-rng.uniform(0,.52))
            start=34.96+rng.random()*.52
            dt=max(0,t-start)
            ox=x+36*cos(a)-22*r+rng.gauss(0,4)
            oy=y-5+(30+19*r)*sin(a)
            if r>.01:
                rock=P('M-22 -8L-11 -18 L8 -17 L23 -7 L19 12 L5 17 L-22 8Z',u('carbon'),nav,1.2)
                rock+=opacity(F('M-22 -8L-11 -18 L8 -17 L23 -7 L19 12 L5 17 L-22 8Z','#ed5b18'),heat)
                rock+=I('M-19 -7 L-10 -15 L6 -15',cream if heat>.42 else '#b2c7dc',2)
                rock+=opacity(E(0,-1,42,38,u('heat')),.52*heat)
                q+=T(rock,ox+dt*dt*rng.uniform(500,1200)+39*dt,oy+dt*rng.uniform(-74,85),k*23+dt*416,r*(1-.38*min(1,dt*2)))
    # Entrained ash melts, then adheres to the leading edges.
    for i in range(99):
        start=rng.random()
        mass=rng.uniform(.36,1.36)
        h=rng.uniform(0,407)+244
        x=((start+t*(.57+mass*.79))%1)*697-376
        k=ramp(x,-61,195)
        tx=321-77*blocked
        x=min(x,tx)
        if cooled:continue
        if x>=tx:continue
        y=h+31*sin(3*t+i+3*k)
        particle=P('M-10 -1 L-3 -8 L7 -4 L9 4 L-4 8Z',u('carbon'),nav,1.6)
        particle+=opacity(B(0,0,16,u('heat'))+E(0,0,8,4,'#ffec93','#fb7014',1.4),k)
        q+=T(particle,x,y,i+t*250,mass)
    q+=rail(219,1)+rail(672,-1)
    q+=opacity(B(193,425,397,u('heat')),heat*.27)
    if not cooled:
        if name=='core':
            return view(q,-101+290*ramp(v,0,.26),451,1.05+.31*v,-7+6*v)
        return view(q,329+62*v,441-23*v,1.01+.41*ramp(v,.26,.92),6-10*v)
    z=1.1+.73*ramp(f,0,.47)-1.04*ramp(f,.7,1)
    return view(q,375-68*ramp(f,0,.46)+208*ramp(f,.7,1),438,z,-4+8*f)
