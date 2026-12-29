"""On the floating platform. The technician turns a wrench and later scans the water."""
from base import *
from surface import shimmer

stuff=''.join([grad('hard',['#fff59c','#ffc739','#f4950e','#d65920']),
       grad('orange',['#ffbd50','#ff7b26','#e23d1b','#a92c20']),
       grad('suit',['#2781ad','#125987','#0f3559']),
       grad('steel',['#6d7988','#c0e0e6','#6897af','#183652']),
       grad('skin2',['#d87b42','#ad5034','#792c2d']),
       grad('optic',['#fff7b2','#8ceae4','#298ebb','#152f71']),
       grad('hose',['#121b34','#456577','#182a46','#0e1933'],False,across)])
dark='#121930'

def helmet():
    z=P('M-112 -27 C-115 -102 -68 -152 8 -146 Q102 -144 108 -54 L143 -37 Q158 -27 137 -21 Q12 -43 -112 -10Z',u('hard'),ink,5.6)
    z+=F('M-106 -40 Q-111 -112 -38 -132 Q-64 -115 -68 -76 L-62 -40Z','#eb7b13')
    z+=P('M-34 -40 Q-33 -132 9 -150 Q16 -155 42 -146 Q10 -124 3 -44Z',u('hard'),ink,3.8)
    z+=P('M-116 -39 Q-14 -64 110 -53 L140 -40 Q157 -30 140 -21 Q48 -40 -113 -13Z',u('hard'),ink,4.2)
    z+=I('M-104 -34 Q-4 -57 111 -49 M-24 -63 Q-19 -122 13 -144 M44 -128 Q82 -115 89 -80','#fff5a4',5)
    z+=I('M-97 -64 l13 -4 M-94 -75 l13 -4 M-89 -86 l13 -4','#763425',5)
    z+=I('M76 -77 L87 -78 M70 -71 L76 -71','#c1591b',2.4)
    z+=R(-96,-36,25,32,'#de6714',ink,3,4)+B(-84,-18,6,'#ffc752',ink,2)
    return z

def face(t,closing):
    blink=at(t,(36.8,1),(37.33,1),(37.399,0),(37.44,0),(37.52,1),(45,1),(45.31,1),(45.395,0),(45.435,0),(45.5,1))
    looky=-2 if closing else 9
    lookx=at(t,(36.8,6),(37.21,12),(37.94,12),(38.12,5),(38.36,10),(45.07,12),(45.33,5),(45.53,12))
    z=P('M-87 -66 L69 -82 Q103 -53 98 0 Q104 33 90 74 Q71 115 18 115 Q-36 107 -62 62 Q-96 40 -87 -66Z',u('skin2'),ink,5.6)
    z+=F('M-84 -32 Q22 -11 97 -17 L92 -50 L-83 -63Z','#88312f')
    z+=P('M-96 32 Q-125 -20 -86 -65 L-39 -54 Q-62 -16 -54 27 L-71 42Z',u('puff'),ink,5)
    z+=P('M-66 16 Q-93 -6 -104 14 Q-116 41 -88 55 Q-71 63 -55 46Z',u('arm'),ink,5)
    z+=I('M-93 26 Q-82 14 -75 32 L-83 39','#7a2c31',4)
    z+=I('M-100 14 Q-95 6 -86 9','#ffbe65',4)
    z+=P('M-62 25 Q-43 50 -11 58 Q47 78 98 39 Q101 81 83 92 Q79 110 64 109 Q43 128 25 120 Q-9 124 -22 104 Q-49 105 -54 79 Q-69 70 -62 25Z',u('puff'),ink,5)
    z+=I('M-47 77 q4 10 17 10 M-26 94 q8 10 20 9 M43 109 q13 0 17 -10','#6d3941',4)
    z+=F('M-40 3 Q-19 31 16 24 L20 -10Z','#9a382b')
    z+=T(actor.eye(False,.23,blink,lookx,looky,.41),72,7,-4,.79,.87)
    z+=T(actor.eye(True,.23,blink,lookx,looky,.41),-1,7,0,1.07,1)
    z+=P('M43 10 Q44 22 58 26 Q60 35 38 34','#af4d31',ink,3.7)
    z+=I('M46 26 l6 2','#ffb467',3)
    z+=P('M11 68 Q35 47 71 59 Q66 84 39 83 Q17 82 11 68Z','#b05338',ink,2.1)
    z+=I('M22 69 Q42 80 61 66' if closing else 'M24 69 Q41 62 62 66',ink,4)
    z+=F('M42 42 Q21 36 8 55 L1 61 Q20 66 40 54 Q59 63 77 54 Q66 38 42 42Z',ink)
    z+=I('M-70 -7 l-19 -11 M-67 13 L-82 8','#ffb36b',2.3)
    # Clear protective glasses wrap behind the visible ear.
    z+=I('M-89 -4 L-40 4 M36 -1 Q40 -6 46 -1',dark,7)
    for x,w in ((-3,1.02),(73,.77)):
        l='M-38 -19 Q-4 -28 40 -18 Q45 37 15 38 H-10 Q-39 41 -38 -19Z'
        z+=T(G(F(l,'#61d6f7'),opacity=.12)+I(l,dark,3.3)+I('M-30 -14 l15 -2 M-27 -6 l6 -2',cream,3.1),x,1,0,w,.99)
    return z+helmet()

def vest():
    q=P('M-123 424 L-119 57 Q-126 -18 -49 -33 L44 -47 Q98 -35 114 28 L130 410Z',u('suit'),ink,6)
    q+=P('M-17 -98 L46 -77 L52 -14 Q47 20 17 22 Q-9 5 -19 -15Z',u('skin2'),ink,4)
    q+=F('M-14 -76 H42 L48 -20 L-14 -35Z','#762638')
    q+=P('M-34 -39 Q-21 -10 19 16 L-12 57 L-57 -25Z',u('suit'),ink,4)
    q+=P('M44 -39 L52 -6 L19 16 L54 49 L75 -28Z',u('suit'),ink,4)
    q+=P('M-104 12 Q-105 -44 -46 -44 L0 52 L9 407 H-121 L-109 109 Q-76 17 -105 -27Z',u('orange'),ink,5)
    q+=P('M60 -43 Q110 -34 115 -7 L130 390 H39 L40 49Z',u('orange'),ink,5)
    q+=I('M-51 -49 L-7 56 V229 M66 -31 L47 49 L48 227','#ffda7c',4)
    q+=P('M-94 19 L-27 -5 L-14 29 L-82 49Z','#fff2c7',dark,3)
    q+=P('M55 -7 L112 11 L115 43 L50 24Z','#fff2c7',dark,3)
    for y in (105,184):
        q+=R(-115,y,236,23,dark,ink,3,4)+R(-2,y-6,43,34,u('steel'),ink,4,4)+R(7,y+3,24,16,dark,ink,2,2)
    q+=R(-87,45,46,74,'#17324d',dark,4,5)+L(-79,51,-88,-38,dark,6)
    q+=R(-82,52,36,19,'#95cdc1',ink,3,3)
    for i in range(4):q+=L(-78,81+7*i,-51,81+7*i,'#608c9f',2)
    return q

def arm(sx,sy,wx,wy):
    ex,ey=actor.elbow((sx,sy),(wx,wy),151,148)
    roll=actor.segment(sx,sy,ex,ey)
    a=actor.segment(ex,ey,wx,wy)
    q=L(sx,sy,ex,ey,ink,56)+L(ex,ey,wx,wy,ink,51)
    q+=L(sx,sy,ex,ey,'#173d62',46)+L(ex,ey,wx,wy,'#973333',40)
    q+=T(F('M-8 -16 Q51 -26 144 -17 L144 5 Q76 -5 0 12Z','#c6683e')+I('M18 -17 L134 -16','#ffbd6a',3),ex,ey,a)
    sleeve=P('M-32 19 Q-61 -38 5 -47 Q51 -49 116 -36 L116 38 Q-5 60 -32 19Z',u('suit'),ink,5)
    sleeve+=I('M-28 -18 Q-16 -42 23 -39 L95 -33','#73cfdd',5)
    sleeve+=I('M28 34 L64 11 L54 32 M81 -24 L55 -10',dark,4)
    sleeve+=R(88,-39,31,79,'#3791b3',dark,4,5)+I('M97 -30 V29','#1f5a80',3)
    q+=T(sleeve,sx,sy,roll)
    q+=T(R(-9,-25,19,49,dark,ink,3,4)+R(-14,-16,28,30,u('steel'),ink,3,6)+B(0,-1,10,dark)+I('M-4 -7 L0 -1 L6 -2',ice,2),wx-33*cos(a*pi/180),wy-33*sin(a*pi/180),a)
    return q

ice='#abfcff'

def wrench(t):
    d=t-36.8
    angle=at(d,(0,53),(.33,57),(.89,20),(1.05,23),(1.33,20),(1.77,-7),(1.95,-5),(2.09,-7))
    x=427
    y=574
    hx=x-181*cos(angle*pi/180)
    hy=y-181*sin(angle*pi/180)
    q=R(342,390,170,645,u('hose'),ink,5,11)
    for j in (389,468,681):
        q+=R(328,j,198,29,u('steel'),ink,4,4)
        for k in (350,399,451,498):q+=B(k,j+14,8,'#48556a',ink,2)+B(k-2,j+12,3,cream)
    q+=E(x,391,99,19,'#252638',ink,4)+E(x,391,76,12,'#080e20')
    q+=B(x,y,85,u('steel'),ink,5)+B(x,y,65,dark,'#6c939b',4)
    for i in range(8):
        q+=B(x+74*cos(i*pi/4),y+74*sin(i*pi/4),6.3,ink)
    bar=P('M-212 -19 L-28 -14 A36 36 0 1 1 -28 14 L-212 19 Q-228 4 -212 -19Z',u('steel'),ink,4)
    bar+=I('M-205 -13 L-27 -9','#f2fff9',4)+R(-213,-17,84,34,u('orange'),ink,3,6)
    bar+=P('M-12 -21 H12 L25 0 L12 21 H-12 L-25 0Z',u('steel'),ink,3.8)+I('M5 -12 L15 1','#e6fbfe',3)
    q+=T(bar,x,y,angle)
    return q,hx,hy

def binoculars(t):
    barrel=R(-82,-38,121,77,u('hose'),dark,5,6)
    barrel+=R(-77,-41,18,82,u('steel'),dark,4,4)+R(-109,-35,35,70,dark,ink,3,5)+L(-96,-29,-96,28,'#425970',4)
    barrel+=R(1,-43,32,89,'#224465',ink,3,6)
    for i in range(4):barrel+=L(5+i*7,-35,5+i*7,33,'#40698a',2)
    barrel+=E(46,0,32,47,dark,ink,5)+E(47,0,25,39,u('optic'),'#779baf',3)
    barrel+=F('M24 -5 L33 -14 L49 0 L64 -21 L71 4 Q57 17 24 11Z','#276a68')
    barrel+=I('M30 -17 Q34 -31 45 -33 M30 -8 L31 -11','#fff',3.3)
    barrel+=G(F('M27 17 L52 -36 L63 -24 L36 32Z','#ffe8cb'),opacity=.25)
    barrel+=glint(56,-15,3+6*max(0,sin(t*11)))
    return T(barrel,58,-16,1,.85)+R(-5,-28,97,46,'#193550',ink,4,6)+T(barrel,-9,4)

def shot(s,t,key):
    closing=key=='watch'
    d=t-(1352/30 if closing else 36.8)
    ox,oy,w,h=s.shoot('sun',1.22,.55,.49)
    q=T(shimmer(t,True),ox,oy,0,w/540)
    q+='<defs>'+stuff+'</defs>'
    q+=R(-5,639,554,17,u('steel'),dark,3)
    for x in (28,509):q+=R(x,659,13,310,u('steel'),dark,3)
    q+=G(B(39,138,237,u('ray')),opacity=.42)
    if not closing:
        hardware,hx,hy=wrench(t)
        lean=clamp((382-hx)/186)
        sx=133-21*lean
        sy=502+24*lean
        tilt=8+lean*13+1.5*sin(5*t)
        on=0
    else:
        on=window(d,.44,1.16)
        sx=183+3*sin(t*2.7)
        sy=512-25*on+2*sin(3*t)
        tilt=at(d,(0,6),(.45,11),(1.09,-3),(1.42,0),(2.3,-4),(2.85,-2))
    x=sx+37+tilt
    y=sy-154+2*sin(6*t)
    if closing:
        bx=mix(370,x+87+.48*tilt,on)
        by=mix(548+sin(7*t)*5,y+7+1.45*tilt,on)
        px,py=bx+44,by+15
    else:
        px,py=385,537
    base=(sx+81,sy+18)
    ex,ey=actor.elbow(base,(px,py),144,149)
    body=L(*base,ex,ey,ink,56)+L(ex,ey,px,py,ink,47)
    body+=L(*base,ex,ey,'#124575',44)+L(ex,ey,px,py,'#964130',38)
    body+=T(R(-9,-25,19,50,'#3088b4',ink,3.8,4),ex,ey,actor.segment(*base,ex,ey))
    if closing:
        body+=T(actor.hand(t,.85,.25),px+8,py-28,-67,1.15)
    body+=T(vest(),sx,sy,tilt*.23)
    body+=T(face(t,closing),x,y,tilt)
    if not closing:
        body+=hardware
        body+=arm(sx-39,sy+18,hx-25,hy+12)
        body+=T(actor.hand(t,.96,.17),hx,hy,0,1.18)
    else:
        body+=T(binoculars(t),bx,by,tilt,.94)
        hx=bx-27
        hy=by+22
        body+=arm(sx-47,sy+16,hx-29,hy+17)
        body+=T(actor.hand(t,.8,.25),hx,hy,-33,1.28)
    if closing:
        zoom=1.14+.52*window(d,.52,2.38)
        cx=274+.42*tilt+26*on
        cy=455-77*window(d,.34,1.83)
    else:
        zoom=1.045+.14*window(d,.8,2.1)
        cx=269+7*window(d,0,2.06)
        cy=471+45*window(d,.71,2)
    q+=T(body,270-cx*zoom,480-cy*zoom,0,zoom)
    if not closing:q+=screen('#11172f',.78*(1-window(d,0,.24)))
    return q

