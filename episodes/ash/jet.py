"""Airframe, brushed metal, turbine animation and articulated landing gear."""
from studio import *

def spark(t,x,y,size,color='#ff3131',phase=0):
    a=hz((t+phase)%1.25,.25,.063)
    return B(x,y,size*.36,color)+opacity(B(x,y,size*6,u('heat'))+glint(x,y,size*3,cream),a)

def arcs(t,power,r):
    if power<=0:return ''
    rng=random.Random(int(t*17)+43)
    q=''
    for j in range(7):
        a=rng.random()*6.28
        pts=[]
        for i in range(10):
            a+=.1+rng.uniform(-.06,.06)
            l=r*pow(1.035,i)*rng.uniform(.934,1.035)
            pts.append(f'{l*cos(a):.2f} {l*sin(a):.2f}')
        d='M'+' L'.join(pts)
        q+=opacity(I(d,'#239bff',5.7),.76)+I(d,aqua,2.1)+I(d,ice,.86)
    return opacity(q,power)

@lru_cache(None)
def blades(n):
    q=''
    for j in range(n):
        el=P('M-13 9 Q-47 -5 -64 -10 Q-68 -20 -61 -25 Q-39 -7 -12 0Z',u('fan'),nav,.92)
        el+=I('M-61 -24 Q-40 -8 -19 -2','#b4d7ee',.91)
        q+=T(el,r=j*360/n)
    return q
def rotor(t,spin,power=0,glow=0,large=True):
    q=B(0,0,81,u('steel'),nav,3)+B(0,0,74,u('iris'),nav,2)
    q+=B(0,0,69,'none','#526884',1.7)
    n=22 if large else 14
    q+=T(blades(n),r=spin)
    q+=opacity(B(0,0,68,'#4185cd'),.12)
    q+=B(0,0,16,u('mirror'),nav,2)+B(0,0,13,'#152438')
    q+=T(I('M-1 0 Q1 4 4 1 C8 -10 -10 -10 -9 2 Q-9 10 1 11',cream,2.1),r=spin)
    if large:
        for i in range(0,360,15):
            q+=T(B(0,-77,.95,nav),r=i)
    if glow:
        q+=opacity(B(0,0,65,u('heat'))+B(0,0,52,'none',orange,3),glow*.84)
    if power:
        q+=opacity(B(0,0,148,u('bolt'))+B(0,0,69,'none',aqua,4)+B(0,0,80,'none',ice,2),power*(.81+.14*sin(48*t)))
        q+=arcs(t,power,76)
    return q

def nacelle(t,spin,pow=0,ignite=0):
    # Three-quarter engine pod, facing screen left.
    q=P('M38 -48L163 -36L178 -25L182 25L155 43L59 53Z',u('mirror'),nav,3)
    q+=P('M-4 -80 Q60 -82 120 -59 Q143 -22 127 49 Q54 88 0 81Z',u('shell'),nav,3)
    q+=I('M15 -76 Q85 -74 118 -57',ice,2.5)+I('M60 -74 Q105 -14 76 69 M120 -59 Q151 -6 126 46',nav,1.6)
    q+=P('M92 -7 L117 -4 L118 13 L94 13Z','#3c5a80',nav,1.5)
    for i in range(6):q+=B(84+2*sin(i*.36),-21+i*10,1.35,'#9ccbe0')
    q+=T(rotor(t,spin,pow,ignite),0,0,0,.78,1)
    return q

def wingview(t,light,rate,ignition=0):
    q=P('M-560 34L384 -138L443 -140L482 -111L-262 320L-608 335Z',u('shell'),nav,5)
    q+=F('M-510 59 L355 -124 L-282 132Z',ice)+I('M-440 170 L404 -112 M300 -120 L330 -28 M-220 76 L-198 202','#283957',3)
    q+=P('M-68 1L4 149L102 139L151 -53Z',u('jet'),nav,4)
    q+=I('M-55 0L42 106','#eeffff',5)
    q+=T(nacelle(t,rate+49,light*.65),271,-7,-12,.57)
    q+=T(nacelle(t,rate,light,ignition),-17,118,-11,1.32)
    q+=spark(t,445,-135,6,'#32ff88')
    return q

def front(t,bank,active,beam=0):
    q=''
    for side in (-1,1):
        half=P('M0 0 L42 -22L134 -21L160 -17L70 0 Z',u('jet'),nav,2)
        half+=P('M10 15L99 12 L327 -17 L356 -24 L345 -15 L293 0 L200 19 L32 42Z',u('jet'),nav,2.4)
        half+=I('M42 20 L267 -6 L343 -18',ice,2.2)+I('M89 26 L307 -7 M147 11 L143 29 M253 -2 L249 9',nav,1.5)
        for k,x in enumerate((119,221)):
            s=active[(1-k) if side==1 else (2+k)]
            h=44-20*k
            half+=P(f'M{x-16} {h-24}l2 27h25l2 -32 Z',u('mirror'),nav,2)
            half+=T(rotor(t,360*t*(1+s*2)+47*k,0,0,False),x,h,0,.30-.03*k)
        half+=spark(t,349,-20,4,'#ff3344' if side>0 else '#85ffb9')
        q+=T(half,s=side,sy=1)
    q+=P('M-13 -21 L-5 -107 Q0 -115 5 -103 L13 -21Z',u('jet'),nav,2)
    q+=P('M-43 6 C-43 -54 -29 -68 0 -68 C29 -68 43 -54 43 6 C43 65 -43 65 -43 6Z',u('jet'),nav,3)
    q+=F('M-41 -1Q0 -17 41 -1L41 10 Q0 0 -41 10Z','#202341')
    q+=P('M-30 -35L-16 -45H16L30 -35 L21 -29H-21Z','#142241',nav,2)
    q+=I('M0 -46V-28M-18 -44L-15 -28M18 -44L15 -28','#e0ffff',2.4)
    q+=I('M-37 -29 Q-29 -65 -2 -64',ice,3)+I('M-19 9Q0 3 19 9','#2b395f',2)
    q+=spark(t,0,-68,4,phase=.42)
    if beam:
        gear=''
        for x,y in [(-54,67),(54,67),(0,79)]:
            gear+=L(x,26,x,y,nav,7)+L(x,28,x,y,ice,2)
            for dx in (-6,6):
                gear+=R(x+dx-4.7,y-9,9.4,21,'#101427',nav,2,4.2)
                gear+=L(x+dx-1,y-6,x+dx-1,y+7,'#475377',1.8)
        q=gear+q
        for sign in (-1,1):
            q+=T(B(71,24,51,u('ray'))+B(71,24,4,'white')+glint(71,24,23),s=sign,sy=1,a=beam)
    return T(q,r=bank)
def wheel(x,y,k,t,roll):
    q=L(x,y-38,x,y,'#071323',9)+L(x-1,y-38,x-1,y,ice,3.8)
    q+=I(f'M{x-15} {y-34} L{x} {y-11}L{x+8} {y-29}',nav,3)
    for off in ([-8,8] if k else [0]):
        w=B(0,0,8,'#12162c','#090e1f',2)+B(0,0,4.7,u('steel'),nav,1.3)+B(0,0,2,'#293659')
        w+=L(0,-5,0,-7,'#514967',2)
        q+=T(w,x+off,y,roll*1140)
    return q
def side(t,gear=0,compression=0,roll=0):
    # 747-200 hump, early straight wing tips, three rows of glazing at the nose.
    q=P('M-271 -10 L-322 -119 L-286 -119 Q-222 -42 -181 -21Z','#1b2b58',nav,3)
    q+=F('M-319 -116L-288 -116 L-244 -65L-302 -81Z','#de314b')
    q+=F('M-302 -77L-243 -61 L-233 -50L-296 -65Z',cream)
    if gear:
        q+=wheel(220,58,0,t,roll)+wheel(-8,58-compression,1,t,roll)+wheel(-49,58-compression,1,t,roll)
    q+=P('M-323 -16Q-277 -26 -176 -26 H126 Q146 -26 168 -38Q188 -47 231 -45Q253 -44 273 -24Q306 -17 309 0 Q306 17 251 23Q215 27 162 27H-142Q-188 26 -238 8L-314 -7Z',u('jet'),nav,3.7)
    q+=F('M-316 -13 L264 -13 Q298 -13 307 0 L-253 0Z','#1b2956')
    q+=F('M-251 5L303 4 Q291 19 226 23H-145Z','#16224d')
    q+=I('M-250 2 H298','#fa5257',2.2)+I('M-198 -23H125Q149 -23 174 -37 Q196 -45 232 -42',ice,2.6)
    q+=P('M227 -34L253 -34L270 -23L230 -24Z',nav,nav,1)
    q+=I('M240 -34L244 -24M252 -34L261 -22','#9addff',1.9)
    for i in range(-23,27):
        x=i*9
        if i in (-19,-8,2,13,23):
            q+=R(x-4,-19,10,23,'#748bbc',nav,1.4,2)+R(x-2,-12,6,6,cream,nav,1,1)
        else:
            q+=R(x,-10,4.7,6,cream if i%7 else '#405ea4',nav,.75,2)
    for x in (185,196,207):q+=R(x,-35,5,6,cream,nav,1,2)
    q+=P('M-260 -17L-345 -34L-319 -18L-220 -9Z',u('jet'),nav,2.3)
    q+=P('M-37 14 L-176 -17 L-216 -16 L-113 17 Q-39 29 44 21Z',u('shell'),nav,2.3)
    q+=I('M-199 -15L-109 12L15 17','#afd9ff',1.5)
    for j in (0,1):
        x=24-j*93
        q+=P(f'M{x-50} 13l-6 23h39l9 -21Z',u('mirror'),nav,2.3)
        q+=T(nacelle(t,730*t,0),x,31-j*5,0,-.34,.192)
    q+=spark(t,-209,-15,3)+spark(t,34,-26,4,phase=.3)
    if gear:q+=B(261,18,24,u('ray'))+B(261,18,3,'white')
    return q
def grit(t,n,speed=370,c='#cac4a9',trail=1):
    rng=random.Random(434)
    q=''
    for i in range(n):
        depth=rng.uniform(.28,1.2)
        x=(rng.random()*730-speed*depth*t)%730-85
        y=(rng.random()*1090+38*depth*t)%1090-60
        q+=L(x,y,x+depth*depth*17*trail,y-1.6*depth*depth*trail,c,1.85*depth)
    return q
