"""Original illustrations for a short documentary about Lake Nyos."""
import math
import random

import render as r

W, H = 960, 540
INK = '#f0e2c7'
MINT = '#95d5cb'
GOLD = '#e9b675'

GRADIENTS = '''<defs>
<linearGradient id="nyosSky" x2="0" y2="1"><stop stop-color="#081126"/><stop offset="1" stop-color="#607478"/></linearGradient>
<linearGradient id="nyosWater" x2="0" y2="1"><stop stop-color="#33535c"/><stop offset="1" stop-color="#081b32"/></linearGradient>
<linearGradient id="nyosFog" x2="0" y2="1"><stop stop-color="#c1dfd0" stop-opacity="0"/><stop offset=".50" stop-color="#c1dfd0" stop-opacity=".5"/><stop offset="1" stop-color="#92a9ac" stop-opacity="0"/></linearGradient>
<linearGradient id="nyosWood" x2="1" y2="1"><stop stop-color="#704c45"/><stop offset=".55" stop-color="#402831"/><stop offset="1" stop-color="#211d28"/></linearGradient>
<radialGradient id="nyosMoon"><stop stop-color="#dbedd2" stop-opacity=".36"/><stop offset="1" stop-color="#a8d7ce" stop-opacity="0"/></radialGradient>
</defs>'''


def title(x, y, value, size=34, color=INK):
    return r.text(x,y,value,size,color,700)


def tree(x,y,scale,color,seed):
    rng=random.Random(seed)
    q=r.path('M-3 0 Q0 -25 6 -51 M2 -27 L-14 -43 M5 -37 L20 -48',
             'none',color,4)
    for _ in range(10):
        q+=r.ellipse(rng.uniform(-20,21),rng.uniform(-57,-38),
                     rng.uniform(10,18),rng.uniform(5,11),color)
    return r.group(q,f'translate({x} {y}) scale({scale})')


def hills(t, daylight=False):
    color = '#b7c8a9' if daylight else 'url(#nyosSky)'
    q=r.rect(0,0,W,H,color)
    if not daylight:
        q+=r.circle(778,127,99,'url(#nyosMoon)')+r.circle(778,127,22,'#d6ddbd')
        q+=''.join(r.circle((37+i*83)%W,14+(i*61)%142,.65+(i%3)*.33,'#b4c6bf')
                   for i in range(38))
    q+=r.path('M0 266 L167 156 264 206 410 129 535 212 657 157 823 231 960 149 V540 H0 Z',
              '#56796b' if daylight else '#354855','none')
    q+=r.path('M0 228 Q153 178 297 271 Q427 312 518 232 Q696 138 960 262 V540 H0 Z',
              '#3c6656' if daylight else '#213846','none')
    q+=r.path('M0 322 Q144 234 339 271 Q476 318 624 276 Q787 221 960 287 V540 H0Z',
              '#30574d' if daylight else '#182f3c','none')
    for i in range(20):
        x=17+i*49
        y=294+26*math.sin(i*.72)
        q+=tree(x,y,.23+i%4*.04,'#274c42' if daylight else '#182a35',i)
    q+=r.path('M0 370 Q260 288 466 348 Q620 377 960 323 V540 H0Z',
              '#193f3c' if daylight else '#142633','none')
    return q


def fog(t, strength=1):
    q=''
    for i in range(5):
        cx=290+i*116+45*math.sin(t*.6+i*.8)
        cy=329+i*16+6*math.cos(t+i)
        q+=r.ellipse(cx,cy,160+i*13,23+i*3,'url(#nyosFog)')
    return r.group(q,opacity=strength)


def window(t):
    q=hills(t)+fog(t,.68*r.ease((t-1.6)/2))
    q+=tree(708,490,2.25,'#101d27',41)+tree(179,511,2.55,'#121d26',11)
    # Interior aperture with drawn-in jambs, fastened sill, and sliding wooden shutter.
    q+=r.path('M0 0 H960 V540 H0 Z M139 69 V429 H829 V69 Z',
              '#221c2a','#5b4242',3)
    q+=r.path('M134 64 H836 V434 H134 Z','none','#97624e',10)
    q+=r.path('M153 80 H814 V413 H153 Z','none','#3b2932',7)
    q+=r.path('M98 433 H858 L923 479 H35 Z','#6c463d','#251c27',4)
    q+=r.path('M35 479 H923 V498 H35 Z','#402b2d','#251c27',3)
    for y in range(453,477,7):
        q+=r.line(79+(y-453),y,879-(y-453),y,'#78524a',1)
    travel=320*r.ease((t-.8)/2.25)
    shutter=r.rect(147,73,321,353,'url(#nyosWood)','#271e27',5)
    for x in range(160,450,35):
        shutter+=r.path(f'M{x} 77 Q{x-5} 206 {x+3} 337 L{x} 420','none','#7c5145',2)
    shutter+=r.rect(149,136,317,21,'#674237')+r.rect(149,334,317,17,'#513639')
    shutter+=r.rect(420,265,30,17,'#af8059','#211e29',2,3)+r.circle(441,273,3,'#201e28')
    q+=r.group(shutter,f'translate({-travel} 0)')
    # The rail occludes only the shutter. The arm is in front of the interior wall.
    q+=r.rect(0,0,131,422,'#221c2a')+r.rect(0,60,131,9,'#362634')
    q+=r.line(134,64,134,434,'#97624e',8)
    rx=433-travel
    released=r.ease((t-3.1)/1.04)
    hx=rx+(167-rx)*released
    hy=275+359*released
    enter=r.ease(t/.65)
    hx-=48*(1-enter)
    hy+=280*(1-enter)
    # First-person forearm. The elbow is the intersection of two fixed-length segments.
    sx,sy=177,553
    wx,wy=hx-30,hy+23
    dx,dy=wx-sx,wy-sy
    reach=math.hypot(dx,dy)
    half=reach/2
    bend=math.sqrt(max(0,190**2-half**2))
    ex,ey=sx+(half*dx-bend*dy)/reach,sy+(half*dy+bend*dx)/reach
    sleeve=f'M{sx} {sy} L{ex} {ey} L{wx} {wy}'
    q+=r.path(sleeve,'none','#171d2d',61)+r.path(sleeve,'none','#46566b',54)
    q+=r.path(sleeve,'none','#5a6e82',2)
    q+=r.path(f'M{hx-47} {hy+21} Q{hx-34} {hy-13} {hx-5} {hy-13} Q{hx+15} {hy-17} {hx+12} {hy-4} '
              f'L{hx-8} {hy+7} Q{hx+7} {hy+10} {hx+3} {hy+20} Q{hx-5} {hy+35} {hx-31} {hy+37} Z',
              '#ad7356','#382836',3)
    q+=r.path(f'M{hx-22} {hy+5} L{hx+2} {hy-7} M{hx-19} {hy+16} L{hx+1} {hy+6}',
              'none','#db9970',2)
    q+=title(164,117,'DRAMATIZATION',13,'#c7c1af')
    return q


def lake(t):
    q=hills(t)
    q+=r.path('M36 444 Q122 321 380 313 Q528 315 760 366 Q820 403 714 477 '
              'Q578 531 133 498 Z','url(#nyosWater)','#49726f',2)
    for i in range(28):
        x=105+i*24
        y=368+(i*47)%120
        width=9+(i*61)%42
        drift=5*math.sin(t*.91+i)
        q+=r.line(x+drift,y,x+width+drift,y,'#7fa7a7',1)
    q+=fog(t,.3+.5*r.ease(t/3))
    q+=title(69,92,'LAKE NYOS',45)+title(73,132,'CAMEROON  /  AUGUST 1986',17,GOLD)
    return q


def depth(t, release=False):
    q=r.rect(0,0,W,H,'#192a35')
    q+=r.path('M0 156 Q198 98 277 151 H754 Q828 87 960 136 V540 H0Z','#604f53','#322c38',3)
    for j in range(8):
        y=196+j*40
        q+=r.path(f'M0 {y} Q240 {y-34} 530 {y+17} T960 {y+8}','none','#826954',2)
    q+=r.path('M222 151 H774 Q708 215 675 294 Q608 454 511 478 Q424 459 379 379 Q306 236 222 151Z',
              'url(#nyosWater)','#83b6b0',3)
    q+=r.line(226,151,765,151,'#b2d5bf',2)
    for i in range(70 if release else 30):
        drift= 30+(i%7)*18 if release else 4
        travel=((i*.137+t*drift/275)%1)
        cy=445-310*travel if release else 372+(i*17)%64+2*math.sin(t+i)
        cx=510+math.sin(i*8.21+t*.85)*(25+(1-travel)*34)
        q+=r.circle(cx,cy,(1+(i%4)*.69)*(1+travel*.9),'#88c6b8','#bfd9c9',.5)
    if release:
        q+=r.tag('ellipse',cx=501,cy=145,rx=104,ry=24,fill='url(#nyosFog)',opacity=r.ease(t/3))
        q+=title(63,80,'LOWER PRESSURE',31)+title(687,322,'BUBBLES RISE',18,MINT)
    else:
        q+=title(62,80,'THE DEEP WATER',34)+title(649,402,'DISSOLVED CO₂',22,MINT)
        q+=r.line(597,385,642,396,MINT,1.6)
    return q+title(65,506,'ILLUSTRATION  /  NOT TO SCALE',13,'#c8af97')


def release(t):
    return depth(t,True)


def valley(t):
    q=hills(t)
    q+=r.path('M347 323 Q434 285 556 317 Q622 346 543 384 Q480 429 563 540 H335 Q352 455 438 391 Q483 353 347 323 Z',
              '#31515a','#49696a',3)
    q+=r.path('M38 481 Q129 428 228 390 M651 501 Q756 444 885 429','none','#657d71',3)
    for x,y in [(205,402),(247,390),(709,454),(753,432),(812,427)]:
        q+=r.path(f'M{x} {y} l16 -13 21 10 v19 h-37Z','#203640','#659187',1)
        q+=r.rect(x+10,y+6,6,6,'#a39072')
    q+=r.group(fog(t,.8),f'translate(0 {35*r.ease(t/4)})')
    return q+title(63,84,'THE CLOUD FOLLOWS LOW GROUND',29)+title(66,118,'CO₂ FLOW SHOWN SCHEMATICALLY',14,MINT)


def aftermath(t):
    q=hills(t,True)
    q+=r.path('M0 380 Q340 301 590 348 Q738 380 960 343 V540 H0 Z',
              '#436e6b','#b0c9a8',2)
    for i in range(40):
        y=363+(i*17)%170
        x=(i*127)%910+5*math.sin(t+i)
        q+=r.line(x,y,x+16+i%20,y,'#94aaa0',1)
    q+=r.path('M498 410 v-149 h27 v149','#273f49','#b5c5b7',3)+r.ellipse(512,410,85,11,'#416461')
    for i in range(18):
        u=(t*.75+i*.137)%1
        q+=r.circle(513+(i%2*2-1)*u*68,258-164*u+194*u*u,1.4+(i%3)*.58,'#def0d3')
    q+=title(74,92,'DEGASSING THE LAKE',43,'#172d33')
    q+=title(77,131,'PIPES RELEASE GAS GRADUALLY',16,'#2d4d4b')
    return q


SCENES=dict(window=window,lake=lake,depth=depth,release=release,valley=valley,aftermath=aftermath)


def install():
    r.SCENES.update(SCENES)
    r.DEFS+=GRADIENTS
