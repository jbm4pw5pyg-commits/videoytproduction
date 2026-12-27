"""Flight deck: three-dimensional context, panel lighting, crew and instrument movement."""
from cut import *
import air
def readings(t):
    return [(.895+.012*sin(t*9+j*2))*(1-.89*ramp(t,fail,fail+.59)+.77*ramp(t,run,run+.47)-(.76*ramp(t,44.91,45.55) if j==1 else 0)) for j,(fail,run) in enumerate([(8.03,42.89),(6.82,43.12),(7.87,42.57),(5.69,41.33)])]

@lru_cache(None)
def disc(size):
    q=B(0,0,1.005,'#191419')+B(0,0,.962,'none','#a26638',.034)
    for k in range(31):
        a=k*9-134
        q+=T(L(0,-.86,0,-(.69 if k%5==0 else .78),'#f8cb86',.041 if k%5==0 else .028),r=a)
    q+=I('M.59 -.69 Q.85 -.47 .89 -.12','#df6536',.055)
    if size:
        for i in range(1,6):
            a=(-134+45*i)*pi/180
            q+=T(text(0,5,str(i*2),14,'#f9d49b',600,'middle'),.56*sin(a),-.56*cos(a),0,.012)
    q+=opacity(F('M-.88 -.18 Q-.58 -1.16 .51 -.71 L-.18 -.3 L-.85 .1Z','#ffe8d6'),.092)
    return q
def dial(x,y,r,v,detail):
    d=disc(detail)+T(P('M-.043 .24L-.03 -.63L0 -.84L.048 -.66L.051 .24Z','#ffd785','#0b0b16',.016),r=-127+194*v)
    d+=B(0,0,.122,'#e3ac5e',nav,.049)+B(0,-.013,.051,'#ffd991')
    return T(d,x,y,0,r)
def moving(t,close):
    q=''
    for i,val in enumerate(readings(t)):
        x=(109,170.8,232.3,293.5)[i] if close else (435.4,497.3,558.8,620)[i]
        ys=(270.6,341.9,412.8) if close else (696.8,747.9,797.1,846.8,898.1)
        radius=26.2 if close else 20.25
        for j,y in enumerate(ys):
            v=val*(1-j*.064)+.068*j+.013*cos(7*t+2*i+1.4*j)
            q+=dial(x,y,radius,clamp(v),close)
        if close:
            b=.41+.59*(.5+.5*cos(t*9+i))
            xx=157.4+29.46*i
            q+=R(xx-12,465,24,16,'#25160e','#715030',.84,2)
            q+=R(xx-10,467,20,12,'#ff6921' if val<.45 else '#78431c',rx=1)
            q+=opacity(B(xx,473,37,u('heat')),b if val<.45 else 0)
            q+=T(text(0,0,str(i+1),9,'#ffdea5',800,'middle'),xx,476)
        else:
            q+=opacity(B(x,655,45,u('heat')),.55+.25*sin(8*t+i) if val<.45 else 0)
    return q

def crew(t,side,lean):
    # Rear three-quarter head, padded headset, shirt and epaulet.
    a=1 if side==0 else -1
    q=P('M-263 446L-225 163 Q-176 112 -79 117L78 155Q143 173 151 255L211 885L-269 897Z',u('shell'),nav,6)
    q+=P('M-98 144L-77 -67L42 -38L41 95L79 146L23 221Z','#6e4140',nav,5)
    q+=P('M-158 148L-105 92Q-11 110 46 78L79 152L28 209L-48 167Z',u('jet'),nav,5)
    q+=T(R(-42,-17,130,38,nav,rx=7)+''.join(R(26+i*13,-14,8,31,u('metal')) for i in range(4)),81,177,23)
    q+=I('M101 220Q79 274 128 333 M75 242L98 317','#3c435f',5)
    head=P('M-76 -74 Q24 -142 80 -85Q115 -70 109 -2L125 27L105 38Q107 87 76 92L13 81L-63 25Z',u('peach'),nav,5.4)
    head+=F('M85 -35Q91 -9 119 23L98 18L100 58L66 82L26 49Z','#c76d54')
    head+=I('M88 -8L108 -3M94 11L103 10','#2b1d30',4)
    hair='M-105 33Q-131 -32 -106 -94 Q-94 -128 -55 -129 Q-23 -160 23 -134Q71 -140 102 -113Q143 -87 110 -63 Q105 -50 77 -51L64 -12L46 31 Q5 80 -72 82Z'
    head+=P(hair,u('inkblue'),nav,6)
    head+=I('M-52 -121 Q-27 -138 4 -124 M18 -127Q76 -129 105 -96M110 -88L104 -75','#da905d',5)
    head+=I('M-98 19 Q-76 38 -44 38M-55 48L4 44M82 -71Q49 -56 32 -60','#464560',4)
    head+=I('M-74 -106 Q-7 -189 49 -88 Q65 -62 62 -8',nav,27)+I('M-74 -110Q-7 -189 50 -92Q65 -64 65 -9','#42536a',9)
    head+=E(53,12,39,55,'#0f1422',nav,6)+E(49,10,31,43,u('panel'),nav,6)+E(51,9,23,35,u('night'),'#455573',2.2)
    head+=I('M58 25Q90 62 120 59',nav,6)+E(119,59,13,7,'#17182a',nav,3)
    head+=I('M78 -20Q93 4 82 22','#eab378',3)
    head+=I('M31 39 Q-4 108 31 189',nav,6)
    q+=T(head,0,lean*9+4*sin(3*t),5*lean+2*sin(3*t+side))
    return T(q,138+42*lean if side==0 else 921-39*lean,633+11*lean,0,a*(1.26 if not side else 1.18),1.28)

def arm(t,reach):
    # Foreshortened right arm enters from the left seat, fingers stay around the levers.
    x=502+11*sin(t*2)*(1-reach)
    y=993+174*(1-reach)
    q=P('M-66 246L-325 470L-455 333L-132 117Z',u('jet'),nav,6)
    q+=P('M-243 237 Q-140 104 -76 66 L-62 -15 Q-39 -40 9 -34 L61 -32 Q82 -27 94 -16L106 17 Q109 47 86 43 Q74 66 44 71 Q13 90 -21 86 L-150 293Z',u('peach'),nav,5)
    q+=F('M-156 282 L-29 63 Q1 74 40 59L89 28L82 57 Q52 86 -13 93L-136 290Z','#9a4252')
    for k in range(4):
        xi=-36+32*k
        q+=T(P('M-15 17 L-15 -19 Q-15 -43 3 -44 Q23 -45 24 -25 L23 6 Q20 19 13 19L4 18',u('peach'),nav,4)+I('M-8 -34Q6 -40 15 -31','#ffeca2',4),xi,-2+5*abs(1-k),-5+4*k)
    q+=P('M-32 56Q-20 30 33 31L67 18 Q83 18 74 36Q43 69 14 71',u('peach'),nav,4)
    q+=I('M-215 209L-113 116M-122 151L-80 103','#ffd993',6)
    q+=P('M-337 270L-206 167L-92 293L-211 406Z',u('jet'),nav,6)+B(-144,286,9,u('metal'),nav,3)
    q+=T(R(-71,-18,142,36,'#232036',nav,4,6)+B(2,0,30,u('metal'),nav,4)+B(2,0,23,nav)+I('M-5 -14 L2 0L14 -9',cream,3),-127,154,40)
    return T(q,x,y,-3+5*reach)
def instruments(s,t,name):
    i=next(i for i,(n,_) in enumerate(shots) if n==name)
    v=interval(t,shots[i][1],shots[i+1][1])
    close=name in ('needles','lights','shutdown')
    if close:
        if name=='needles':z=1.14+.27*v;cx=.49-.086*sin(pi*v);cy=.492-.041*v
        elif name=='lights':z=1.43-.26*v;cx=.61-.11*ramp(v,0,.79);cy=.493
        else:z=1.09+.59*ramp(v,0,.84);cx=.5-.073*ramp(v,0,.9);cy=.492-.075*v
        x,y,w,h=s.shoot('inst',z,cx,cy+.0017*sin(34*t))
        q=moving(t,True)
        q+=opacity(B(211,219,80,u('heat')),.44+.29*cos(t*12))
        q+=opacity(B(28+317*v,198,154,u('glo')),.14)
        q+=I('M96 553L103 549 M315 558l7 -6','#ffdb95',1.8)
        return T(q,x,y,0,w/400)
    if name=='fire':
        z=1.01+.28*ramp(v,.18,.97); cx=.47+.078*v;cy=.443-.14*v
    elif name=='engineers':
        z=1.10-.09*ramp(v,0,.96);cx=.52-.02*v;cy=.56-.037*v
    elif name=='drop':
        z=1.2+.49*ramp(v,0,.79);cx=.39-.095*v;cy=.48+.057*v
    else:
        z=1.32+.34*ramp(v,0,.86);cx=.48+.018*v;cy=.56+.091*v
    x,y,w,h=s.shoot('deck',z,cx,cy+.0012*sin(t*37))
    q=moving(t,False)
    power=.26+.7*sin(8.7*t)**2
    if name in ('fire','engineers','drop'):
        glass='M8 570L78 338L488 374L493 543Z M550 545L558 372L962 335L1043 566Z'
        dust=''
        rng=random.Random(995)
        for k in range(173):
            a=rng.random()*6.28;r=1+((rng.random()+.52*t)%1)**2*566
            c=509+r*cos(a);d=431+.35*r*sin(a)
            dust+=L(c,d,c+.076*r*cos(a),d+.023*r*sin(a),'#acc9e1',1.65)
        if name=='fire':
            dust+=opacity(air.lightning(t,[(113,531,-1.34),(164,369,1.23),(329,545,-1.95),(453,536,-1.39),(631,536,-1.08),(917,558,-1.85),(746,353,1.35),(560,409,.35)],15),power)
            dust+=opacity(B(223,451,240,u('bolt'))+B(675,498,183,u('bolt')),power*.45)
        q+=mask('windows',glass,opacity(dust,.82 if name=='fire' else .26))
        if name=='drop':
            # A rolling altitude counter and needle in the actual altimeter recess.
            d=1-(.77*ramp(v,.02,.94)+.23*v)
            value=12000+round(d*250)*100
            a=B(0,0,43,'#15141c','#b18044',2)
            for k in range(30):a+=T(L(0,-40,0,-34 if k%3==0 else -37,cream,1.2),r=k*12)
            a+=T(I('M0 8V-34',cream,3.8),r=value*.036)+B(0,0,4,orange)
            a+=R(-32,-22,64,16,nav,'#805633',1,1)+text(0,-10,str(value),14,cream,800,'middle')
            q+=T(a,266,733)
            q+=label(f'{value:,} FT',303,634,37,'#ffdd9e')
    for i in (0,1):
        m=.37+.16*sin(4*t+i)+.49*hz(v,.38,.16)
        q+=crew(t,i,m) if name!='drop' else T(crew(t,i,m),-160 if i==0 else 150)
    if name not in ('fire','drop'):
        q+=arm(t,.2+.8*ramp(v,.05,.54) if name=='turn' else 1-ramp(v,.64,1)*.52)
    q+=opacity(B(332,606,338,u('mag')),.17+.18*power)
    q+=opacity(B(788,414,326,u('glo')),.19*power)
    return T(q,x,y,0,w/1051)
