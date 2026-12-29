"""Hand-drawn performance. All contacts and facial beats are timed in seconds."""
from stage import *

def motion(t):
    # Wrist and moving wooden shutter share a track from closure of fingers to release.
    slide=at(t,(0,0),(.59,0),(.69,-4),(.8,2),(1.205,148),(1.28,141),(1.37,144))
    handle=338+slide
    close=window(t,.43,.615)
    grip=close*(1-window(t,1.82,2.1))
    hx=handle+at(t,(0,-103),(.11,-120),(.46,0),(1.91,0),(2.14,-48),(2.34,-81))
    hy=454+at(t,(0,105),(.115,112),(.43,-3),(.55,0),(1.92,0),(2.12,26),(2.35,37))
    sx=at(t,(0,113),(.1,102),(.48,133),(.71,128),(1.2,209),(1.38,200),(1.63,214),
          (1.76,212),(1.96,185),(2.16,170),(2.35,174),(4.5,179),(4.83,164),(5.5,182))
    sy=at(t,(0,538),(.11,544),(.51,526),(.72,538),(1.2,525),(1.47,531),(1.72,528),
          (1.95,509),(2.24,517),(4.6,521),(4.92,514),(5.51,504))
    return sx,sy,hx,hy,handle,grip

def elbow(shoulder,wrist,a=148,b=147):
    x,y=shoulder
    vx,vy=wrist[0]-x,wrist[1]-y
    d=hypot(vx,vy)
    if not abs(a-b)<d<a+b: raise ValueError(f'Unreachable wrist at distance {d}')
    m=(a*a-b*b+d*d)/(2*d)
    n=sqrt(a*a-m*m)
    return x+(m*vx-n*vy)/d,y+(m*vy+n*vx)/d

def expression(t):
    startle=at(t,(0,0),(1.62,0),(1.705,-.14),(1.885,1.13),(2.05,.89),(2.34,1),
                (4.4,.85),(4.76,.64),(5.01,1.05),(5.46,.92),(5.68,.74))
    blink=at(t,(0,1),(.587,1),(.664,0),(.701,0),(.79,1),(1.44,1),(1.52,.46),(1.605,.92),
             (4.57,1),(4.67,0),(4.695,0),(4.788,1))
    looky=at(t,(0,5),(.15,7),(.42,6),(.87,5),(1.12,-4),(1.48,-4),
             (1.63,1),(1.76,6),(2.16,10),(4.61,11),(4.79,-7),(4.99,-10),(5.45,-6))
    lookx=at(t,(0,6),(.16,12),(1.27,12),(1.46,9),(1.69,13),(1.75,7),(2.09,11),
             (4.53,9),(4.8,14),(4.95,9),(5.16,11))
    return startle,blink,lookx,looky

def eye(near,q,m,lookx,looky,light):
    key='near' if near else 'far'
    h=(20+10*q)*m
    w=27+2*q
    lower=h*.94
    upper=-h*1.17
    left=-w-3
    right=w+1
    shape=f'M{left} 1 C{-w+1} {upper*1.45} {w-3} {upper*1.43} {right} 0 C{w+1} {lower*1.42} {-w*.94} {lower*1.5} {left} 1Z'
    z=''
    if m>.07:
        z+=E(0,-h*.5-2,w+5,h*.84+6,'#7c302f')
        z+=F(shape,'#fffae8')
        iris=B(0,0,14.4-2*q,'#532637',ink,2.8)+B(1,-1,10.4-1.6*q,'#160f24')
        iris+=I('M-8 7 q6 7 14 2','#d36a33',2.4)
        iris+=G(I('M8 -7 q5 6 1 11','#8de6ff',3.3),opacity=light)
        iris+=B(-4,-6,4.4,'#fff')+B(5.5,1.5,1.7,'#fff')
        shadow=f'M{left-2} {upper-16} h{2*w+8} v{h+17} q-7 {-1.65*h+13} {-w} {-1.2*h+9} Q{-w} {upper+8} {left-2} 7 Z'
        stuff=T(iris,lookx,looky)+G(F(shadow,'#392149'),opacity=.19)
        z+=clip(key,F(shape,ink),stuff)+I(shape,ink,3.8)
        z+=I(f'M{left-5} -4 l5 5 C{-w+1} {upper*1.45} {w-3} {upper*1.43} {right} 0',ink,5.7)
        if near:z+=F(f'M{left+5} -5 l-13 -6 q2 8 11 12 Z',ink)
    else:
        z+=I('M-32 -2 Q-6 10 29 -3',ink,6)
    if near:
        brow='M-32 4 Q-14 -12 12 -5 Q21 -4 23 0 Q23 6 16 6 Q-9 0 -29 10 Q-34 10 -32 4Z'
        z+=T(G(I(brow,'#ef935b',2.4),opacity=clamp(q)*.86)+F(brow,ink),-1,-34-13*q+5*(1-m),7-19*q)
    else:
        brow='M-23 0 Q-16 -9 14 -6 Q30 -4 29 2 L25 7 Q12 0 -16 6 Q-24 6 -23 0Z'
        z+=T(G(I(brow,'#ef935b',2.4),opacity=clamp(q)*.86)+F(brow,ink),-3,-36-14*q+4*(1-m),-12+25*q)
    if q>.2:z+=G(I(f'M-18 {h+4} q10 6 20 4','#7d302e',2.4),opacity=clamp(q-.2))
    return z

@lru_cache(None)
def hair_bun():
    puff='M-66 -5 C-84 -23 -67 -49 -53 -52 Q-51 -75 -22 -74 Q-4 -91 18 -76 C45 -78 48 -60 49 -52 Q76 -44 68 -19 Q90 4 67 22 Q69 45 45 48 Q39 71 11 66 Q-3 81 -26 69 Q-52 73 -58 50 Q-83 43 -71 18 Q-84 5 -66 -5Z'
    h=P(puff,u('puff'),ink,5)
    h+=I('M-65 -21 q-4 -20 17 -25 q1 -25 28 -22 q13 -14 30 -5 M-68 9 q-6 -6 -2 -12','#ffad52',4)
    h+=I('M-58 -19 q8 -17 22 -13 M-36 -51 q14 -13 25 -5 M-14 -31 q11 -18 25 -9 M-42 9 q3 -13 18 -12 M14 -63 q13 3 12 13','#733839',5)
    h+=I('M-62 -15 C-84 -23 -94 -1 -77 3 M-35 -65 q-18 -26 -26 -5 M-63 28 q-26 5 -14 17',ink,3.8)
    return h

def head(t,light):
    q,m,lx,ly=expression(t)
    bounce=at(t,(0,0),(.3,12),(.63,-13),(.83,7),(1.15,-15),(1.33,9),
              (1.58,-4),(1.88,16),(2.09,-9),(2.32,2),(4.6,-6),(4.9,14),(5.27,-7),(5.62,4))
    z=T(hair_bun(),-71,-116+bounce*.43,bounce)
    z+=P('M-90 37 Q-122 5 -103 -48 Q-80 -116 -15 -122 Q52 -128 82 -82 L91 -29 L-44 66Z',u('puff'),ink,5.6)
    face='M-73 27 Q-84 -19 -46 -71 Q-4 -112 54 -83 Q89 -70 95 -29 Q96 -4 101 15 C113 56 94 90 60 101 Q37 111 6 105 Q-36 98 -57 65 L-75 50Z'
    z+=P(face,u('skin'),ink,5.7)
    z+=F('M-61 8 Q-31 -26 -41 -41 Q-19 -58 -16 -68 Q8 -56 32 -63 Q65 -62 93 -27 Q86 -80 45 -92 L-32 -94 L-75 -48Z','#91372d')
    z+=F('M-62 3 Q-40 49 -23 67 Q20 106 75 91 Q42 113 6 102 Q-28 97 -57 61Z','#6f2833')
    z+=G(F('M78 -62 Q96 -52 94 -20 Q98 5 102 23 Q109 80 67 94 Q99 69 91 23 Q84 4 87 -19 Q86 -42 78 -62Z','#94e8ff'),opacity=light*.93)
    z+=G(E(-9,-25,59,45,'#ffb35a'),opacity=.15)
    z+=E(-25,38,19,8,'#b74531')+E(90,35,10,6,'#b14533')
    for x,y in [(-36,35),(-27,40),(-18,34),(86,36),(93,34)]:z+=B(x,y,1.9,'#752733')
    z+=P('M-73 32 C-86 7 -111 12 -107 35 C-105 55 -84 68 -66 52',u('arm'),ink,4.8)
    z+=I('M-94 32 Q-84 25 -79 42 Q-85 37 -88 46','#742531',3.6)
    z+=I('M-103 29 q6 -15 20 -7','#ffb467',3)
    z+=T(E(0,13,9.5,15,'none',ink,6)+E(0,13,9.5,15,'none',gold,3.5)+B(0,-1,5.3,'#ffdd72',ink,2.2)+B(-1.5,-2,1.9,cream),-86,55,-bounce*.8)
    z+=P('M-87 14 Q-109 -34 -64 -83 Q-29 -123 35 -106 Q82 -99 96 -67 Q112 -36 84 -33 Q57 -42 42 -68 Q25 -38 -24 -48 Q-38 -28 -55 -24 Q-48 1 -68 24 Q-72 13 -87 14Z',u('puff'),ink,5)
    z+=I('M-43 -72 Q-23 -66 -7 -76 M11 -75 Q34 -82 33 -94 M58 -86 Q75 -83 83 -63 M-76 -13 Q-66 -26 -72 -38','#623040',4.2)
    z+=G(I('M64 -92 Q92 -83 96 -59 Q98 -35 82 -39','#aaddfe',4.3),opacity=light)
    z+=P('M-92 9 Q-123 -30 -96 -77 Q-62 -136 16 -123 Q52 -117 67 -96 C-8 -111 -71 -63 -83 -1 L-87 10 Z',u('red'),ink,5)
    z+=I('M-101 -28 Q-111 -64 -68 -99 Q-38 -123 10 -117','#ffbd5b',3.8)
    for x,y,r in [(-92,-32,29),(-82,-57,37),(-62,-80,47),(-35,-98,61),(-5,-108,72)]:
        z+=T(F('M-5 0 L0 -10 L5 0 L0 10Z',cream),x,y,r)
    z+=T(P('M0 0 Q-39 -13 -47 -43 Q-6 -41 5 -14 Q11 -46 41 -52 Q43 -16 11 2Z',u('red'),ink,4.5)+I('M-25 -29 l19 20 M14 -11 l11 -19','#ffb44c',3)+E(2,-4,14,12,'#ef4e2a',ink,4),-72,-80,bounce)
    z+=T(eye(False,q,m,lx,ly,light),72,1,1,.76,.93)
    z+=T(eye(True,q,m,lx,ly,light),4,2,-1,1.08,1.025)
    z+=F('M41 12 Q48 26 58 28 Q55 38 39 34 L34 27Z','#8a3130')
    z+=I('M45 14 q2 8 12 11 q5 6 -7 8',ink,3.6)
    z+=I('M45 23 l5 2','#ffbc78',3.3)
    breath=at(t,(0,.05),(.58,.06),(.7,0),(1.19,.13),(1.58,.05),(1.755,0),
              (1.93,1),(2.16,.71),(2.34,.76),(4.5,.57),(4.82,.12),(5.06,.55),(5.5,.37))
    smile=1-window(t,1.2,1.61)
    h=breath*19
    w=17+4*sin(t*4.4)+2*smile
    bottom=9*smile-5*(1-smile)
    z+=T(I('M-9 0 Q0 4 10 -1','#7f2834',3.5),39,68+h*.82)
    lips=f'M{-w} 1 Q0 {bottom-h*1.5} {w} 0 C{w+2} {h*1.32} {-w-3} {h+bottom} {-w} 1Z'
    if breath>.16:
        z+=T(F(lips,'#371024')+clip('mouth',F(lips,ink),E(-1,h*.89,15,h*.43,'#ed5e5e')+
             F(f'M{-w-4} 0 Q1 {-h*.9+4} {w+4} 0 V-33 H-32 Z','#fff2da'))+I(lips,ink,3.6),40,55,-3)
    else: z+=T(I(f'M{-w} 0 Q0 {bottom} {w} -1',ink,4.3),40,55,-3)
    return z

def hand(t,grip,light):
    # Local origin is the centre of the vertical brass pull.
    g=grip
    z=P('M-37 1 Q-30 -19 -9 -21 L8 -20 Q19 -14 14 9 Q13 22 -12 25 L-34 25Z',u('arm'),ink,4)
    for k in (3,2,1,0):
        c=clamp(g*1.35-.08*(3-k))
        y=k*10.4-18
        length=mix([39,44,40,33][k],25-k*1.3,c)
        angle=mix([-26,-9,4,20][k],-4+k*3,c)
        shape=f'M-11 -6 Q-2 -8 {length-8} -6 Q{length+4} -5 {length-2} 4 Q{length-3} 7 {length-9} 7 L-10 6'
        f=P(shape,['#d87042','#cb603c','#b74e38','#9b4033'][k],ink,3.3)
        f+=G(I(f'M{length-7} 5 q4 -4 0 -9','#833331',1.8),opacity=c)
        f+=G(I(f'M{length-12} -4 l6 .3','#d6ffff',2.2),opacity=.8*light)
        z+=T(f,-10,y,angle)
    z+=F('M-39 3 Q-31 -14 -15 -19 L-13 22 L-39 23Z',u('arm'))
    z+=T(P('M-25 6 Q-20 -9 -6 -11 L8 -11 Q15 -10 14 -4 Q12 1 4 2 L-2 3 Q-5 13 -15 14',u('arm'),ink,3.6)+
         I('M3 -8 L8 -8','#ffac6e',2.3),-10*(1-g),-10-10*(1-g),-44*(1-g)-14)
    return z

def segment(x,y,X,Y):
    return degrees(atan2(Y-y,X-x))

def neararm(t,sx,sy,hx,hy,g,light,angle=None):
    wx,wy=hx-28,hy+10
    ex,ey=elbow((sx,sy),(wx,wy))
    upper=segment(sx,sy,ex,ey)
    lower=segment(ex,ey,wx,wy)
    z=L(sx,sy,ex,ey,ink,47)+L(ex,ey,wx,wy,ink,42)
    z+=L(sx,sy,ex,ey,'#963836',38)+L(ex,ey,wx,wy,'#963836',33)
    z+=T(F('M8 -19 H148 Q166 -17 161 3 Q153 17 141 12 L25 7Z','#c9623e'),sx,sy,upper)
    fore=F('M0 -16 Q51 -21 147 -15 V8 Q100 1 4 12 Q-12 11 -12 1Z','#c8603b')
    fore+=G(I('M12 -14 Q69 -17 141 -13','#ffbd6d',3),opacity=1-.86*light)
    fore+=G(I('M6 -14 Q63 -17 143 -13','#81deff',4),opacity=light)
    fore+=I('M-8 9 q0 6 8 7','#792832',2.6)
    z+=T(fore,ex,ey,lower)
    sleeve=P('M-13 34 C-53 20 -49 -39 -1 -43 Q44 -48 88 -38 L94 35 Q19 50 -13 34Z',u('top'),ink,5.1)
    sleeve+=F('M-31 16 Q-7 32 41 20 L28 33 L81 20 L90 34 Q7 53 -15 30Z','#c24a23')
    sleeve+=I('M-32 -11 Q-20 -39 15 -38 L65 -34','#fff1a7',4)
    sleeve+=P('M65 -41 L92 -41 L96 37 L70 41Z',u('teal'),ink,3.8)
    for i in range(-1,2):sleeve+=T(F('M-9 0 L0 -10 L9 0 L0 10Z',cream)+B(0,0,3.3,'#e34928'),80+i,24*i)
    sleeve+=I('M53 -29 l-11 12 M55 -27 l-1 20','#ba4226',3)
    z+=T(sleeve,sx,sy,upper)
    if angle is None:
        z+=T(hand(t,g,light),hx,hy,at(t,(0,-19),(.31,-14),(.48,0),(1.95,0),(2.32,-15)))
    else:
        z+=T(T(hand(t,g,light),28,-10),wx,wy,angle)
    for i in range(2):
        bracelet=P('M-5 -18 Q1 -25 6 -19 Q-3 -1 5 18 Q2 24 -5 19 Q-14 -1 -5 -18Z',gold if i else '#2bbeb3',ink,3)
        z+=T(bracelet,ex+(wx-ex)*(.86+.076*i),ey+(wy-ey)*(.86+.076*i),lower)
    return z

def torso(t,x,y,light):
    z=P('M-121 605 L-92 173 Q-91 121 -83 65 Q-76 -1 -32 -23 L46 -41 Q107 -31 119 26 C139 97 85 146 99 209 L149 625Z',u('top'),ink,5.5)
    z+=F('M-101 381 Q-96 158 -80 62 Q-76 21 -49 12 Q-81 120 -19 116 L-51 136 Q-66 141 -44 177 L65 175 L19 205 L-47 222 Q-65 276 -18 333Z','#b64a27')
    z+=I('M84 110 l-12 22 17 -8 M-77 176 l22 -11 M-72 212 q30 11 124 2','#ae4627',4.4)
    z+=G(I('M81 -23 Q139 18 105 112','#97edf7',6),opacity=light)
    z+=P('M-90 181 Q-37 200 98 174 L107 240 Q5 268 -96 238Z',u('teal'),ink,4.6)
    for i in range(-2,3):
        z+=T(F('M-17 0 L0 -21 L17 0 L0 21Z',cream)+F('M-10 0 L0 -12 L10 0 L0 12Z','#f04824')+B(0,0,4.6,ink),i*39,218-i*i*1.5-i*.92,-6)
    z+=P('M-102 241 Q-14 266 106 240 L116 285 Q92 307 34 289 Q-80 272 -102 290Z',u('red'),ink,4.5)
    z+=P('M-71 248 Q-34 232 -31 269 L-72 353 L-78 318 L-110 321Z',u('red'),ink,4)
    z+=P('M-35 -22 Q16 22 67 -39 L85 -31 Q101 6 46 41 Q-1 34 -50 -17Z',u('teal'),ink,4)
    z+=I('M-28 -13 Q13 22 44 31 Q66 19 75 -5',gold,4)
    z+=P('M-4 -91 L57 -79 L53 -24 Q51 -6 33 1 Q1 -2 -5 -23 Z',u('arm'),ink,4.5)
    z+=F('M-2 -85 L54 -74 L52 -23 L-2 -37Z','#692638')
    return T(z,x,y,at(t,(0,1),(.48,3),(.71,1),(1.21,11),(1.63,12),(1.97,7),(2.31,5),(4.5,6),(5.5,9)))

def actor(t,light):
    sx,sy,hx,hy,handle,g=motion(t)
    # Far arm leans on the sill.
    z=L(sx+75,sy-7,286,651,ink,43)+L(286,651,375,622,ink,36)
    z+=L(sx+75,sy-7,286,651,'#873136',34)+L(286,651,375,622,'#833434',27)
    z+=P('M357 616 Q365 599 390 602 Q415 604 415 623 Q403 634 358 630Z','#b54f38',ink,4)
    z+=I('M380 610 q12 -1 12 16 M391 608 q12 0 12 17',ink,3)
    z+=torso(t,sx,sy,light)
    tilt=at(t,(0,-4),(.16,3),(.44,7),(.72,3),(1.135,-7),(1.37,5),(1.66,9),(1.905,-8),
            (2.12,-2),(2.39,3),(4.5,6),(4.7,9),(4.91,-8),(5.3,-4),(5.62,-10))
    dx=at(t,(0,19),(.4,29),(.7,18),(1.16,4),(1.47,20),(1.67,28),(1.9,-4),(2.24,8),(4.5,23),(4.95,-2),(5.5,17))
    dy=at(t,(0,-153),(.45,-150),(.67,-141),(1.23,-151),(1.65,-144),(1.92,-160),
          (2.13,-150),(2.32,-152),(4.47,-150),(4.67,-139),(5.03,-159),(5.52,-152))
    z+=T(head(t,light),sx+dx,sy+dy,tilt,1.005)
    z+=neararm(t,sx,sy,hx,hy,g,light)
    return z

