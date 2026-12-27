"""An animated dive from dissolved CO₂ to a rising water column."""
from base import *
navy='#081633'
red='#ff5a47'
ice='#b9ffff'

waterdefs=''.join([
    grad('oxygen',['#ffbd73','#fa5541','#a4143a','#4e173a']),
    grad('carbon',['#7b9fbb','#334c68','#15263d','#081329']),
    grad('float',['#b4fcff:.93','#2eebff:.22','#148ed7:.13','#0b55c6:.49','#45defd:.82']),
    grad('float2',['#035bbc:.03','#00d1ff:.08','#67fdff:.12','#88eafa:.48'],True),
    grad('shaft',['#84efff:.65','#2ef3ff:.2','#24c9ed:0']),
    grad('pipe',['#11142c','#48647b','#1d324d','#15213b','#0c1128'],False,across),
    grad('brass',['#8c5328','#ffdd8e','#ff922b','#bc5012'],False,across),
    grad('fin',['#f6d582','#e77536','#ba3241']),
    grad('fish',['#1a4d75','#399ab1','#d5d69c','#ffbe65'])])

def plankton(t,drift):
    q=''
    rng=random.Random(938)
    for i in range(125):
        depth=rng.uniform(.25,1.3)
        x=(rng.uniform(-20,590)+depth*18*sin(i+t*1.72))%590-25
        y=(rng.uniform(0,1040)+depth*(drift-31*t))%1040-40
        a=.37+.22*sin(t*3+i)
        q+=G(B(x,y,depth*1.94,'#b3fffd'),opacity=a)
        if i%7==0:q+=B(x,y,depth*9,u('glo'))
    for i in range(4):
        x=145+101*i+36*cos(t*1.4+i)
        q+=T(F('M-28 -50 H60 L-172 942 H-290Z',u('shaft')),x,0,0,.76,1,a=.15+.11*cos(t*3+i))
    return q

def fish(t,turn):
    f=sin(14*t+turn)
    z=P('M-33 -5 Q-16 -46 23 -18 L25 -10Z',u('fin'),navy,2.1)
    z+=P('M-33 10 Q-22 31 5 18Z',u('fin'),navy,2)
    z+=T(P('M0 0 L-33 -18 Q-24 0 -31 17 Z',u('fin'),navy,2)+I('M-26 -10 l20 9 -20 9','#ffb254',1.8),-38,1,7*f,.83+.17*f)
    z+=P('M-44 -4 Q-10 -38 28 -15 Q38 -11 43 -2 Q33 14 11 18 Q-15 22 -44 4Z',u('fish'),navy,2.7)
    z+=I('M-34 -8 Q-9 -28 19 -17',ice,2)
    z+=I('M19 -12 Q9 0 22 9',navy,1.8)
    for k in (-26,-16,-6,4):
        z+=T(F('M0 0 Q4 5 4 18 L9 1Z','#18486d'),k,-16+(k/10)**2)
    z+=T(P('M4 0 Q-1 18 -20 16 Q-9 4 -8 3Z',u('fin'),navy,1.5),4,1,f*22)
    z+=B(29,-5,6,cream,navy,1.8)+B(30,-5,4,navy)+B(31,-7,1.6,'#fff')
    return z

@lru_cache(None)
def molecule():
    # A linear O=C=O symbol. Atoms stay bound while rotating in water.
    z=B(0,0,104,u('glo'))
    z+=I('M-49 -4 H49 M-49 4 H49',navy,7)+I('M-49 -4 H49 M-49 4 H49',ice,3.8)
    for x,r,c in ((-49,19,'oxygen'),(49,19,'oxygen'),(0,23,'carbon')):
        z+=B(x,0,r,u(c),navy,2.7)
        z+=T(I('M-15 -4 Q-11 -15 -3 -15','#fff6c9',2.45)+B(3,-15,1.6,'#fff')+
             I('M12 9 q-3 5 -10 6','#ffdbb0' if x else '#88dbf9',1.25),x,0,0,r/19)
    return z

def dissolved(t,drift,opacity=1,fade=False):
    rng=random.Random(33)
    q=''
    for i in range(25):
        size=rng.uniform(.21,.56)
        x=rng.uniform(17,523)+21*sin(t*1.32+i)
        y=(rng.uniform(0,1180)-t*33*size-drift*size)%1180-110
        k=clamp((abs((x-270)*1.5)+abs(y-423)-124)/120)
        if fade:k*=clamp((y-112)/445)
        a=opacity*k*(.48+.89*size)
        if a>.01:q+=T(molecule(),x,y,i*116+t*(11+i%11),size,a=a)
    return q

def bubble(x,y,r,phase):
    d=sin(phase)
    q=B(0,0,39,u('float'),ice,1.65)+B(0,0,38,u('float2'))
    q+=I('M-32 -6 Q-25 -31 -7 -31','#fff',4)+B(1,-31,2.54,'#ffffff')
    q+=I('M-24 22 Q-2 42 21 24','#36e4fd',3.3)+I('M29 -7 Q35 5 26 15','#eeffff',2.4)
    if r>15:
        q+=G(F('M-30 6 Q-9 -3 1 4 Q13 12 30 1 Q26 28 1 29 Q-23 27 -30 6Z','#045ba5'),opacity=.32)
        q+=T(E(0,0,4,6,cream),-21,-16,-128,1)
    return T(q,x,y,7*d,r/40*(1+.052*d),r/40*(1-.055*d))

def current(t,drift,speed):
    z=''
    for j in range(19):
        x=268+223*sin(3.4*j)+14*sin(t*3+j)
        y=1050-(drift*(.49+.049*j)+j*277)%1310
        z+=G(I(f'M{x} {y} q{35*sin(j+t)} -80 {22*cos(j+t)} -225',ice,1.3+j%3),opacity=.19*speed)
    return z

def stream(t,drift,n,alpha=1):
    q=''
    rng=random.Random(169)
    for i in range(n):
        size=rng.uniform(3,19)
        speed=1+size/16
        y=1080-(rng.random()*1240+drift*speed)%1240
        x=265+rng.gauss(0,143)+sin(t*3+i)*16
        q+=bubble(x,y,size*(1.07-y*.00036),i+t*7)
    return G(q,opacity=clamp(alpha))

def compression(t,strength):
    z=''
    for i in range(4):
        d=(t*1.13+i*.25)%1
        for sign in (-1,1):
            x=270+sign*(217-69*d)
            z+=T(F('M-6 -15 H5 V-31 L27 0 L5 31 V15 H-6Z','#ffdb7c'),x,420,90+90*sign,1,a=strength*(1-d)*d*3.1)
            y=420+sign*(190-87*d)
            z+=T(F('M-11 -42 H11 V-19 H28 L0 8 L-28 -19 H-11Z','#93ecff'),270,y,90+90*sign,1,a=strength*(1-d)*d*3.1)
    return z

def intake(t):
    d=(t-1166/30)
    rise=window(d,.19,1.75)
    y=491+354*rise
    q=R(181,-10,178,y+12,u('pipe'),navy,6,11)
    q+=E(270,y,90,20,navy,'#57849b',4)
    q+=R(211,-10,118,y+15,'#08608b',navy,4)
    q+=R(223,-10,92,y+24,u('shaft'))
    q+=I(f'M198 -20 V{y-15} M340 -20 V{y-16}','#9ec9ce',4)
    for j in (0,-340,-680):
        if y+j<0:continue
        for x in (167,322):
            q+=R(x,y+j-44,51,28,u('brass'),navy,3.2,3)+B(x+24,y+j-30,7,'#40352a',navy,2)+L(x+21,y+j-32,x+27,y+j-32,cream,2)
    for j in range(9):
        yy=y-((t*345+j*169)%1140)
        xx=237+67*(j%3)/2
        q+=G(I(f'M{xx} {yy} q-15 -28 -3 -59 t-1 -76',ice,2+j%3),opacity=.32)
    for j in range(8):
        v=(j/8+t*.56)%1
        xx=270+18*sin(j+t)
        q+=T(F('M-5 0 H5 V-34 H16 L0 -53 L-16 -34 H-5Z','#8ffaff'),xx,y+96-v*1160,a=.72)
    for side in (-1,1):
        for j in range(4):
            q+=G(I(f'M{270+side*(115+28*j)} {y+131+j*14} Q{270+side*30} {y+91} {270+side*33} {y-10}',ice,3),opacity=.16+.09*sin(t*10+j))
    rng=random.Random(555)
    for j in range(27):
        yy=y+36-(j*103+670*d)%1160
        xx=270+rng.uniform(-43,43)+5*sin(t*9+j)
        q+=bubble(xx,yy,rng.uniform(2,9),j+3*t)
    return q

def shot(s,t,key):
    q='<defs>'+waterdefs+'</defs>'
    if key=='descent':
        d=window(t,14.4,17.74)
        s.shoot('abyss',1.62-.23*d,.48+.028*d,.28+.41*d)
        q+=plankton(t,-795*d)
        for i in range(7):
            x=(-42,-168,-208,-410,-390,-534,-610)[i]+(t-14.42)*(269+i*5)
            y=(383,480,306,455,575,301,530)[i]-778*d+sin(5*t+i)*14
            q+=T(fish(t,i),x,y,-3+5*sin(t*3+i),(1.35,.86,.97,1.19,.74,.71,.64)[i])
        q+=dissolved(t,40*d,window(t,15.55,17.12),True)
        a=window(t,15.92,17.15)
        q+=T(molecule(),272+15*sin(3*t),593-151*a,-39+53*a,.35+.91*a,a=window(t,15.86,16.45))
        q+=screen('#77e6fb',.38*(1-window(t,14.37,14.72)))
    elif key in ('pressure','lift','birth'):
        alpha=window(t,20.66,23.91)
        drift=(t-17.76)*44+alpha*580
        merge=window(t,23.76,24.51)
        s.shoot('abyss',1.56-.27*alpha+.34*merge,.496,.69-.24*alpha)
        q+=plankton(t,361*alpha)
        q+=dissolved(t,drift,.85)
        q+=current(t,drift,alpha)
        spin=19*cos((t-17.56)*2)+18*(t-18)
        size=1.61+.083*sin(4*t)+.33*alpha
        strength=window(t,17.82,18.55)*(1-window(t,22,23.65))
        centre=425+12*sin(2*t)-60*alpha
        if key!='birth':
            q+=compression(t,strength)
            q+=T(molecule(),265+sin(t*3)*11,centre,spin,size)
            q+=G(T(lettering('CO₂','#ffe6a1',37,2.9),270,187),opacity=window(t,17.79,18.04)*(1-window(t,20.49,20.75)))
        else:
            drift2=window(t,24.63,25.39)
            q+=stream(t,245*t,28,merge*.9)
            x,y=269+19*sin(4*t),381-208*drift2
            for i in range(5):
                off=(1-merge)*(163+i*32)
                q+=T(molecule(),x+off*cos(i*4.77),y+off*sin(i*4.77),i*42+t*21,.72-.55*merge,a=1-merge)
            q+=bubble(x,y,12+132*easeout(merge),t*9)
            q+=glint(x-90*merge,y-94*merge,23*exp(-((t-24.49)/.19)**2))
            q+=bubble(119,610-185*merge,49*merge,t*9)
            q+=bubble(449,702-242*merge,65*merge,t*11)
    elif key=='rush':
        d=window(t,25.31,27.28)
        s.shoot('abyss',1.48-.32*d,.51,.5-.42*d)
        q+=plankton(t,d*530)+current(t,753*t,1)
        q+=stream(t,225*(t-25)+138*(t-25)**2,90)
        for i in range(5):
            q+=bubble(75+i*97+22*cos(6*t+i),1070-(626*(t-25.3)+329*i)%1400,49+14*(i%3),t*8+i)
        q+=screen('#c0faff',.74*window(t,27.04,27.36))
    else:
        d=window(t,38.86,40.5)
        s.shoot('abyss',1.3,.5,.66-.30*d)
        q+=plankton(t,d*280)
        q+=intake(t)
    return q

