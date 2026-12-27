"""Flight deck instruments. Dial positions are illustrative, not flight data."""
from air import *
@lru_cache(None)
def markings(unit):
    q=B(0,0,66,u('mirror'),nav,3)+B(0,0,60,'#0d1426',nav,3)
    q+=I('M-42 26 A49 49 0 1 1 42 26','#f6e1bf',1.8)
    q+=I('M39 -28 Q59 -1 42 26','#fa513e',5)
    for i in range(25):
        a=-120+i*10
        q+=T(L(0,-49,0,-40 if i%4==0 else -45,cream,2),r=a)
        if i%4==0:
            q+=text(32*sin(a*pi/180),4-32*cos(a*pi/180),str(i//4*2),11,ice,600,'middle')
    q+=text(0,37,unit,10,'#93b7d3',600,'middle')
    return q
def gauge(val,unit='N1'):
    q=markings(unit)
    q+=T(P('M-4 12L-2 -42L0 -47 L3 -41 L4 12Z',cream,nav,1.3),r=-112+212*val)+B(0,0,8,u('metal'),nav,2)
    return q

def board(t,kind):
    if kind=='panel':vals=[1-ramp(t,a,a+.48) for a in (8.22,6.65,8.06,5.21)]
    else:vals=[ramp(t,a,a+.46) for a in (41.24,41.45,40.77,39.46)]
    if kind=='loss':vals[1]*=1-ramp(t,42.66,43.32)
    q=R(-82,-81,829,882,u('panel'),nav,6,25)
    q+=R(-4,5,605,63,nav,rx=7)+label('ENGINES',295,49,32,cream)
    for i,val in enumerate(vals):
        x=i*149+76
        q+=R(x-69,79,139,513,'#252946',nav,3,7)
        q+=R(x-58,98,116,43,nav,rx=5)
        active=val>.6
        color='#79fbca' if active else '#ff6b46'
        q+=R(x-51,104,102,31,color,nav,1,3)
        q+=text(x,127,'RUN' if active else 'OFF',22,nav,800,'middle')
        q+=T(gauge(val*(1+.012*sin(t*16+i*7)),'N1'),x,227)
        q+=T(gauge(val*(.93+.015*sin(t*22+i*5)),'N2'),x,373)
        q+=R(x-49,452,98,52,'#0c1828','#6c84a8',2,5)
        q+=text(x,487,str(i+1),32,cream,800,'middle')
        q+=R(x-56,535,112,32,nav,rx=7)
        for k in range(8):q+=R(x-50+k*13,539,10,23,'#72ffcf' if val*8>k else '#39364e',rx=2)
        q+=B(x-58,89,3,u('steel'))+B(x+58,89,3,u('steel'))
        if not active:q+=opacity(B(x,125,109,u('heat')),.34+.14*sin(t*10))
    q+=R(-64,633,736,190,u('night'),nav,5,21)
    for i in range(7):
        x=i*106-14
        q+=B(x,699,38,u('mirror'),nav,3)+B(x,699,29,'#14223c',nav,2)
        q+=T(R(-5,-33,10,46,cream,nav,1,3),x,699,i*82)
    return q
def cockpit(s,t,name):
    if name in ('panel','loss','relight'):
        s.shoot()
        q=board(t,name)
        if name=='panel':
            v=ramp(t,6.39,7.99)
            return R(-5,-5,550,970,u('night'))+view(q,226+74*v,247+43*v,1.48-.68*v,-6+7*v)
        if name=='relight':
            v=ramp(t,40.7,42.05)
            return R(-5,-5,550,970,u('night'))+view(q,401-107*v,241+43*v,1.15-.33*v,4-4*v)
        v=ramp(t,42.18,43.5)
        return R(-5,-5,550,970,u('night'))+view(q,300-75*v,272-70*v,.82+.89*v,3*v)
    if name=='fall':
        s.shoot()
        q=R(-100,-100,830,1230,u('panel'))
        r=interval(t,36.42,38.9)
        val=37000-25000*((.5-.5*cos(r*pi))*.71+.29*r)
        a=B(0,0,211,u('mirror'),nav,7)+B(0,0,190,'#0b1124',nav,6)
        for j in range(50):
            ang=j*7.2
            a+=T(L(0,-179,0,-157 if j%5==0 else -168,cream,5 if j%5==0 else 2.4),r=ang)
            if j%5==0:
                a+=text(138*sin(ang*pi/180),12-138*cos(ang*pi/180),str(j//5),32,ice,800,'middle')
        a+=R(-91,-92,182,55,'#1b2437','#d7e6ff',3,5)
        a+=text(0,-51,f'{round(val/100)*100:,}',39,'#9bffcc',800,'middle')
        a+=text(0,87,'ALT    FT',21,cream,800,'middle')
        a+=T(P('M-8 43L-6 -144L0 -174L6 -144L8 43Z',cream,nav,2),r=360*val/10000)
        a+=B(0,0,18,u('metal'),nav,5)
        q+=T(a,270,423)
        for j in range(4):
            q+=T(gauge(.47+.25*sin(t*4+j),'V/S'),j*171,93,0,1.22)
            q+=T(gauge(.17+.08*sin(t*5+j)),j*171,838,0,1.26)
        q+=opacity(B(122,743,466,u('mag')),.62)
        return view(q,270,422,1.03+.16*r,4-6*r)
    v=interval(t,16.12,19.66)
    s.shoot(z=1.19,cx=.42+.14*v,cy=.53)
    s.cloud(t,1,.46+.35*v)
    q=opacity(grit(t,223,450,'#b3d2e6'),.42)
    f=.2+.8*max(hz(v,a,.068) for a in (.06,.26,.38,.72,.92))
    q+=opacity(lightning(t,[(129,224,1.21),(318,241,1.83),(51,490,-.84),(514,378,-2.67),(182,540,-1.23),(329,557,-1.41)],14),f)
    q+=opacity(B(193,353,294,u('bolt')),f*.68)
    q+=P('M-130 -29 L-15 115H589L733 -228Z',u('pad'),nav,4)
    q+=R(-117,-102,806,271,u('panel'),nav,9,23)
    for i in range(11):
        q+=T(R(-28,-20,56,120,'#14253b',nav,4,6)+B(0,12,16,u('mirror'))+R(-6,4,12,38,cream,rx=5)+R(-18,68,36,13,orange if i%3 else '#852e3b',rx=3),i*64-52,43)
    q+=P('M-100 195L-100 83L798 94L727 201 L489 224L520 542 L628 538V631H-50V554H-32L41 207Z M87 219L14 551L470 547L431 221Z',u('panel'),nav,6)
    q+=I('M8 547L86 214H436L473 547',nav,13)+I('M7 542L82 212H437','#8497ad',3)
    q+=I('M398 558 L188 527L70 521M103 508L324 532',nav,6)
    q+=R(-75,592,763,703,u('night'),nav,7,33)+R(-95,570,793,37,u('pad'),nav,6,15)
    for i in range(7):
        q+=T(gauge(.5+.08*sin(4*t+i),'V/S'),i*115-71,729,0,.81)
        q+=T(gauge(.09+.08*sin(8*t+i)),i*115-71,849,0,.81)
        q+=R(i*114-59,616,82,27,'#f96140' if i in (2,3,4,5) else '#7affdd',nav,5,4)
    q+=opacity(B(298,621,317,u('mag')),.66)
    return view(q,266+22*v,453-68*v,1.024+.45*v*v,1.4*sin(t*3))
