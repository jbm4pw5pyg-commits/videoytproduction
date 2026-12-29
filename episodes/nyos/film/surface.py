"""Drawn water, displaced canoe, expanding boils, aerated plume and outlet."""
from base import *

def shimmer(t,day=False):
    rng=random.Random(940)
    s=''
    for i in range(88):
        y=rng.uniform(370 if day else 425,833)
        x=rng.uniform(0,540) if i%2 else rng.gauss(71 if day else 409,35)
        a=.5+.5*sin(rng.uniform(3,8)*t+i)
        w=rng.uniform(2,25)*(.4+a)
        c='#fff5bc' if (day or i%2==0) else '#7eeaff'
        s+=G(E(x+6*cos(t*2+i),y+sin(t*3+i)*1.8,w,rng.uniform(.36,1.35),c),opacity=a*.67)
        if i%6==0:s+=glint(x,y,7*a**4)
    if not day:
        for i in range(18):
            s+=star(rng.uniform(10,530),rng.uniform(20,247),(.5+.47*sin(i+t*4))**3*rng.uniform(2,5.6),'#ffedcb')
    return s

def rings(t,x,y,size,heat=1,speed=.6):
    s=''
    for j in range(5):
        d=(j*.2+t*speed)%1
        w=size*(d**.84)
        h=w*.198
        s+=G(E(0,0,w,h,'none','#a0effa',1.8)+E(0,5,w*.99,h,'none','#093b69',2.4)+
            I(f'M{-w*.76} {h*.65} Q0 {1.38*h} {w*.75} {h*.663}','#f6ffff',1.85),opacity=(1-d)**1.25*heat)
    return T(s,x,y)

@lru_cache(None)
def canoe_art():
    q=P('M-144 -41 Q-41 -17 104 -35 L157 -59 L133 -9 Q115 16 -106 11 Q-136 2 -144 -41Z',u('wood'),ink,3.8)
    q+=F('M-139 -38 Q-29 -17 105 -32 L145 -52 Q111 -20 65 -20 Q-84 -12 -139 -38Z','#34182a')
    q+=I('M-137 -36 Q-15 3 114 -27 L150 -53','#f59643',3.3)
    q+=I('M-132 -29 Q-6 10 126 -21 M-106 -10 Q-22 8 111 -11','#301928',2.2)
    q+=I('M45 -21 L-72 -51','#291429',6)+I('M45 -22 L-72 -52','#ffbb64',2.6)
    q+=P('M-65 -56 q-30 -21 -52 -12 q11 21 50 21Z','#a85527',ink,2.4)
    for i in range(7):
        q+=I(f'M{-98+i*4} -26 q-3 13 0 20','#d08b53',2.2)
    q+=R(67,-96,5,72,'#7f482c',ink,2)+I('M69 -90 h24 v11',ink,3)
    q+=R(84,-78,18,32,u('metal'),ink,3,6)+R(87,-75,12,22,cream)+B(93,-63,54,u('ray'))
    return q

def canoe(t):
    x=136+25*sin(t*1.1)
    y=622+3.1*sin(t*4.4)+1.4*cos(t*6)
    angle=-1.9+2.35*sin(t*3)
    a=.94+.09*sin(t*8)
    s=G(E(x,y+15,146,11,'#08172c'),opacity=.7)
    s+=rings(t,x-44,y+8,177,.48,.41)
    s+=T(canoe_art(),x,y,angle)
    for i in range(15):
        s+=G(E(x+88+sin(i*18+t*2)*8,y+13+4*i,9+7*cos(i*12+4*t),1.25,'#ffc056'),opacity=.83-i*.05)
    s+=I(f'M{x-87} {y-10} Q86 665 -15 751',ink,4)+I(f'M{x-87} {y-12} Q86 663 -15 749','#ca7534',1.6)
    return s+G(B(x+94,y-66,31,u('ray')),opacity=a*.7)

def boiling(t,p):
    rng=random.Random(672)
    q=''
    for i in range(49):
        a=(t*rng.uniform(1,2.9)+i*.633)%1
        x=rng.gauss(243,44)
        y=491+rng.gauss(0,9)
        r=(1+6*p)*sin(a*pi)
        q+=E(x,y,r*1.8,r*.4,'none','#7de0fc',1.1)
        yy=y-(10+rng.random()*43)*4*a*(1-a)*p
        q+=B(x,yy,r*.54,'#b3ffff')+B(x-.4,yy-1,r*.26,'#fff')
    return q

def cloud(t,x,y,h):
    # Three layers of moving, nested lobes, all stemming from the splash.
    rng=random.Random(9)
    q=''
    for z,col in enumerate(('#577ca8','#9abfd5','#c1eff3')):
        v=''
        for i in range(13):
            d=(i/13+t*.22+z*.1)%1
            r=(20+124*d)*sin(pi*d)**.55
            xx=rng.uniform(-1,1)*d*198+sin(d*5+t+z)*22
            yy=-d*(270-z*32)+rng.uniform(-13,15)
            v+=E(xx,yy,r*1.3,r,u('glo'))
            v+=E(xx+r*.2,yy-r*.41,r*1.65,r*1.46,u('glo'))
        q+=G(v,opacity=.56-z*.098)
    return T(q,x,y,0,.37+.68*h,.18+.94*h,a=clamp(h*1.38))

def jet(t,x,y,power,controlled=False):
    rng=random.Random(9333)
    q=''
    if not controlled:
        q+=cloud(t,0,-12,min(1,power+t%1*.01))
    q+=G(E(0,-85,123,136,u('glo')),opacity=.83)
    # Individual water sheets have unequal crests. Droplets leave along parabolic paths.
    for j in range(3):
        a=1-.18*j
        left=10 if controlled else 47
        width=43 if controlled else 178
        col=['#1b7ca2','#41c5dc','#dcffff'][j]
        s=f'M{-left*a} 0 '
        for k in range(29):
            n=(k-14)/14
            h=(1-abs(n)**1.56)*(1+.11*sin(n*5+t*4))
            d=h*224*(.93+.09*sin(t*8+k)+.12*sin(t*16+k*7))
            xx=width*n*(1-.38*h)
            yy=-d-18
            s+=f'Q{xx-16*n:.1f} {yy+24:.1f} {xx:.1f} {yy:.1f} '
            if k%2:s+=f'l{-n*18} {17+49*h} '
        s+=f'L{left*a} 0 Z'
        q+=G(T(F(s,col),0,0,0,a,a),opacity=.89)
    q+=E(0,2,31 if controlled else 146,8 if controlled else 24,'#cffffc')
    for i in range(212):
        side=1 if i%2 else -1
        d=loop(t*rng.uniform(.55,1.22)+rng.random())
        m=rng.uniform(50,312)
        spread=rng.uniform(9,99 if controlled else 231)
        x0=side*(rng.uniform(0,5 if controlled else 55)+spread*d)
        y0=-m*4*d*(1-d)
        r=rng.uniform(.45,2.4 if controlled else 3.8)
        c=rng.choice(('#faffff','#eaffff','#a3f6ff','#61c5eb'))
        q+=E(x0,y0,r,r*(1.15+1.94*abs(d-.5)),c)
        if i%5==1:q+=L(x0,y0,x0-side*3,y0+22*(.5-d),c,1.3)
    for i in range(46):
        a=(t+i*.69)%1
        q+=E((2*rng.random()-1)*178,a*30+sin(i)*10+(73 if controlled else 0),6+12*a,2.3,'#bceeff')
    return T(q,x,y,0,(.59+.41*power) if not controlled else .93,power)

def station(t):
    q=rings(t,0,0,255,.92,.44)
    q+=G(E(0,8,105,14,'#00354a'),opacity=.7)
    for i in range(3):
        x=-75+i*75
        q+=R(x-25,-18,50,24,u('woodDark'),ink,3,9)
        q+=I(f'M{x-14} -15 h24','#e59043',3)
    q+=R(-95,-26,190,10,'#4e7080',ink,3)
    q+=R(-9,-70,18,54,'#344358',ink,3,2)+R(-15,-74,30,9,'#455d67',ink,3)
    for x in (-82,-39,37,80):
        q+=L(x,-22,x,-55,ink,3)
    q+=I('M-82 -54 H-32 M32 -54 H81 M-82 -39 H-32 M32 -39 H81',ink,2.5)
    q+=L(75,-28,75,-137,ink,4)+L(74,-137,74,-32,'#dcd3b3',1)
    q+=P('M75 -137 l29 8 -29 10Z','#ff6a20',ink,2)
    q+=jet(t,0,-74,.98+.04*sin(7*t),True)
    return q

def shot(s,t,key):
    day=key in ('spray','calm')
    shake=0
    if key=='moon':
        z=1.07+.19*(1-window(t,8,9.94))
        cx=.59-.09*window(t,8,9.9)
        cy=.42+.101*window(t,8,10.15)
    elif key=='tremor':
        z=1.60+.49*window(t,10.13,11.67)
        cx=.456
        cy=.535-.023*window(t,10.2,11.56)
    elif not day:
        d=t-(11.6 if key=='eruption' else 27.3)
        z=1.05+.28*exp(-2.2*d) if key=='eruption' else 1.53+.15*d
        shake=5.1*exp(-2*d)*sin(d*55)
        cx=.46+shake/600
        cy=.464+shake/1120
    elif key=='spray':
        z=1.32-.28*window(t,40.5,42.85)
        cx=.5
        cy=.52-.03*window(t,40.5,42.88)
    else:
        z=1.055+.06*window(t,42.9,45.1)
        cx=.492
        cy=.48+.032*window(t,42.94,45.03)
    ox,oy,w,h=s.shoot('sun' if day else 'shore',z,cx,cy)
    q=shimmer(t,day)
    if key=='moon':
        q+=canoe(t)
        q+=rings(t,243,493,136,window(t,8.48,10),.28)
        q+=T(land.birds(5.5+t-8),-61,55,0,.63)
    elif key=='tremor':
        p=window(t,10.1,11.59)
        q+=rings(t,243,491,100+106*p,.87,.61)+boiling(t,p)
    elif not day:
        ratio=clamp(d/.46) if key=='eruption' else 1
        power=.025+.97*easeout(ratio)*(1-.49*window(d,.64,2.1))
        q+=rings(t,243,496,270*power,1,.7)+jet(t,243,491,power)
        q+=T(land.birds(5.54+d),-62,129,0,.61)
        q+=T(cloud(t*.96,0,0,power),230,537,0,1.66,.35+.33*window(d,.4,2.4),a=.94*window(d,.23,1.55))
        q+=G(E(271,563,420,118,u('glo')),opacity=.53*power)
    elif key=='spray':
        q+=T(station(t),272,596+2*sin(4*t),0,.87)
    else:
        q+=T(station(t),208+sin(t)*3,416+sin(t*4),0,.22)
        q+=T(land.birds(5.54+(t-42.93)*.78),-162,228,0,.63)
    out=T(q,ox,oy,0,w/540)
    if key=='eruption':
        out+=screen('#c3f5ff',.31*exp(-((d-.18)/.125)**2))
        out+=screen('#037caa',.47*window(t,14.01,14.38))
    if key=='breach':
        out+=screen('#a2ddee',.51*window(t,28.61,29))
    return out

